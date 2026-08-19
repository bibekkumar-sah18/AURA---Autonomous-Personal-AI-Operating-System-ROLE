from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User
from app.schemas.schemas import MemoryCreate, MemoryUpdate, MemoryOut
from app.services import memory_service

router = APIRouter(prefix="/memory", tags=["Personal Memory"])

@router.post("/", response_model=MemoryOut)
def add_memory(
    mem_in: MemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return memory_service.create_memory(db, current_user.id, mem_in)

@router.get("/", response_model=List[MemoryOut])
def list_memories(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return memory_service.get_user_memories(db, current_user.id, category=category)

@router.get("/search", response_model=List[MemoryOut])
def search_memories(
    q: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return memory_service.search_user_memories(db, current_user.id, q)

@router.put("/{memory_id}", response_model=MemoryOut)
def update_memory(
    memory_id: int,
    mem_in: MemoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    updated = memory_service.update_memory(db, memory_id, current_user.id, mem_in)
    if not updated:
        raise HTTPException(status_code=404, detail="Memory item not found")
    return updated

@router.delete("/{memory_id}")
def delete_memory(
    memory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    success = memory_service.delete_memory(db, memory_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Memory item not found")
    return {"message": "Memory item deleted successfully"}

@router.delete("/clear-all/confirm")
def clear_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    count = memory_service.clear_all_memories(db, current_user.id)
    return {"message": f"Cleared {count} memory item(s)"}
