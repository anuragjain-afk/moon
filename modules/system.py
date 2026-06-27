# ============================================================
#  modules/system.py
#  Moon's system commands module.
#  Handles: shutdown, restart, lock, screenshot, time/date,
#           volume control, recycle bin, battery info.
# ============================================================

import os
import ctypes
import datetime
import subprocess
import platform
from pathlib import Path


# Folder to save screenshots
_SCREENSHOT_DIR = Path("screenshots")


# ------------------------------------------------------------------
#  Power / Session
# ------------------------------------------------------------------

def shutdown() -> str:
    """Shut down the computer in 5 seconds (gives time to cancel)."""
    os.system("shutdown /s /t 5")
    return "Shutting down in 5 seconds... (run 'shutdown /a' to cancel)"


def restart() -> str:
    """Restart the computer in 5 seconds."""
    os.system("shutdown /r /t 5")
    return "Restarting in 5 seconds... (run 'shutdown /a' to cancel)"


def lock_screen() -> str:
    """Lock the Windows session immediately."""
    ctypes.windll.user32.LockWorkStation()
    return "Screen locked."


def cancel_shutdown() -> str:
    """Cancel a pending shutdown or restart."""
    os.system("shutdown /a")
    return "Shutdown/restart cancelled."


# ------------------------------------------------------------------
#  Screenshot
# ------------------------------------------------------------------

def take_screenshot() -> str:
    """
    Capture the full screen and save it as a PNG.
    Opens the file automatically after saving.
    Requires: pyautogui  (pip install pyautogui)
    """
    try:
        import pyautogui
        _SCREENSHOT_DIR.mkdir(exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath  = _SCREENSHOT_DIR / f"screenshot_{timestamp}.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(str(filepath))
        os.startfile(str(filepath))
        return f"Screenshot saved: {filepath.name}"
    except ImportError:
        return (
            "[System] pyautogui is not installed.\n"
            "Run: pip install pyautogui"
        )
    except Exception as e:
        return f"[Screenshot Error] {str(e)}"


# ------------------------------------------------------------------
#  Volume Control (Windows)
# ------------------------------------------------------------------

def _run_ps(script: str) -> str:
    """Run a short PowerShell command."""
    result = subprocess.run(
        ["powershell", "-Command", script],
        capture_output=True, text=True
    )
    return result.stdout.strip()


def volume_up(step: int = 10) -> str:
    """Increase system volume by `step` percent."""
    try:
        # Use the Windows audio API via PowerShell
        _run_ps(
            f"$obj = New-Object -ComObject WScript.Shell; "
            f"for($i=0; $i -lt {step // 2}; $i++) {{ $obj.SendKeys([char]175) }}"
        )
        return f"Volume increased by {step}."
    except Exception as e:
        return f"[Volume Error] {str(e)}"


def volume_down(step: int = 10) -> str:
    """Decrease system volume by `step` percent."""
    try:
        _run_ps(
            f"$obj = New-Object -ComObject WScript.Shell; "
            f"for($i=0; $i -lt {step // 2}; $i++) {{ $obj.SendKeys([char]174) }}"
        )
        return f"Volume decreased by {step}."
    except Exception as e:
        return f"[Volume Error] {str(e)}"


def mute() -> str:
    """Toggle mute on the system audio."""
    try:
        _run_ps(
            "$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]173)"
        )
        return "Audio toggled (mute/unmute)."
    except Exception as e:
        return f"[Volume Error] {str(e)}"


# ------------------------------------------------------------------
#  Time & Date
# ------------------------------------------------------------------

def get_time() -> str:
    """Return the current time."""
    now = datetime.datetime.now()
    return f"The time is {now.strftime('%I:%M %p')}."


def get_date() -> str:
    """Return today's date."""
    now = datetime.datetime.now()
    return f"Today is {now.strftime('%A, %B %d, %Y')}."


# ------------------------------------------------------------------
#  Recycle Bin
# ------------------------------------------------------------------

def empty_recycle_bin() -> str:
    """Empty the Windows Recycle Bin."""
    try:
        # SHEmptyRecycleBin with no confirmation dialog
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x0007)
        return "Recycle Bin emptied."
    except Exception as e:
        return f"[System Error] {str(e)}"


# ------------------------------------------------------------------
#  System Info
# ------------------------------------------------------------------

def get_battery() -> str:
    """Return current battery status."""
    try:
        import psutil
        batt = psutil.sensors_battery()
        if batt is None:
            return "No battery detected (desktop PC)."
        status = "charging" if batt.power_plugged else "discharging"
        return f"Battery: {batt.percent:.0f}% ({status})"
    except ImportError:
        return "[System] psutil not installed. Run: pip install psutil"
    except Exception as e:
        return f"[System Error] {str(e)}"


def get_system_info() -> str:
    """Return basic system information."""
    return (
        f"OS: {platform.system()} {platform.release()}\n"
        f"Machine: {platform.machine()}\n"
        f"Processor: {platform.processor()}"
    )
