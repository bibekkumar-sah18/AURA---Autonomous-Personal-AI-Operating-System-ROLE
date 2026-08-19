import os
import sys
from pathlib import Path

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from app.notty.core import notty_core
from app.notty.tray import NottySystemTrayApp

def main():
    print("Starting NOTTY Desktop Background Assistant...")
    # Start the Notty Agent Core in background
    notty_core.start()

    # Start the Windows System Tray Icon (runs main thread event loop)
    tray = NottySystemTrayApp()
    try:
        tray.run()
    except (KeyboardInterrupt, SystemExit):
        notty_core.stop()

if __name__ == "__main__":
    main()
