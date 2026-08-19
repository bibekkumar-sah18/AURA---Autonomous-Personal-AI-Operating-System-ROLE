import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, Conversation, Message
from app.schemas.schemas import ChatRequest, ChatResponse, ConversationOut, MessageOut
from app.ai.provider_factory import get_ai_provider
from app.services import memory_service, rag_service, tool_service, planner_service, reminder_service

router = APIRouter(prefix="/chat", tags=["AI Chat"])

@router.post("/send", response_model=ChatResponse)
def send_chat_message(
    req: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Get or Create Conversation
    if req.conversation_id:
        conv = db.query(Conversation).filter(Conversation.id == req.conversation_id, Conversation.user_id == current_user.id).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        title = req.message[:30] + "..." if len(req.message) > 30 else req.message
        conv = Conversation(user_id=current_user.id, title=title)
        db.add(conv)
        db.commit()
        db.refresh(conv)

    # 2. Save User Message
    user_msg = Message(
        conversation_id=conv.id,
        sender="user",
        content=req.message
    )
    db.add(user_msg)
    db.commit()

    # 3. Retrieve Memory Context
    memories = []
    if req.use_memory:
        mem_objs = memory_service.get_user_memories(db, current_user.id, active_only=True)
        memories = [{"key": m.key, "value": m.value, "category": m.category} for m in mem_objs]

    # 4. Retrieve RAG Document Context
    context_str = ""
    citations = []
    if req.use_rag:
        context_str, citations = rag_service.build_rag_context(db, current_user.id, req.message)

    # 5. Generate AI Response via AI Provider Abstraction
    ai_provider = get_ai_provider()
    history_messages = db.query(Message).filter(Message.conversation_id == conv.id).order_by(Message.created_at.asc()).all()
    formatted_history = [{"role": m.sender, "content": m.content} for m in history_messages[-6:]]

    ai_res = ai_provider.generate_chat_response(
        messages=formatted_history,
        context=context_str,
        memories=memories
    )

    reply_text = ai_res.get("reply", "")
    raw_tool_calls = ai_res.get("tool_calls", [])

    # 6. Process Tool Execution / Permissions
    executed_results = []
    pending_confirmation = None

    for tool_call in raw_tool_calls:
        tool_name = tool_call["tool_name"]
        tool_args = tool_call["args"]

        if tool_name == "create_task":
            # Delegate to Task Planner service
            from app.schemas.schemas import TaskCreate
            task_obj = planner_service.create_task(db, current_user.id, TaskCreate(title=tool_args.get("title", "Multi-step Task"), description=tool_args.get("description")))
            planner_service.execute_task(db, current_user.id, task_obj.id)
            executed_results.append({
                "tool_name": "create_task",
                "output": f"Multi-step task #{task_obj.id} '{task_obj.title}' created and executed successfully."
            })
            reply_text += f"\n\nTask #{task_obj.id} Status: Completed."

        elif tool_name == "create_reminder":
            from app.schemas.schemas import ReminderCreate
            from app.tools.reminder_tools import parse_relative_time
            due_dt = parse_relative_time(tool_args.get("due_time", "tomorrow at 9 AM"))
            rem_obj = reminder_service.create_reminder(
                db, current_user.id,
                ReminderCreate(title=tool_args.get("title", "Reminder"), due_at=due_dt)
            )
            executed_results.append({
                "tool_name": "create_reminder",
                "output": f"Reminder scheduled for {rem_obj.due_at.strftime('%Y-%m-%d %I:%M %p')}"
            })
            reply_text = f"Reminder created successfully! I will remind you at {rem_obj.due_at.strftime('%Y-%m-%d %I:%M %p')} to '{rem_obj.title}'."

        else:
            # Execute standard computer tool via tool_service
            res = tool_service.execute_tool_call(db, current_user.id, tool_name, tool_args)
            if res.get("pending_confirmation"):
                pending_confirmation = res
                reply_text += f"\n\n[Security Alert]: Action '{tool_name}' requires your explicit confirmation."
            else:
                executed_results.append(res)

    # 7. Save Assistant Message
    assistant_msg = Message(
        conversation_id=conv.id,
        sender="assistant",
        content=reply_text,
        tool_calls=json.dumps(raw_tool_calls) if raw_tool_calls else None,
        tool_results=json.dumps(executed_results) if executed_results else None,
        citations=json.dumps(citations) if citations else None
    )
    db.add(assistant_msg)
    db.commit()

    return {
        "conversation_id": conv.id,
        "reply": reply_text,
        "tool_calls": raw_tool_calls,
        "tool_results": executed_results,
        "citations": citations,
        "pending_confirmation": pending_confirmation
    }

@router.get("/conversations", response_model=List[ConversationOut])
def get_conversations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Conversation).filter(Conversation.user_id == current_user.id).order_by(Conversation.updated_at.desc()).all()

@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageOut])
def get_messages(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()).all()
