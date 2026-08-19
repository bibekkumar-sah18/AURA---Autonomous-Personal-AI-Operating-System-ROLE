import json
from sqlalchemy.orm import Session
from typing import Dict, Any, Tuple, Optional
from app.models.models import Permission
from app.services import audit_service
from app.tools.file_tools import list_files, search_files, read_file, create_file, rename_file, delete_file
from app.tools.system_tools import get_system_info
from app.tools.reminder_tools import create_reminder_tool
from app.tools.desktop_tools import (
    open_application_tool, close_application_tool, open_folder_tool,
    open_file_tool, play_media_tool, media_pause_tool, media_resume_tool,
    media_stop_tool, media_next_tool, media_previous_tool,
    volume_up_tool, volume_down_tool, volume_mute_tool,
    open_browser_tool, search_web_tool, lock_computer_tool, get_system_metrics_tool
)
from app.tools.base import ToolResult
from app.core.config import settings

# Comprehensive Risk Level Mappings
DEFAULT_RISK_MAP = {
    # System & Telemetry (LOW)
    "get_system_info": "LOW",
    "get_system_metrics": "LOW",
    "list_files": "LOW",
    "search_files": "LOW",
    "read_file": "LOW",
    "create_reminder": "LOW",

    # Media & Volume Controls (LOW)
    "media_pause": "LOW",
    "media_resume": "LOW",
    "media_stop": "LOW",
    "media_next": "LOW",
    "media_previous": "LOW",
    "volume_up": "LOW",
    "volume_down": "LOW",
    "volume_mute": "LOW",
    "open_browser": "LOW",
    "search_web": "LOW",

    # File / Folder / Media Launch (MEDIUM)
    "play_media": "MEDIUM",
    "open_folder": "MEDIUM",
    "open_file": "MEDIUM",
    "create_file": "MEDIUM",
    "rename_file": "MEDIUM",

    # High Impact Controls (HIGH)
    "open_application": "HIGH",
    "close_application": "HIGH",
    "lock_computer": "HIGH",

    # Destructive / Critical (CRITICAL)
    "delete_file": "CRITICAL",
    "system_restart": "CRITICAL",
    "system_shutdown": "CRITICAL",
}

def get_or_create_permission(db: Session, tool_name: str) -> Permission:
    perm = db.query(Permission).filter(Permission.tool_name == tool_name).first()
    if not perm:
        risk = DEFAULT_RISK_MAP.get(tool_name, "MEDIUM")
        requires_conf = risk in ["HIGH", "CRITICAL"]
        perm = Permission(
            tool_name=tool_name,
            risk_level=risk,
            requires_confirmation=requires_conf,
            is_enabled=True,
            description=f"Automated execution for {tool_name}"
        )
        db.add(perm)
        db.commit()
        db.refresh(perm)
    return perm

def evaluate_tool_permission(db: Session, tool_name: str) -> Tuple[bool, str, bool]:
    """
    Returns: (is_enabled, risk_level, requires_confirmation)
    """
    perm = get_or_create_permission(db, tool_name)
    return perm.is_enabled, perm.risk_level, perm.requires_confirmation

def execute_tool_call(
    db: Session,
    user_id: int,
    tool_name: str,
    tool_args: Dict[str, Any],
    skip_confirmation_check: bool = False
) -> Dict[str, Any]:
    
    is_enabled, risk_level, requires_confirmation = evaluate_tool_permission(db, tool_name)

    if not is_enabled:
        audit_service.log_action(
            db, user_id, action="TOOL_EXECUTION", tool_name=tool_name,
            risk_level=risk_level, status="DENIED", details="Tool disabled by policy."
        )
        return {
            "success": False,
            "error": f"Tool '{tool_name}' is currently disabled by system security policy.",
            "requires_confirmation": False
        }

    # Check if high/critical risk confirmation is required
    if requires_confirmation and not skip_confirmation_check:
        audit_service.log_action(
            db, user_id, action="TOOL_CONFIRMATION_REQUESTED", tool_name=tool_name,
            target=json.dumps(tool_args), risk_level=risk_level, status="CONFIRMATION_REQUESTED",
            details=f"Prompting user confirmation for {risk_level} risk tool."
        )
        return {
            "success": False,
            "pending_confirmation": True,
            "tool_name": tool_name,
            "tool_args": tool_args,
            "risk_level": risk_level,
            "message": f"Security Confirmation Required: AURA wants to execute '{tool_name}' ({risk_level} Risk). Do you authorize this action?"
        }

    # Dispatch tool execution
    result: ToolResult = None
    try:
        if tool_name == "list_files":
            result = list_files(**tool_args)
        elif tool_name == "search_files":
            result = search_files(**tool_args)
        elif tool_name == "read_file":
            result = read_file(**tool_args)
        elif tool_name == "create_file":
            result = create_file(**tool_args)
        elif tool_name == "rename_file":
            result = rename_file(**tool_args)
        elif tool_name == "delete_file":
            result = delete_file(**tool_args)
        elif tool_name == "get_system_info":
            result = get_system_info()
        elif tool_name == "get_system_metrics":
            result = get_system_metrics_tool()
        elif tool_name == "create_reminder":
            result = create_reminder_tool(**tool_args)
        elif tool_name == "open_application":
            result = open_application_tool(**tool_args)
        elif tool_name == "close_application":
            result = close_application_tool(**tool_args)
        elif tool_name == "open_folder":
            result = open_folder_tool(**tool_args)
        elif tool_name == "open_file":
            result = open_file_tool(**tool_args)
        elif tool_name == "play_media":
            result = play_media_tool(**tool_args)
        elif tool_name == "media_pause":
            result = media_pause_tool()
        elif tool_name == "media_resume":
            result = media_resume_tool()
        elif tool_name == "media_stop":
            result = media_stop_tool()
        elif tool_name == "media_next":
            result = media_next_tool()
        elif tool_name == "media_previous":
            result = media_previous_tool()
        elif tool_name == "volume_up":
            result = volume_up_tool(**tool_args)
        elif tool_name == "volume_down":
            result = volume_down_tool(**tool_args)
        elif tool_name == "volume_mute":
            result = volume_mute_tool()
        elif tool_name == "open_browser":
            result = open_browser_tool(**tool_args)
        elif tool_name == "search_web":
            result = search_web_tool(**tool_args)
        elif tool_name == "lock_computer":
            result = lock_computer_tool()
        else:
            return {"success": False, "error": f"Unknown tool '{tool_name}'"}
    except Exception as e:
        result = ToolResult(False, f"Tool execution failed: {str(e)}", error=str(e))

    # Log audit entry
    status_str = "SUCCESS" if result.success else "FAILED"
    audit_service.log_action(
        db, user_id, action="TOOL_EXECUTION", tool_name=tool_name,
        target=json.dumps(tool_args), risk_level=risk_level, status=status_str,
        details=result.output
    )

    return {
        "success": result.success,
        "output": result.output,
        "data": result.data,
        "error": result.error,
        "requires_confirmation": False
    }
