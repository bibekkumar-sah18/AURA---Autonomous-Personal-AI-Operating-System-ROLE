from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any, Dict
from datetime import datetime

# --- Auth Schemas ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    is_active: bool
    is_superuser: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class TokenData(BaseModel):
    username: Optional[str] = None

# --- Chat & Conversation Schemas ---
class ConversationCreate(BaseModel):
    title: Optional[str] = "New Conversation"

class ConversationOut(BaseModel):
    id: int
    user_id: int
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    conversation_id: int
    content: str
    sender: str = "user"

class MessageOut(BaseModel):
    id: int
    conversation_id: int
    sender: str
    content: str
    tool_calls: Optional[str] = None
    tool_results: Optional[str] = None
    citations: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    use_rag: bool = True
    use_memory: bool = True

class ToolCallInfo(BaseModel):
    tool_name: str
    tool_args: Dict[str, Any]
    risk_level: str
    requires_confirmation: bool

class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    tool_calls: List[Dict[str, Any]] = []
    tool_results: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    pending_confirmation: Optional[Dict[str, Any]] = None

# --- Memory Schemas ---
class MemoryCreate(BaseModel):
    category: str = "general" # preference, project, task, fact, general
    key: str
    value: str
    source: str = "user_manual"

class MemoryUpdate(BaseModel):
    category: Optional[str] = None
    key: Optional[str] = None
    value: Optional[str] = None
    is_active: Optional[bool] = None

class MemoryOut(BaseModel):
    id: int
    user_id: int
    category: str
    key: str
    value: str
    is_active: bool
    source: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Document Schemas ---
class DocumentOut(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentSearchResult(BaseModel):
    document_id: int
    filename: str
    chunk_index: int
    content: str
    score: float

class DocumentSearchResponse(BaseModel):
    query: str
    results: List[DocumentSearchResult]

# --- Task Schemas ---
class TaskStepOut(BaseModel):
    id: int
    step_number: int
    action: str
    tool_name: Optional[str] = None
    tool_args: Optional[str] = None
    status: str
    output: Optional[str] = None
    risk_level: str
    requires_confirmation: bool
    is_confirmed: bool

    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    steps: Optional[List[Dict[str, Any]]] = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: str
    result: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    steps: List[TaskStepOut] = []

    class Config:
        from_attributes = True

class TaskConfirmRequest(BaseModel):
    step_id: int
    approved: bool

# --- Reminder Schemas ---
class ReminderCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_at: datetime
    is_recurring: bool = False
    cron_pattern: Optional[str] = None

class ReminderUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    status: Optional[str] = None

class ReminderOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    due_at: datetime
    is_recurring: bool
    cron_pattern: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Permission & Security Schemas ---
class PermissionOut(BaseModel):
    id: int
    tool_name: str
    risk_level: str
    requires_confirmation: bool
    is_enabled: bool
    description: Optional[str] = None

    class Config:
        from_attributes = True

class PermissionUpdate(BaseModel):
    risk_level: Optional[str] = None
    requires_confirmation: Optional[bool] = None
    is_enabled: Optional[bool] = None

class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    tool_name: Optional[str] = None
    target: Optional[str] = None
    risk_level: str
    status: str
    details: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True

# --- Setting & System Schemas ---
class SettingUpdate(BaseModel):
    key: str
    value: str

class SettingOut(BaseModel):
    id: int
    key: str
    value: str

    class Config:
        from_attributes = True

class SystemStatusOut(BaseModel):
    app_name: str
    version: str
    ai_provider: str
    ai_model: str
    database: str
    sandbox_dir: str
    active_tasks_count: int
    pending_reminders_count: int
    total_memories_count: int
    total_documents_count: int
    system_health: str
