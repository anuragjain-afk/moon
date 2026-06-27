# ============================================================
#  modules/files.py
#  Moon's file and folder operations module.
#  Handles: create, delete, rename, copy, move, open, search.
#  Uses Python's stdlib — no extra installs needed.
# ============================================================

import os
import re
import shutil
import glob
from pathlib import Path


# Default working directory for file operations
_HOME = Path.home()


def _resolve(path_str: str) -> Path:
    """Resolve a path string relative to the user's home directory."""
    p = Path(path_str)
    if p.is_absolute():
        return p
    return _HOME / p


def create_file(path_str: str) -> str:
    """Create a new empty file."""
    p = _resolve(path_str)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
        return f"Created file: {p}"
    except Exception as e:
        return f"[File Error] Could not create '{path_str}': {str(e)}"


def create_folder(path_str: str) -> str:
    """Create a new folder."""
    p = _resolve(path_str)
    try:
        p.mkdir(parents=True, exist_ok=True)
        return f"Created folder: {p}"
    except Exception as e:
        return f"[File Error] Could not create folder '{path_str}': {str(e)}"


def delete_file(path_str: str) -> str:
    """Delete a file or folder."""
    p = _resolve(path_str)
    try:
        if not p.exists():
            return f"[File] Not found: {p}"
        if p.is_file():
            p.unlink()
            return f"Deleted file: {p.name}"
        elif p.is_dir():
            shutil.rmtree(p)
            return f"Deleted folder: {p.name}"
    except Exception as e:
        return f"[File Error] Could not delete '{path_str}': {str(e)}"


def rename_file(old_path: str, new_name: str) -> str:
    """Rename a file or folder."""
    p = _resolve(old_path)
    try:
        new_path = p.parent / new_name
        p.rename(new_path)
        return f"Renamed '{p.name}' → '{new_name}'"
    except Exception as e:
        return f"[File Error] Could not rename: {str(e)}"


def copy_file(src: str, dst: str) -> str:
    """Copy a file to a new location."""
    s = _resolve(src)
    d = _resolve(dst)
    try:
        shutil.copy2(str(s), str(d))
        return f"Copied '{s.name}' to '{d}'"
    except Exception as e:
        return f"[File Error] Could not copy: {str(e)}"


def move_file(src: str, dst: str) -> str:
    """Move a file to a new location."""
    s = _resolve(src)
    d = _resolve(dst)
    try:
        shutil.move(str(s), str(d))
        return f"Moved '{s.name}' to '{d}'"
    except Exception as e:
        return f"[File Error] Could not move: {str(e)}"


def open_file(path_str: str) -> str:
    """Open a file with its default application."""
    p = _resolve(path_str)
    try:
        if p.exists():
            os.startfile(str(p))
            return f"Opening '{p.name}'..."
        return f"[File] Not found: {p}"
    except Exception as e:
        return f"[File Error] Could not open: {str(e)}"


def search_files(name_pattern: str, search_dir: str = None) -> str:
    """Search for files matching a pattern."""
    base = Path(search_dir) if search_dir else _HOME
    try:
        matches = list(base.rglob(f"*{name_pattern}*"))[:10]
        if not matches:
            return f"[File] No files found matching '{name_pattern}'"
        result = "\n".join(f"  - {m}" for m in matches)
        return f"Found {len(matches)} file(s):\n{result}"
    except Exception as e:
        return f"[File Error] Search failed: {str(e)}"


# ------------------------------------------------------------------
#  Smart extractor: pull filename/path from natural language
# ------------------------------------------------------------------

def extract_filename(raw_text: str) -> str | None:
    """
    Try to extract a filename or path from natural language input.

    Examples:
        "create a file called notes.txt"  → "notes.txt"
        "delete the file test.py"         → "test.py"
        "make a folder named Projects"    → "Projects"
    """
    # Pattern: explicit "called", "named", "called" keywords
    match = re.search(
        r'(?:called|named|name[d]?\s+as?|titled?)\s+["\']?([^\s"\']+)["\']?',
        raw_text, re.IGNORECASE
    )
    if match:
        return match.group(1)

    # Pattern: common file extensions
    match = re.search(r'\b([\w\-]+\.\w{1,5})\b', raw_text)
    if match:
        return match.group(1)

    return None
