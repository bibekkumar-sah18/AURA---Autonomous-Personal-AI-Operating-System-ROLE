import os
import platform
import subprocess
import sys
from app.tools.base import ToolResult

def get_system_info() -> ToolResult:
    try:
        info = {
            "os": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": sys.version,
            "hostname": platform.node()
        }
        return ToolResult(True, f"Retrieved system info for {info['os']} ({info['architecture']})", data=info)
    except Exception as e:
        return ToolResult(False, f"Failed to get system info: {str(e)}", error=str(e))

def open_application(app_name: str) -> ToolResult:
    """
    HIGH RISK TOOL: Requires explicit user permission confirmation.
    Opens a desktop application or directory safely.
    """
    try:
        app_lower = app_name.lower().strip()
        system = platform.system()

        if system == "Windows":
            if "explorer" in app_lower or "folder" in app_lower or "project" in app_lower:
                # Open sandbox directory in Windows Explorer
                from app.core.config import settings
                subprocess.Popen(["explorer.exe", str(settings.SANDBOX_DIR)])
                return ToolResult(True, f"Opened project folder in File Explorer", data={"target": str(settings.SANDBOX_DIR)})
            elif "notepad" in app_lower:
                subprocess.Popen(["notepad.exe"])
                return ToolResult(True, "Opened Notepad", data={"app": "notepad.exe"})
            elif "calc" in app_lower or "calculator" in app_lower:
                subprocess.Popen(["calc.exe"])
                return ToolResult(True, "Opened Calculator", data={"app": "calc.exe"})
            else:
                # Safe open command via start
                subprocess.Popen(f"start {app_name}", shell=True)
                return ToolResult(True, f"Launched application '{app_name}'", data={"app": app_name})
        else:
            # Fallback for Linux/macOS
            subprocess.Popen([app_name])
            return ToolResult(True, f"Launched application '{app_name}'", data={"app": app_name})
    except Exception as e:
        return ToolResult(False, f"Failed to open application '{app_name}': {str(e)}", error=str(e))
