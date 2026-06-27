# ============================================================
#  modules/apps.py
#  Moon's application launcher module.
#  Launches any desktop application on Windows.
#  App-to-command mapping is loaded from data/intents.json.
# ============================================================

import subprocess
import os
import json
from pathlib import Path


def _load_app_map() -> dict:
    """Load the app name → executable mapping from intents.json."""
    try:
        data = json.loads(Path("data/intents.json").read_text(encoding="utf-8"))
        return data.get("apps", {})
    except Exception:
        return {}


def launch(app_name: str, command: str = None) -> str:
    """
    Launch a desktop application.

    Args:
        app_name: Human-readable name (e.g. 'Notepad')
        command:  Executable or command string (e.g. 'notepad.exe')

    Returns:
        Status message string.
    """
    # If no command given, try to look it up in our map
    if not command:
        app_map = _load_app_map()
        command = app_map.get(app_name.lower())

    if not command:
        return f"[App] I don't know how to launch '{app_name}'. You can add it to data/intents.json."

    try:
        subprocess.Popen(command, shell=True)
        return f"Launching {app_name.title()}..."
    except Exception as e:
        # Fallback: try os.startfile for file associations
        try:
            os.startfile(command)
            return f"Opening {app_name.title()}..."
        except Exception:
            return f"[App Error] Could not launch '{app_name}': {str(e)}"


def close_app(app_name: str) -> str:
    """Kill a running application by name."""
    try:
        subprocess.run(
            ["taskkill", "/f", "/im", f"{app_name}.exe"],
            capture_output=True, shell=True
        )
        return f"Closed {app_name.title()}."
    except Exception as e:
        return f"[App Error] Could not close '{app_name}': {str(e)}"
