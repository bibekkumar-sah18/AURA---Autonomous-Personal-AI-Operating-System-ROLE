from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, Permission
from app.schemas.schemas import AuditLogOut, PermissionOut, PermissionUpdate
from app.services import audit_service

router = APIRouter(prefix="/security", tags=["Security & Permissions"])

@router.get("/audit-logs", response_model=List[AuditLogOut])
def get_audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return audit_service.get_audit_logs(db, current_user.id, limit=limit)

@router.get("/permissions", response_model=List[PermissionOut])
def get_permissions(db: Session = Depends(get_db)):
    # Initialize default tools permissions if empty
    from app.services.tool_service import DEFAULT_RISK_MAP, get_or_create_permission
    for t_name in DEFAULT_RISK_MAP.keys():
        get_or_create_permission(db, t_name)
    
    return db.query(Permission).all()

@router.put("/permissions/{permission_id}", response_model=PermissionOut)
def update_permission(
    permission_id: int,
    perm_in: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    perm = db.query(Permission).filter(Permission.id == permission_id).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Permission policy not found")

    if perm_in.risk_level is not None:
        perm.risk_level = perm_in.risk_level
    if perm_in.requires_confirmation is not None:
        perm.requires_confirmation = perm_in.requires_confirmation
    if perm_in.is_enabled is not None:
        perm.is_enabled = perm_in.is_enabled

    db.commit()
    db.refresh(perm)
    return perm
