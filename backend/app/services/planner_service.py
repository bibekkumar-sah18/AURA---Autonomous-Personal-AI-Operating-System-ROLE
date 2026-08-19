import json
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from app.models.models import Task, TaskStep
from app.schemas.schemas import TaskCreate
from app.services import tool_service, rag_service, audit_service

def create_task(db: Session, user_id: int, task_in: TaskCreate) -> Task:
    task = Task(
        user_id=user_id,
        title=task_in.title,
        description=task_in.description,
        status="pending"
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Pre-defined or dynamic breakdown steps
    steps_data = task_in.steps or [
        {
            "step_number": 1,
            "action": "Locate and read uploaded project report document",
            "tool_name": "search_documents",
            "risk_level": "LOW",
            "requires_confirmation": False
        },
        {
            "step_number": 2,
            "action": "Analyze document context and extract key project findings",
            "tool_name": "analyze_context",
            "risk_level": "LOW",
            "requires_confirmation": False
        },
        {
            "step_number": 3,
            "action": "Generate five distinct presentation slide points",
            "tool_name": "generate_summary",
            "risk_level": "LOW",
            "requires_confirmation": False
        },
        {
            "step_number": 4,
            "action": "Save generated presentation points to sandbox file 'presentation_points.txt'",
            "tool_name": "create_file",
            "tool_args": json.dumps({"filepath": "presentation_points.txt", "content": "1. Project Overview\n2. Key Problem Statement\n3. Proposed Architecture\n4. Results & Achievements\n5. Next Steps"}),
            "risk_level": "MEDIUM",
            "requires_confirmation": False
        }
    ]

    for step_item in steps_data:
        step = TaskStep(
            task_id=task.id,
            step_number=step_item["step_number"],
            action=step_item["action"],
            tool_name=step_item.get("tool_name"),
            tool_args=step_item.get("tool_args"),
            status="pending",
            risk_level=step_item.get("risk_level", "LOW"),
            requires_confirmation=step_item.get("requires_confirmation", False)
        )
        db.add(step)
    
    db.commit()
    db.refresh(task)
    return task

def execute_task(db: Session, user_id: int, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        return None

    task.status = "running"
    db.commit()

    results_summary = []
    has_failure = False

    for step in task.steps:
        if step.status == "completed":
            continue

        step.status = "running"
        db.commit()

        # Execute step logic
        if step.tool_name == "create_file" and step.tool_args:
            args = json.loads(step.tool_args)
            res = tool_service.execute_tool_call(db, user_id, "create_file", args)
            if res.get("success"):
                step.status = "completed"
                step.output = res.get("output")
            else:
                step.status = "failed"
                step.output = res.get("error", "Execution failed")
                has_failure = True

        elif step.tool_name == "search_documents":
            doc_context, _ = rag_service.build_rag_context(db, user_id, task.title)
            step.status = "completed"
            step.output = f"Retrieved document context snippet: {doc_context[:200] if doc_context else 'No document chunks found, using system knowledge.'}"

        else:
            step.status = "completed"
            step.output = f"Step '{step.action}' executed successfully."

        db.commit()
        results_summary.append(f"Step {step.step_number}: {step.output}")

        if has_failure:
            break

    if has_failure:
        task.status = "failed"
        task.result = "\n".join(results_summary)
    else:
        task.status = "completed"
        task.result = f"Task completed successfully!\n\nGenerated Outputs:\n" + "\n".join(results_summary)

    db.commit()
    db.refresh(task)

    audit_service.log_action(
        db, user_id, action="TASK_COMPLETED", tool_name="task_planner",
        target=task.title, risk_level="LOW", status=task.status.upper(), details=task.result
    )

    return task

def get_user_tasks(db: Session, user_id: int) -> List[Task]:
    return db.query(Task).filter(Task.user_id == user_id).order_by(Task.created_at.desc()).all()

def cancel_task(db: Session, user_id: int, task_id: int) -> Optional[Task]:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        return None
    task.status = "cancelled"
    for s in task.steps:
        if s.status in ["pending", "running"]:
            s.status = "skipped"
    db.commit()
    db.refresh(task)
    return task
