import sys
import io

# Force UTF-8 output on Windows terminals
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ============================================================
#  moon.py — Core Orchestrator (Phase 3: Real Module Execution)
#
#  Pipeline:
#    User Input
#       ↓
#    detect_intent()     ← classify what the user wants
#       ↓
#    router dispatch     ← call the right module
#       ↓
#    Real action happens (browser opens, app launches, etc.)
#       ↓
#    Response printed + saved to history
# ============================================================

from modules.ai      import AIModule
from modules.intent  import detect_intent
from modules.memory  import (
    get_memory_summary, add_to_history,
    load_memory, remember, recall
)
import modules.browser as browser
import modules.apps    as apps
import modules.files   as files
import modules.system  as system

from config import ASSISTANT_NAME, USER_NAME


# ------------------------------------------------------------------
#  Banner
# ------------------------------------------------------------------

def _print_banner():
    width = 52
    line  = "=" * width
    print()
    print("+" + line + "+")
    print("|" + f"  [Moon]  {ASSISTANT_NAME}  -  Desktop AI Assistant".center(width) + "|")
    print("+" + line + "+")
    print("|" + "  Type your message and press Enter.".ljust(width) + "|")
    print("|" + "  Type 'quit' or 'exit' to stop Moon.".ljust(width) + "|")
    print("+" + line + "+")
    print()


# ------------------------------------------------------------------
#  Module Handlers
# ------------------------------------------------------------------

def _handle_open_browser(entities: dict, raw: str) -> str:
    url  = entities.get("url", "")
    site = entities.get("site", url)
    if url:
        return browser.open_site(url, label=site.title())
    # Fallback: open the raw text as a URL
    return browser.open_site(f"https://{raw}", label=raw)


def _handle_search_web(entities: dict, raw: str) -> str:
    query = entities.get("query", raw)

    # Check if it's a YouTube search
    if "youtube" in raw.lower():
        return browser.search_youtube(query.replace("youtube", "").strip() or query)

    return browser.search_google(query)


def _handle_open_app(entities: dict, raw: str) -> str:
    app_name = entities.get("app", "")
    command  = entities.get("command", "")
    return apps.launch(app_name, command)


def _handle_system_command(entities: dict, raw: str) -> str:
    action = entities.get("action", "")

    action_map = {
        "shutdown":          system.shutdown,
        "restart":           system.restart,
        "lock":              system.lock_screen,
        "screenshot":        system.take_screenshot,
        "mute":              system.mute,
        "unmute":            system.mute,
        "volume_up":         system.volume_up,
        "volume_down":       system.volume_down,
        "empty_recycle_bin": system.empty_recycle_bin,
    }

    # Special queries
    if "time" in raw.lower():
        return system.get_time()
    if "date" in raw.lower() or "today" in raw.lower():
        return system.get_date()
    if "battery" in raw.lower():
        return system.get_battery()

    handler = action_map.get(action)
    if handler:
        return handler()

    return f"[System] Unknown command: '{action}'"


def _handle_file_operation(entities: dict, raw: str) -> str:
    action   = entities.get("action", "")
    filename = files.extract_filename(raw)

    if not filename:
        return (
            f"[File] I understood you want to {action} a file, "
            f"but I couldn't identify the filename. "
            f"Try: '{action} a file called example.txt'"
        )

    if action in ("create", "make"):
        if "folder" in raw.lower() or "directory" in raw.lower():
            return files.create_folder(filename)
        return files.create_file(filename)

    elif action in ("delete", "remove"):
        return files.delete_file(filename)

    elif action == "open":
        return files.open_file(filename)

    elif action == "rename":
        # Pattern: "rename X to Y"
        import re
        m = re.search(r"rename\s+\S+\s+to\s+(\S+)", raw, re.IGNORECASE)
        new_name = m.group(1) if m else None
        if new_name:
            return files.rename_file(filename, new_name)
        return f"[File] Could not determine new name. Try: 'rename oldname.txt to newname.txt'"

    elif action in ("search", "find"):
        return files.search_files(filename)

    return f"[File] Unrecognized file action: '{action}'"


def _handle_remember(entities: dict, raw: str, ai: AIModule) -> str:
    """
    Auto-extract the fact from the user's statement and store it.
    Falls back to a normal AI response if nothing extractable is found.
    """
    from modules.memory import extract_and_store
    return extract_and_store(raw, ai)


def _handle_recall(entities: dict, raw: str, ai: AIModule) -> str:
    from modules.memory import get_profile_display, get_memory_summary

    # "what do you know about me" → show full profile
    if any(p in raw.lower() for p in ["know about me", "remember about me", "my profile", "about me"]):
        return get_profile_display()

    # Otherwise ask the AI using memory context
    summary = get_memory_summary()
    if summary:
        prompt = (
            f"The user asked: '{raw}'.\n"
            f"Here is what I know about them:\n{summary}\n"
            f"Answer naturally using only this information."
        )
        return ai.ask(prompt)
    return "I don't have any information stored about you yet. Tell me something and I'll remember it!"


# ------------------------------------------------------------------
#  Router
# ------------------------------------------------------------------

def _route(intent: str, entities: dict, raw: str, ai: AIModule) -> str:
    if intent == "open_browser":
        return _handle_open_browser(entities, raw)

    elif intent == "search_web":
        return _handle_search_web(entities, raw)

    elif intent == "open_app":
        return _handle_open_app(entities, raw)

    elif intent == "system_command":
        return _handle_system_command(entities, raw)

    elif intent == "file_operation":
        return _handle_file_operation(entities, raw)

    elif intent == "remember_info":
        return _handle_remember(entities, raw, ai)

    elif intent == "recall_info":
        return _handle_recall(entities, raw, ai)

    else:
        # Check for explicit memory commands even in ask_ai
        low = raw.lower()
        if low.startswith("forget "):
            from modules.memory import forget
            key = raw[7:].strip()
            return forget(key)
        if low in {"clear memory", "forget everything", "reset memory"}:
            from modules.memory import clear_all_memory
            return clear_all_memory()
        if low in {"clear history", "reset history"}:
            from modules.memory import clear_history
            return clear_history()
        return ai.ask(raw)


# ------------------------------------------------------------------
#  Core run loop
# ------------------------------------------------------------------

def run(voice_mode: bool = False):
    _print_banner()

    memory_context = get_memory_summary()
    ai = AIModule(memory_context=memory_context)

    # Voice module (only initialised if needed)
    voice = None
    if voice_mode:
        print("  [Voice] Initialising voice module...")
        try:
            from modules.voice import VoiceModule
            voice = VoiceModule()
            print("  [Voice] Voice mode active. Say 'Hey Moon' or speak after the prompt.")
            voice.speak(f"Voice mode active. I'm {ASSISTANT_NAME}, your personal AI assistant.")
        except Exception as e:
            print(f"  [Voice] Could not start voice module: {e}")
            print("  [Voice] Falling back to text mode.")
            voice_mode = False

    # Personalised greeting
    name = load_memory().get("name", "")
    if name:
        greeting = f"Welcome back, {name}! How can I help?"
    else:
        greeting = f"Hello! I'm {ASSISTANT_NAME}, your personal AI assistant."

    print(f"  {ASSISTANT_NAME}: {greeting}")
    if voice_mode and voice:
        voice.speak(greeting)
    print()

    # ── Main Loop ────────────────────────────────────────────────
    while True:
        try:
            # ── Get input (voice or text) ─────────────────────────
            if voice_mode and voice:
                # Push-to-talk: user presses Enter, then speaks
                input(f"  {USER_NAME} [press Enter then speak]: ")
                print("  [Voice] Recording... speak now!", flush=True)
                user_input = voice.listen_and_transcribe()
                if not user_input:
                    print("  [Voice] Nothing detected. Try again.\n")
                    continue
                print()  # newline after transcription
            else:
                user_input = input(f"  {USER_NAME}: ").strip()

            if not user_input:
                continue

            # Exit commands
            if user_input.lower() in {"quit", "exit", "bye", "goodbye", "stop"}:
                farewell = f"Goodbye! See you next time."
                print(f"\n  {ASSISTANT_NAME}: {farewell}\n")
                if voice_mode and voice:
                    voice.speak(farewell)
                break

            # Switch mode on the fly
            if user_input.lower() in {"voice mode", "switch to voice"}:
                voice_mode = True
                if not voice:
                    from modules.voice import VoiceModule
                    voice = VoiceModule()
                msg = "Switched to voice mode. Speak your commands!"
                print(f"  {ASSISTANT_NAME}: {msg}")
                voice.speak(msg)
                continue

            if user_input.lower() in {"text mode", "switch to text"}:
                voice_mode = False
                print(f"  {ASSISTANT_NAME}: Switched to text mode.")
                continue

            # ── Detect intent ─────────────────────────────────────
            result   = detect_intent(user_input)
            intent   = result["intent"]
            entities = result["entities"]

            add_to_history("user", user_input)
            print(f"  [Intent: {intent}]")

            # ── Route & execute ───────────────────────────────────
            response = _route(intent, entities, user_input, ai)

            add_to_history("assistant", response)
            print(f"\n  {ASSISTANT_NAME}: {response}\n")

            # Speak the response in voice mode
            if voice_mode and voice:
                voice.speak(response)

        except KeyboardInterrupt:
            print(f"\n\n  {ASSISTANT_NAME}: Goodbye! See you next time.\n")
            break

        except Exception as e:
            print(f"\n  [Error]: {str(e)}\n")
