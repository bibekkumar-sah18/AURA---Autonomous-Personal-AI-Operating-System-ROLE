from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

from app.notty.state import notty_state
from app.notty.core import notty_core
from app.notty.system.startup_manager import WindowsStartupManager

router = APIRouter(prefix="/notty", tags=["NOTTY Background Assistant"])

class ToggleWakeWordRequest(BaseModel):
    enabled: bool

class ToggleStartupRequest(BaseModel):
    enabled: bool

class NottyCommandRequest(BaseModel):
    command: str

@router.get("/status")
def get_notty_status():
    """Returns live telemetry, state, microphone and startup configuration for NOTTY."""
    snapshot = notty_state.get_snapshot()
    snapshot["startup_enabled"] = WindowsStartupManager.is_startup_enabled()
    return snapshot

@router.post("/toggle-wake-word")
def toggle_wake_word(req: ToggleWakeWordRequest):
    """Enable or disable 'Hey Notty' wake word detection."""
    notty_core.set_wake_word_enabled(req.enabled)
    return {"wake_word_enabled": notty_state.wake_word_enabled, "message": f"Wake word {'enabled' if req.enabled else 'disabled'}."}

@router.post("/toggle-startup")
def toggle_startup(req: ToggleStartupRequest):
    """Enable or disable Notty auto-start on Windows login."""
    if req.enabled:
        WindowsStartupManager.enable_startup()
    else:
        WindowsStartupManager.disable_startup()
    is_active = WindowsStartupManager.is_startup_enabled()
    return {"startup_enabled": is_active, "message": f"Windows auto-start {'enabled' if is_active else 'disabled'}."}

@router.post("/test-mic")
def test_microphone():
    """Performs live diagnostic check on host microphone."""
    return notty_core.test_microphone()

@router.post("/command")
def execute_notty_command(req: NottyCommandRequest):
    """Executes a command through Notty's security allowlist and voice processing pipeline."""
    res = notty_core.execute_command(req.command)
    return res
