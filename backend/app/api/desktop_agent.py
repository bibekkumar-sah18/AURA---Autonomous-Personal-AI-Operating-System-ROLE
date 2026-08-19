import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, AuditLog
from app.services.desktop_agent import desktop_agent
from app.services.media_service import media_service
from app.services import tool_service

router = APIRouter(prefix="/desktop-agent", tags=["Desktop Agent"])

class ExecuteActionRequest(BaseModel):
    action: str
    target: Optional[str] = None
    args: Optional[Dict[str, Any]] = None
    confirm: Optional[bool] = False

class ToggleAutomationRequest(BaseModel):
    enabled: bool

@router.get("/status")
def get_desktop_agent_status():
    """Returns local Desktop Agent status and connection telemetry."""
    return desktop_agent.get_agent_status()

@router.post("/toggle")
def toggle_automation(req: ToggleAutomationRequest):
    """Enable or disable desktop agent automation."""
    new_state = desktop_agent.set_automation_enabled(req.enabled)
    return {"automation_enabled": new_state, "message": f"Desktop automation {'enabled' if new_state else 'disabled'}."}

@router.get("/metrics")
def get_system_metrics():
    """Returns real-time system metrics (CPU, RAM, Battery, OS)."""
    res = desktop_agent.get_system_metrics()
    return res.to_dict()

@router.get("/media")
def get_media_library():
    """Scans and returns indexed local music and video files."""
    media_files = media_service.scan_media_files()
    return {"total": len(media_files), "media": media_files}

@router.get("/history")
def get_action_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Returns action execution audit trail for the Activity page."""
    logs = db.query(AuditLog).filter(AuditLog.user_id == current_user.id).order_by(AuditLog.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "timestamp": log.timestamp.isoformat() + "Z",
            "action": log.action,
            "tool_name": log.tool_name or "system",
            "target": log.target or "N/A",
            "risk_level": log.risk_level,
            "status": log.status,
            "details": log.details
        }
        for log in logs
    ]

@router.post("/execute")
def execute_desktop_action(
    req: ExecuteActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Executes a validated structured action on the local computer.
    Requires permission validation and records action in the audit log.
    """
    if not desktop_agent.automation_enabled:
        raise HTTPException(status_code=403, detail="Desktop automation is currently disabled by user.")

    action_name = req.action
    action_args = req.args or {}
    if req.target and "app_name" not in action_args and "filepath" not in action_args and "folder_path" not in action_args and "media_target" not in action_args:
        if action_name in ["open_application", "close_application"]:
            action_args["app_name"] = req.target
        elif action_name in ["open_folder"]:
            action_args["folder_path"] = req.target
        elif action_name in ["open_file", "read_file", "delete_file"]:
            action_args["filepath"] = req.target
        elif action_name in ["play_media"]:
            action_args["media_target"] = req.target
        elif action_name in ["open_browser"]:
            action_args["url"] = req.target
        elif action_name in ["search_web"]:
            action_args["query"] = req.target

    res = tool_service.execute_tool_call(
        db=db,
        user_id=current_user.id,
        tool_name=action_name,
        tool_args=action_args,
        skip_confirmation_check=req.confirm or False
    )

    return res
