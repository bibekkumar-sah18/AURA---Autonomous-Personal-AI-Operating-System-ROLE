from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User
from app.services import tool_service

router = APIRouter(prefix="/tools", tags=["Computer Tools & Execution"])

@router.get("/list")
def list_available_tools(db: Session = Depends(get_db)):
    return [
        {"name": "list_files", "description": "List files in sandbox directory", "risk_level": "LOW"},
        {"name": "search_files", "description": "Search for files in sandbox", "risk_level": "LOW"},
        {"name": "read_file", "description": "Read file contents", "risk_level": "LOW"},
        {"name": "create_file", "description": "Create a new file in sandbox", "risk_level": "MEDIUM"},
        {"name": "rename_file", "description": "Rename a file in sandbox", "risk_level": "MEDIUM"},
        {"name": "get_system_info", "description": "Get platform architecture and info", "risk_level": "LOW"},
        {"name": "create_reminder", "description": "Schedule a new reminder", "risk_level": "LOW"},
        {"name": "open_application", "description": "Launch system app or project folder", "risk_level": "HIGH"},
        {"name": "delete_file", "description": "Delete a file from sandbox", "risk_level": "CRITICAL"}
    ]

@router.post("/execute")
def execute_tool(
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tool_name = payload.get("tool_name")
    tool_args = payload.get("tool_args", {})

    if not tool_name:
        raise HTTPException(status_code=400, detail="tool_name is required")

    return tool_service.execute_tool_call(db, current_user.id, tool_name, tool_args)

@router.post("/confirm")
def confirm_tool_execution(
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tool_name = payload.get("tool_name")
    tool_args = payload.get("tool_args", {})
    approved = payload.get("approved", False)

    if not approved:
        from app.services import audit_service
        audit_service.log_action(
            db, current_user.id, action="TOOL_CONFIRMATION_REJECTED",
            tool_name=tool_name, risk_level="HIGH", status="DENIED",
            details="User explicitly declined high-risk action in UI dialog."
        )
        return {"success": False, "message": "Action rejected by user confirmation."}

    # Execute tool bypassing confirmation check since user approved it in UI
    return tool_service.execute_tool_call(
        db=db,
        user_id=current_user.id,
        tool_name=tool_name,
        tool_args=tool_args,
        skip_confirmation_check=True
    )
