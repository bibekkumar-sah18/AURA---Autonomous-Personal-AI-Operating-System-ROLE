import os
import sys
import winreg
from pathlib import Path
from app.notty.config import notty_config

class WindowsStartupManager:
    """
    Manages auto-start on Windows login via HKCU Run registry key.
    """
    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_KEY_NAME = notty_config.REGISTRY_APP_NAME

    @classmethod
    def get_launcher_command(cls) -> str:
        """Determines the full executable command to launch Notty in background."""
        # Locate pythonw.exe in current environment or system
        py_exe = Path(sys.executable)
        pyw_exe = py_exe.parent / "pythonw.exe"
        if not pyw_exe.exists():
            pyw_exe = py_exe

        # Find launcher path
        base_dir = Path(__file__).resolve().parent.parent.parent.parent
        launcher = base_dir / "backend" / "notty_launcher.py"
        if not launcher.exists():
            launcher = base_dir / "notty_launcher.py"

        return f'"{pyw_exe}" "{launcher}"'

    @classmethod
    def is_startup_enabled(cls) -> bool:
        """Returns True if Notty is registered in Windows startup registry."""
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_READ) as key:
                val, _ = winreg.QueryValueEx(key, cls.APP_KEY_NAME)
                return bool(val)
        except (FileNotFoundError, OSError):
            return False

    @classmethod
    def enable_startup(cls) -> bool:
        """Adds Notty to Windows startup registry."""
        cmd = cls.get_launcher_command()
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, cls.APP_KEY_NAME, 0, winreg.REG_SZ, cmd)
                return True
        except Exception:
            return False

    @classmethod
    def disable_startup(cls) -> bool:
        """Removes Notty from Windows startup registry."""
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, cls.APP_KEY_NAME)
                return True
        except (FileNotFoundError, OSError):
            return True
        except Exception:
            return False

    @classmethod
    def toggle_startup(cls) -> bool:
        if cls.is_startup_enabled():
            cls.disable_startup()
            return False
        else:
            cls.enable_startup()
            return True
