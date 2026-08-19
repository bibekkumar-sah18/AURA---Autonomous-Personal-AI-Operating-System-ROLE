from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, Task, Reminder, Memory, Document
from app.schemas.schemas import SystemStatusOut
from app.core.config import settings

router = APIRouter(prefix="/system", tags=["System Metrics & Health"])

@router.get("/status", response_model=SystemStatusOut)
def get_system_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    active_tasks = db.query(Task).filter(Task.user_id == current_user.id, Task.status.in_(["pending", "running", "waiting_confirmation"])).count()
    pending_reminders = db.query(Reminder).filter(Reminder.user_id == current_user.id, Reminder.status == "pending").count()
    total_memories = db.query(Memory).filter(Memory.user_id == current_user.id, Memory.is_active == True).count()
    total_documents = db.query(Document).filter(Document.user_id == current_user.id).count()

    return SystemStatusOut(
        app_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        ai_provider=settings.AI_PROVIDER,
        ai_model=settings.AI_MODEL,
        database="SQLite (aura.db)",
        sandbox_dir=str(settings.SANDBOX_DIR),
        active_tasks_count=active_tasks,
        pending_reminders_count=pending_reminders,
        total_memories_count=total_memories,
        total_documents_count=total_documents,
        system_health="OPTIMAL"
    )

@router.get("/health")
def get_health():
    return {"status": "healthy", "system": settings.PROJECT_NAME, "version": settings.VERSION}
