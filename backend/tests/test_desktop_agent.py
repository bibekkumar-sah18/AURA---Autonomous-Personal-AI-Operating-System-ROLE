import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.desktop_agent import desktop_agent
from app.services.media_service import media_service

client = TestClient(app)

def test_desktop_agent_status_endpoint():
    response = client.get("/api/v1/desktop-agent/status")
    assert response.status_code == 200
    data = response.json()
    assert data["agent_name"] == "AURA Desktop Agent"
    assert data["status"] == "Connected"
    assert data["user_status"] == "Authorized"
    assert data["backend_status"] == "Connected"
    assert data["automation_status"] == "Enabled"
    assert "platform" in data
    assert "sandbox_path" in data

def test_desktop_agent_metrics_endpoint():
    response = client.get("/api/v1/desktop-agent/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "cpu_percent" in data["data"]
    assert "ram_used_gb" in data["data"]
    assert "battery" in data["data"]

def test_media_intelligence_service():
    media_list = media_service.scan_media_files()
    assert isinstance(media_list, list)
    
    # Test fuzzy finding
    found_video = media_service.find_media("project video")
    assert found_video is not None

def test_media_library_endpoint():
    response = client.get("/api/v1/desktop-agent/media")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "media" in data

def test_action_history_endpoint():
    response = client.get("/api/v1/desktop-agent/history")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_natural_language_live_demos():
    # 1. "AURA, open Chrome."
    r1 = client.post("/api/v1/chat/send", json={"message": "AURA, open Chrome."})
    assert r1.status_code == 200
    assert any(t["tool_name"] == "open_application" for t in r1.json()["tool_calls"])

    # 2. "AURA, open my project folder."
    r2 = client.post("/api/v1/chat/send", json={"message": "AURA, open my project folder."})
    assert r2.status_code == 200
    assert any(t["tool_name"] == "open_folder" for t in r2.json()["tool_calls"])

    # 3. "AURA, open my PyroAlert report."
    r3 = client.post("/api/v1/chat/send", json={"message": "AURA, open my PyroAlert report."})
    assert r3.status_code == 200
    assert any(t["tool_name"] == "open_file" for t in r3.json()["tool_calls"])

    # 4. "AURA, play my project video."
    r4 = client.post("/api/v1/chat/send", json={"message": "AURA, play my project video."})
    assert r4.status_code == 200
    assert any(t["tool_name"] == "play_media" for t in r4.json()["tool_calls"])

    # 5. "AURA, pause."
    r5 = client.post("/api/v1/chat/send", json={"message": "AURA, pause."})
    assert r5.status_code == 200
    assert any(t["tool_name"] == "media_pause" for t in r5.json()["tool_calls"])

    # 6. "AURA, increase the volume."
    r6 = client.post("/api/v1/chat/send", json={"message": "AURA, increase the volume."})
    assert r6.status_code == 200
    assert any(t["tool_name"] == "volume_up" for t in r6.json()["tool_calls"])

    # 7. "AURA, resume."
    r7 = client.post("/api/v1/chat/send", json={"message": "AURA, resume."})
    assert r7.status_code == 200
    assert any(t["tool_name"] == "media_resume" for t in r7.json()["tool_calls"])

    # 8. "AURA, open VS Code."
    r8 = client.post("/api/v1/chat/send", json={"message": "AURA, open VS Code."})
    assert r8.status_code == 200
    assert any(t["tool_name"] == "open_application" for t in r8.json()["tool_calls"])

    # 9. "AURA, lock my computer."
    r9 = client.post("/api/v1/chat/send", json={"message": "AURA, lock my computer."})
    assert r9.status_code == 200
    assert any(t["tool_name"] == "lock_computer" for t in r9.json()["tool_calls"])

def test_security_lock_computer_confirmation():
    # Lock computer is HIGH risk tool -> requires confirmation
    response = client.post("/api/v1/desktop-agent/execute", json={
        "action": "lock_computer",
        "confirm": False
    })
    assert response.status_code == 200
    data = response.json()
    assert data.get("pending_confirmation") == True
    assert "lock_computer" in data.get("message", "")
