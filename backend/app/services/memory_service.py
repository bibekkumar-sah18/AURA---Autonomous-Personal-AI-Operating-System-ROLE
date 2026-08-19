from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.models import Memory
from app.schemas.schemas import MemoryCreate, MemoryUpdate

def create_memory(db: Session, user_id: int, memory_in: MemoryCreate) -> Memory:
    memory = Memory(
        user_id=user_id,
        category=memory_in.category,
        key=memory_in.key,
        value=memory_in.value,
        source=memory_in.source,
        is_active=True
    )
    db.add(memory)
    db.commit()
    db.refresh(memory)
    return memory

def get_user_memories(db: Session, user_id: int, category: Optional[str] = None, active_only: bool = True) -> List[Memory]:
    query = db.query(Memory).filter(Memory.user_id == user_id)
    if active_only:
        query = query.filter(Memory.is_active == True)
    if category:
        query = query.filter(Memory.category == category)
    return query.order_by(Memory.updated_at.desc()).all()

def search_user_memories(db: Session, user_id: int, query_text: str) -> List[Memory]:
    query_text_lower = f"%{query_text.lower()}%"
    return db.query(Memory).filter(
        Memory.user_id == user_id,
        Memory.is_active == True,
        (Memory.key.ilike(query_text_lower) | Memory.value.ilike(query_text_lower) | Memory.category.ilike(query_text_lower))
    ).all()

def update_memory(db: Session, memory_id: int, user_id: int, memory_in: MemoryUpdate) -> Optional[Memory]:
    memory = db.query(Memory).filter(Memory.id == memory_id, Memory.user_id == user_id).first()
    if not memory:
        return None
    
    if memory_in.category is not None:
        memory.category = memory_in.category
    if memory_in.key is not None:
        memory.key = memory_in.key
    if memory_in.value is not None:
        memory.value = memory_in.value
    if memory_in.is_active is not None:
        memory.is_active = memory_in.is_active

    db.commit()
    db.refresh(memory)
    return memory

def delete_memory(db: Session, memory_id: int, user_id: int) -> bool:
    memory = db.query(Memory).filter(Memory.id == memory_id, Memory.user_id == user_id).first()
    if not memory:
        return False
    db.delete(memory)
    db.commit()
    return True

def clear_all_memories(db: Session, user_id: int) -> int:
    deleted_count = db.query(Memory).filter(Memory.user_id == user_id).delete()
    db.commit()
    return deleted_count
