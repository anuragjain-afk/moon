# ============================================================
#  modules/browser.py
#  Moon's browser module.
#  Handles: opening websites, Google search, YouTube search.
#  Uses Python's built-in webbrowser — no extra installs needed.
# ============================================================

import webbrowser
import urllib.parse


def open_site(url: str, label: str = None) -> str:
    """Open any URL in the default browser."""
    webbrowser.open(url)
    name = label or url
    return f"Opening {name} in your browser."


def search_google(query: str) -> str:
    """Search Google for a query."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded}"
    webbrowser.open(url)
    return f"Searching Google for: '{query}'"


def search_youtube(query: str) -> str:
    """Search YouTube for a query."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    webbrowser.open(url)
    return f"Searching YouTube for: '{query}'"
