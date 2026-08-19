from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User
from app.schemas.schemas import ReminderCreate, ReminderOut
from app.services import reminder_service

router = APIRouter(prefix="/reminders", tags=["Reminders Engine"])

@router.post("/", response_model=ReminderOut)
def create_reminder(
    reminder_in: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return reminder_service.create_reminder(db, current_user.id, reminder_in)

@router.get("/", response_model=List[ReminderOut])
def list_reminders(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return reminder_service.get_user_reminders(db, current_user.id, status=status)

@router.post("/{reminder_id}/cancel", response_model=ReminderOut)
def cancel_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    res = reminder_service.cancel_reminder(db, current_user.id, reminder_id)
    if not res:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return res
