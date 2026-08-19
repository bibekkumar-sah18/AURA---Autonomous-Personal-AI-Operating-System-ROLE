from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Reminder
from app.schemas.schemas import ReminderCreate, ReminderUpdate

def create_reminder(db: Session, user_id: int, reminder_in: ReminderCreate) -> Reminder:
    reminder = Reminder(
        user_id=user_id,
        title=reminder_in.title,
        description=reminder_in.description,
        due_at=reminder_in.due_at,
        is_recurring=reminder_in.is_recurring,
        cron_pattern=reminder_in.cron_pattern,
        status="pending"
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder

def get_user_reminders(db: Session, user_id: int, status: Optional[str] = None) -> List[Reminder]:
    query = db.query(Reminder).filter(Reminder.user_id == user_id)
    if status:
        query = query.filter(Reminder.status == status)
    return query.order_by(Reminder.due_at.asc()).all()

def cancel_reminder(db: Session, user_id: int, reminder_id: int) -> Optional[Reminder]:
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id, Reminder.user_id == user_id).first()
    if not reminder:
        return None
    reminder.status = "cancelled"
    db.commit()
    db.refresh(reminder)
    return reminder

def check_and_trigger_reminders(db: Session) -> int:
    now = datetime.utcnow()
    pending = db.query(Reminder).filter(Reminder.status == "pending", Reminder.due_at <= now).all()
    triggered_count = 0
    for r in pending:
        r.status = "triggered"
        triggered_count += 1
    if triggered_count > 0:
        db.commit()
    return triggered_count
