# ============================================================
#  main.py — Moon Entry Point
#
#  Usage:
#    python main.py           → Launches the Desktop GUI (recommended)
#    python main.py --cli     → Terminal text mode (type commands)
#    python main.py --voice   → Terminal voice mode (speak commands)
# ============================================================

import sys

if __name__ == "__main__":
    args = sys.argv[1:]
    
    if "--cli" in args:
        # Terminal text mode
        from moon import run
        run(voice_mode=False)
    elif "--voice" in args:
        # Terminal voice mode
        from moon import run
        run(voice_mode=True)
    else:
        # Default: launch the desktop GUI
        from ui.app import launch_gui
        launch_gui()
