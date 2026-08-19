from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.models import AuditLog

def log_action(
    db: Session,
    user_id: Optional[int],
    action: str,
    tool_name: Optional[str] = None,
    target: Optional[str] = None,
    risk_level: str = "LOW",
    status: str = "SUCCESS",
    details: Optional[str] = None
) -> AuditLog:
    entry = AuditLog(
        user_id=user_id,
        action=action,
        tool_name=tool_name,
        target=target,
        risk_level=risk_level,
        status=status,
        details=details
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry

def get_audit_logs(db: Session, user_id: Optional[int] = None, limit: int = 50) -> List[AuditLog]:
    query = db.query(AuditLog)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    return query.order_by(AuditLog.timestamp.desc()).limit(limit).all()
