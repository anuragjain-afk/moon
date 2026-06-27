# ============================================================
#  modules/intent.py
#  Moon's intent detection engine.
#
#  Classifies user input into one of these intents:
#    open_browser   → open a website
#    search_web     → perform a web search
#    open_app       → launch a desktop application
#    system_command → OS-level action (shutdown, screenshot, etc.)
#    file_operation → create/delete/rename files
#    remember_info  → store something in long-term memory
#    recall_info    → retrieve something from memory
#    ask_ai         → conversational question / default fallback
#
#  Detection method: keyword matching (fast, free, no API cost).
#  Loads site/app/command mappings from data/intents.json.
# ============================================================

import json
from pathlib import Path

# ------------------------------------------------------------------
#  Load intent data from JSON
# ------------------------------------------------------------------

_DATA_PATH = Path("data/intents.json")

def _load_data() -> dict:
    try:
        return json.loads(_DATA_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"browser_sites": {}, "apps": {}, "system_commands": {}}

_DATA = _load_data()

BROWSER_SITES    = _DATA.get("browser_sites", {})
KNOWN_APPS       = _DATA.get("apps", {})
SYSTEM_COMMANDS  = _DATA.get("system_commands", {})


# ------------------------------------------------------------------
#  Helper
# ------------------------------------------------------------------

def _c(text: str) -> str:
    """Lowercase + strip for consistent matching."""
    return text.lower().strip()

def _sw(text: str, prefixes: list) -> bool:
    """Return True if text starts with any of the given prefixes."""
    return any(text.startswith(p) for p in prefixes)

def _strip_prefix(text: str, prefixes: list) -> str:
    """Remove the matching prefix and return the remainder."""
    for p in prefixes:
        if text.startswith(p):
            return text[len(p):].strip()
    return text


# ------------------------------------------------------------------
#  Intent detection
# ------------------------------------------------------------------

def detect_intent(user_input: str) -> dict:
    """
    Classify user_input and extract relevant entities.

    Returns:
        {
            "intent":   str,   # one of the 8 intent names above
            "entities": dict,  # context-specific key-value pairs
            "raw":      str    # original user input
        }
    """
    text    = _c(user_input)
    raw     = user_input.strip()
    result  = _make(intent="ask_ai", raw=raw)  # default fallback

    # ── 1. Remember info ──────────────────────────────────────────
    remember_triggers = [
        "my name is", "i am called", "call me", "my name's",
        "remember that", "remember,", "remember -",
        "i prefer", "i like to", "i love ",
        "my favorite is", "my favourite is",
        "i work as", "i'm a ", "i am a ",
        "my email is", "my phone is", "my age is",
        "i code in", "i program in", "i use ",
        "i study ", "i live in ",
    ]
    for trigger in remember_triggers:
        if trigger in text:
            return _make("remember_info", raw=raw, extra={"raw": raw})

    # ── 2. Recall info ───────────────────────────────────────────
    recall_triggers = [
        "what's my ", "what is my ",
        "do you remember my", "do you know my",
        "what do you know about me",
        "who am i", "tell me about me",
        "what have i told you",
        "remind me of my",
    ]
    for trigger in recall_triggers:
        if trigger in text:
            return _make("recall_info", raw=raw, extra={"raw": raw})

    # ── 3. System commands ────────────────────────────────────────
    for phrase, action in sorted(SYSTEM_COMMANDS.items(), key=lambda x: -len(x[0])):
        if phrase in text:
            return _make("system_command", raw=raw, extra={"action": action})

    # ── 4. Open website or app ────────────────────────────────────
    open_prefixes = [
        "open ", "go to ", "launch ", "visit ",
        "navigate to ", "take me to ", "start ",
    ]
    if _sw(text, open_prefixes):
        remainder = _strip_prefix(text, open_prefixes)

        # Check known websites first
        for site, url in sorted(BROWSER_SITES.items(), key=lambda x: -len(x[0])):
            if site in remainder:
                return _make("open_browser", raw=raw,
                             extra={"site": site, "url": url})

        # Check known apps
        for app_name, app_cmd in sorted(KNOWN_APPS.items(), key=lambda x: -len(x[0])):
            if app_name in remainder:
                return _make("open_app", raw=raw,
                             extra={"app": app_name, "command": app_cmd})

        # Raw URL pattern (contains a dot, not a common abbreviation)
        words = remainder.split()
        for w in words:
            if "." in w and len(w) > 3:
                url = w if w.startswith("http") else f"https://{w}"
                return _make("open_browser", raw=raw,
                             extra={"site": w, "url": url})

    # ── 5. Web search ─────────────────────────────────────────────
    search_prefixes = [
        "search for ", "search ", "google ",
        "look up ", "find ", "lookup ",
    ]
    if _sw(text, search_prefixes):
        query = _strip_prefix(text, search_prefixes)
        return _make("search_web", raw=raw, extra={"query": query or raw})

    # Also catch "how do I", "how to", "what is", "who is", "why is"
    # but ONLY if they look like factual/procedural questions → ask_ai
    # (already covered by fallback — no special handling needed)

    # ── 6. File operations ────────────────────────────────────────
    file_actions = ["create", "make", "delete", "remove",
                    "rename", "move", "copy", "read", "open"]
    file_targets = ["file", "folder", "directory",
                    ".txt", ".py", ".pdf", ".docx", ".xlsx", ".csv"]
    for action in file_actions:
        if action in text:
            for target in file_targets:
                if target in text:
                    return _make("file_operation", raw=raw,
                                 extra={"action": action, "raw": raw})

    # ── 7. Default → ask AI ───────────────────────────────────────
    return result


# ------------------------------------------------------------------
#  Helper builder
# ------------------------------------------------------------------

def _make(intent: str, raw: str, extra: dict = None) -> dict:
    return {
        "intent":   intent,
        "entities": extra or {},
        "raw":      raw,
    }
