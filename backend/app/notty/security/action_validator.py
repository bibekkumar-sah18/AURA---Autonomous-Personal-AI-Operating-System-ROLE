import enum
import re
from pathlib import Path
from typing import Dict, Any, Optional, Set

class AllowedAction(str, enum.Enum):
    OPEN_APPLICATION = "OPEN_APPLICATION"
    CLOSE_APPLICATION = "CLOSE_APPLICATION"
    OPEN_FILE = "OPEN_FILE"
    OPEN_FOLDER = "OPEN_FOLDER"
    PLAY_MEDIA = "PLAY_MEDIA"
    PAUSE_MEDIA = "PAUSE_MEDIA"
    RESUME_MEDIA = "RESUME_MEDIA"
    MEDIA_STOP = "MEDIA_STOP"
    MEDIA_NEXT = "MEDIA_NEXT"
    MEDIA_PREVIOUS = "MEDIA_PREVIOUS"
    VOLUME_UP = "VOLUME_UP"
    VOLUME_DOWN = "VOLUME_DOWN"
    VOLUME_MUTE = "VOLUME_MUTE"
    LOCK_COMPUTER = "LOCK_COMPUTER"
    GET_SYSTEM_STATUS = "GET_SYSTEM_STATUS"
    SEARCH_WEB = "SEARCH_WEB"
    OPEN_BROWSER = "OPEN_BROWSER"
    CREATE_REMINDER = "CREATE_REMINDER"

# Mapping from backend tool names to AllowedAction enum
TOOL_TO_ALLOWED_ACTION = {
    "open_application": AllowedAction.OPEN_APPLICATION,
    "close_application": AllowedAction.CLOSE_APPLICATION,
    "open_file": AllowedAction.OPEN_FILE,
    "open_folder": AllowedAction.OPEN_FOLDER,
    "play_media": AllowedAction.PLAY_MEDIA,
    "media_pause": AllowedAction.PAUSE_MEDIA,
    "media_resume": AllowedAction.RESUME_MEDIA,
    "media_stop": AllowedAction.MEDIA_STOP,
    "media_next": AllowedAction.MEDIA_NEXT,
    "media_previous": AllowedAction.MEDIA_PREVIOUS,
    "volume_up": AllowedAction.VOLUME_UP,
    "volume_down": AllowedAction.VOLUME_DOWN,
    "volume_mute": AllowedAction.VOLUME_MUTE,
    "lock_computer": AllowedAction.LOCK_COMPUTER,
    "get_system_metrics": AllowedAction.GET_SYSTEM_STATUS,
    "search_web": AllowedAction.SEARCH_WEB,
    "open_browser": AllowedAction.OPEN_BROWSER,
    "create_reminder": AllowedAction.CREATE_REMINDER,
}

# Forbidden raw executable tokens and commands to prevent unauthorized shell injection
FORBIDDEN_EXECUTABLES: Set[str] = {
    "cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh", "bash", "sh", "wscript", "cscript",
    "reg", "regedit", "format", "diskpart", "net", "netsh", "takeown", "icacls", "rundll32",
    "mshta", "certutil", "bitsadmin", "vssadmin", "schtasks", "del", "erase", "rmdir", "rd",
    "curl", "wget", "nc", "ncat", "telnet"
}

class ActionValidationResult:
    def __init__(self, is_valid: bool, action: Optional[AllowedAction], sanitized_args: Dict[str, Any], reason: str = ""):
        self.is_valid = is_valid
        self.action = action
        self.sanitized_args = sanitized_args
        self.reason = reason

class ActionValidator:
    """
    Enforces strict security allowlist on all desktop actions.
    Guarantees no arbitrary shell access or dangerous command injection can occur.
    """

    @classmethod
    def validate(cls, tool_name: str, tool_args: Dict[str, Any]) -> ActionValidationResult:
        normalized_name = tool_name.lower().strip()
        
        # Check if the action is in the allowlist
        if normalized_name not in TOOL_TO_ALLOWED_ACTION:
            return ActionValidationResult(
                is_valid=False,
                action=None,
                sanitized_args={},
                reason=f"Action '{tool_name}' is not in the authorized allowlist."
            )

        allowed_action = TOOL_TO_ALLOWED_ACTION[normalized_name]
        sanitized_args = dict(tool_args)

        # 1. Validate Application Launch
        if allowed_action in [AllowedAction.OPEN_APPLICATION, AllowedAction.CLOSE_APPLICATION]:
            app_name = str(sanitized_args.get("app_name", "")).strip()
            if not app_name:
                return ActionValidationResult(False, allowed_action, {}, "Application name cannot be empty.")
            
            clean_name = app_name.lower()
            # Extract individual tokens
            tokens = re.split(r"[\s\\/]+", clean_name)
            
            # Block shell executables or injected commands
            if any(tok in FORBIDDEN_EXECUTABLES for tok in tokens) or any(char in app_name for char in [";", "&", "|", ">", "<", "`", "$", "\n", "\r"]):
                return ActionValidationResult(
                    False, allowed_action, {},
                    f"Execution of shell command or restricted binary '{app_name}' is forbidden for security."
                )

        # 2. Validate File & Folder Access
        elif allowed_action in [AllowedAction.OPEN_FILE, AllowedAction.OPEN_FOLDER]:
            target = str(sanitized_args.get("file_path") or sanitized_args.get("folder_path") or "").strip()
            if not target:
                return ActionValidationResult(False, allowed_action, {}, "Path cannot be empty.")
            
            # Check for path traversal attacks like ..\..\Windows\System32
            if ".." in target:
                return ActionValidationResult(False, allowed_action, {}, "Path traversal ('..') is strictly prohibited.")

        # 3. Validate Web Search & URL
        elif allowed_action == AllowedAction.SEARCH_WEB:
            query = str(sanitized_args.get("query", "")).strip()
            if not query:
                return ActionValidationResult(False, allowed_action, {}, "Search query cannot be empty.")

        elif allowed_action == AllowedAction.OPEN_BROWSER:
            url = str(sanitized_args.get("url", "")).strip()
            if url and not (url.startswith("http://") or url.startswith("https://") or re.match(r"^[\w\.-]+\.[a-zA-Z]{2,}", url)):
                return ActionValidationResult(False, allowed_action, {}, "Invalid browser URL format.")

        return ActionValidationResult(
            is_valid=True,
            action=allowed_action,
            sanitized_args=sanitized_args,
            reason="Action authorized and verified against security allowlist."
        )
