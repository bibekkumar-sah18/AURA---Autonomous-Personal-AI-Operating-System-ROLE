import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/system/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_system_status():
    response = client.get("/api/v1/system/status")
    assert response.status_code == 200
    data = response.json()
    assert "system_health" in data
    assert data["system_health"] == "OPTIMAL"

def test_demo_1_memory_retrieval():
    # 1. Store memory item first
    mem_res = client.post("/api/v1/memory/", json={
        "category": "project",
        "key": "current_project",
        "value": "AURA Personal AI Operating System"
    })
    assert mem_res.status_code == 200

    # 2. Send chat query "What is my current project?"
    response = client.post("/api/v1/chat/send", json={
        "message": "What is my current project?",
        "use_memory": True,
        "use_rag": False
    })
    assert response.status_code == 200
    data = response.json()
    assert "AURA" in data["reply"] or "Current Project" in data["reply"]


def test_demo_2_rag_document_search():
    # 1. Upload a test document
    test_content = (
        "PROJECT STATUS REPORT 2026\n"
        "PROBLEM STATEMENT: Existing personal assistants lack offline privacy, multi-step task planning, "
        "and sandboxed computer tool authorization.\n"
        "SOLUTION: AURA provides a local privacy-focused AI OS with explicit permission controls."
    )
    files = {"file": ("report.txt", test_content, "text/plain")}
    upload_res = client.post("/api/v1/documents/upload", files=files)
    assert upload_res.status_code == 200
    doc_data = upload_res.json()
    assert doc_data["filename"] == "report.txt"

    # 2. Ask "What is the problem statement?"
    chat_res = client.post("/api/v1/chat/send", json={
        "message": "What is the problem statement in my project report?",
        "use_rag": True
    })
    assert chat_res.status_code == 200
    reply = chat_res.json()["reply"]
    assert "lack offline privacy" in reply or "PROBLEM STATEMENT" in reply.upper()

def test_demo_3_task_planner():
    response = client.post("/api/v1/tasks/", json={
        "title": "Create five presentation points from this report",
        "description": "Extract slide points"
    })
    assert response.status_code == 200
    task_data = response.json()
    assert task_data["status"] == "pending"

    # Execute task
    exec_res = client.post(f"/api/v1/tasks/{task_data['id']}/execute")
    assert exec_res.status_code == 200
    assert exec_res.json()["status"] == "completed"

def test_demo_4_reminders():
    response = client.post("/api/v1/reminders/", json={
        "title": "Submit my report",
        "due_at": "2026-12-31T09:00:00"
    })
    assert response.status_code == 200
    assert response.json()["title"] == "Submit my report"

def test_demo_5_open_folder_tool():
    response = client.post("/api/v1/tools/execute", json={
        "tool_name": "list_files",
        "tool_args": {"directory": ""}
    })
    assert response.status_code == 200
    assert response.json()["success"] == True

def test_demo_6_security_confirmation():
    # Attempt high-risk tool execution (delete_file)
    response = client.post("/api/v1/tools/execute", json={
        "tool_name": "delete_file",
        "tool_args": {"filepath": "important_report.pdf"}
    })
    assert response.status_code == 200
    data = response.json()
    # Should flag pending_confirmation without executing automatically
    assert data.get("pending_confirmation") == True
    assert "Security Confirmation Required" in data.get("message", "")
