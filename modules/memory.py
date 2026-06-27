# ============================================================
#  modules/memory.py  (Phase 5 — Advanced Memory System)
#
#  Two types of memory:
#
#  Long-term Memory  → data/memory.json  (persists forever)
#    Structured into: profile, preferences, projects, notes, facts
#
#  Short-term History → data/history.json (rolling conversation log)
#
#  New in Phase 5:
#    - Auto-extraction of facts via AI
#    - Structured profile (name, age, location, occupation...)
#    - Forget individual keys
#    - Full profile summary for AI context injection
# ============================================================

import json
from pathlib import Path
from config import MEMORY_FILE, HISTORY_FILE, MAX_HISTORY

_MEMORY_PATH  = Path(MEMORY_FILE)
_HISTORY_PATH = Path(HISTORY_FILE)

# Default memory structure
_DEFAULT_MEMORY = {
    "profile": {
        "name":       None,
        "age":        None,
        "location":   None,
        "occupation": None,
        "email":      None,
    },
    "preferences": {
        "language":  None,
        "browser":   None,
        "theme":     None,
        "editor":    None,
        "music":     None,
    },
    "projects":  [],
    "notes":     [],
    "facts":     {}
}


# ------------------------------------------------------------------
#  Internal helpers
# ------------------------------------------------------------------

def _ensure_data_dir():
    _MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not _MEMORY_PATH.exists():
        _MEMORY_PATH.write_text(
            json.dumps(_DEFAULT_MEMORY, indent=2), encoding="utf-8"
        )
    if not _HISTORY_PATH.exists():
        _HISTORY_PATH.write_text(json.dumps([], indent=2), encoding="utf-8")


def _read_json(path: Path):
    _ensure_data_dir()
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, FileNotFoundError):
        return {} if "memory" in str(path) else []


def _write_json(path: Path, data):
    _ensure_data_dir()
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------
#  Long-term Memory — core API
# ------------------------------------------------------------------

def load_memory() -> dict:
    """Return full memory dictionary."""
    data = _read_json(_MEMORY_PATH)
    # Migrate old flat format to new structured format
    if "profile" not in data:
        migrated = json.loads(json.dumps(_DEFAULT_MEMORY))
        migrated["facts"].update(data)
        return migrated
    return data


def save_memory(data: dict):
    _write_json(_MEMORY_PATH, data)


def remember(key: str, value, category: str = "facts") -> str:
    """
    Store a fact in memory under the given category.

    Args:
        key:      The fact label (e.g. 'name', 'favorite_color')
        value:    The fact value
        category: 'profile' | 'preferences' | 'facts' | 'notes' | 'projects'

    Returns:
        Confirmation string.
    """
    memory = load_memory()

    if category == "profile" and key in memory["profile"]:
        memory["profile"][key] = value
    elif category == "preferences" and key in memory["preferences"]:
        memory["preferences"][key] = value
    elif category == "projects" and isinstance(value, str):
        if value not in memory["projects"]:
            memory["projects"].append(value)
    elif category == "notes" and isinstance(value, str):
        memory["notes"].append(value)
    else:
        memory["facts"][key] = value

    save_memory(memory)
    return f"Got it! I'll remember that your {key} is '{value}'."


def recall(key: str, default=None):
    """Retrieve a single fact by key (searches all categories)."""
    memory = load_memory()

    # Search profile
    if key in memory.get("profile", {}):
        return memory["profile"][key]

    # Search preferences
    if key in memory.get("preferences", {}):
        return memory["preferences"][key]

    # Search facts
    if key in memory.get("facts", {}):
        return memory["facts"][key]

    return default


def forget(key: str) -> str:
    """Remove a specific fact from memory."""
    memory = load_memory()
    found  = False

    for section in ("profile", "preferences", "facts"):
        if key in memory.get(section, {}):
            memory[section][key] = None if section in ("profile", "preferences") else None
            if section == "facts":
                del memory["facts"][key]
            found = True
            break

    if found:
        save_memory(memory)
        return f"I've forgotten '{key}'."
    return f"I don't have '{key}' stored."


def clear_all_memory() -> str:
    """Wipe all long-term memory and start fresh."""
    save_memory(json.loads(json.dumps(_DEFAULT_MEMORY)))
    return "All memory cleared. Starting fresh!"


def get_memory_summary() -> str:
    """
    Build a human-readable summary of what Moon knows about the user.
    This is injected into the AI system prompt for personalization.
    """
    memory = load_memory()
    lines  = []

    # Profile
    profile = {k: v for k, v in memory.get("profile", {}).items() if v}
    if profile:
        for k, v in profile.items():
            lines.append(f"- {k}: {v}")

    # Preferences
    prefs = {k: v for k, v in memory.get("preferences", {}).items() if v}
    if prefs:
        for k, v in prefs.items():
            lines.append(f"- prefers {k}: {v}")

    # Projects
    projects = memory.get("projects", [])
    if projects:
        lines.append(f"- projects: {', '.join(projects)}")

    # Custom facts
    facts = memory.get("facts", {})
    for k, v in facts.items():
        lines.append(f"- {k}: {v}")

    return "\n".join(lines)


def get_profile_display() -> str:
    """
    Return a nicely formatted profile string for display to the user.
    """
    memory  = load_memory()
    lines   = ["Here's what I remember about you:\n"]
    has_any = False

    profile = {k: v for k, v in memory.get("profile", {}).items() if v}
    if profile:
        lines.append("  Profile:")
        for k, v in profile.items():
            lines.append(f"    {k.title()}: {v}")
        has_any = True

    prefs = {k: v for k, v in memory.get("preferences", {}).items() if v}
    if prefs:
        lines.append("  Preferences:")
        for k, v in prefs.items():
            lines.append(f"    {k.title()}: {v}")
        has_any = True

    projects = memory.get("projects", [])
    if projects:
        lines.append(f"  Projects: {', '.join(projects)}")
        has_any = True

    notes = memory.get("notes", [])
    if notes:
        lines.append("  Notes:")
        for n in notes:
            lines.append(f"    - {n}")
        has_any = True

    facts = memory.get("facts", {})
    if facts:
        lines.append("  Other facts:")
        for k, v in facts.items():
            lines.append(f"    {k}: {v}")
        has_any = True

    if not has_any:
        return "I don't know anything about you yet. Tell me something!"

    return "\n".join(lines)


# ------------------------------------------------------------------
#  AI-Powered Auto-Extraction
# ------------------------------------------------------------------

_EXTRACT_PROMPT = """You are a memory extractor for an AI assistant.
Extract any storable personal fact from the user's statement.

Statement: "{text}"

Return ONLY a valid JSON object (no explanation, no markdown):
{{
  "key": "<fact name or null>",
  "value": "<fact value or null>",
  "category": "<profile|preferences|projects|notes|facts|null>"
}}

Examples:
- "My name is Anurag" → {{"key": "name", "value": "Anurag", "category": "profile"}}
- "I prefer Python" → {{"key": "language", "value": "Python", "category": "preferences"}}
- "I'm working on a portfolio website" → {{"key": "portfolio website", "value": "portfolio website", "category": "projects"}}
- "I like dark mode" → {{"key": "theme", "value": "dark", "category": "preferences"}}
- "I'm 20 years old" → {{"key": "age", "value": "20", "category": "profile"}}
- "I live in Mumbai" → {{"key": "location", "value": "Mumbai", "category": "profile"}}
- "Hello" → {{"key": null, "value": null, "category": null}}

Return only the JSON. No other text.
"""


def extract_and_store(text: str, ai_module) -> str:
    """
    Use the AI to extract a fact from user text and store it automatically.

    Args:
        text:      The user's raw message.
        ai_module: An AIModule instance to run the extraction prompt.

    Returns:
        A natural confirmation message.
    """
    import re

    prompt   = _EXTRACT_PROMPT.format(text=text)
    raw      = ai_module.ask(prompt)

    # Parse the JSON from the AI response
    try:
        # Strip any markdown code fences if present
        clean = re.sub(r"```(?:json)?|```", "", raw).strip()
        data  = json.loads(clean)
    except json.JSONDecodeError:
        # Extraction failed — just let the AI respond normally
        return ai_module.ask(text)

    key      = data.get("key")
    value    = data.get("value")
    category = data.get("category") or "facts"

    if key and value and key.lower() not in ("null", "none"):
        remember(key, value, category)
        return f"Got it! I'll remember that your {key} is '{value}'."

    # Nothing to store — just have a natural conversation
    return ai_module.ask(text)


# ------------------------------------------------------------------
#  Conversation History API
# ------------------------------------------------------------------

def load_history() -> list:
    return _read_json(_HISTORY_PATH)


def save_history(history: list):
    _write_json(_HISTORY_PATH, history)


def add_to_history(role: str, content: str):
    history = load_history()
    history.append({"role": role, "content": content})
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]
    save_history(history)


def clear_history() -> str:
    save_history([])
    return "Conversation history cleared."
