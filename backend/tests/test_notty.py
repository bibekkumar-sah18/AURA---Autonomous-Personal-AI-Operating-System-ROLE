import pytest
from app.notty.state import NottyStateManager, NottyState
from app.notty.security.action_validator import ActionValidator, AllowedAction
from app.notty.pipeline.wake_word import LocalWakeWordProvider
from app.notty.pipeline.tts import WindowsSapiTTSProvider
from app.notty.system.startup_manager import WindowsStartupManager

def test_notty_state_transitions():
    state_mgr = NottyStateManager()
    assert state_mgr.current_state == NottyState.STARTING
    
    state_mgr.set_state(NottyState.READY)
    assert state_mgr.current_state == NottyState.READY
    
    state_mgr.set_state(NottyState.LISTENING_FOR_WAKE_WORD)
    assert state_mgr.current_state == NottyState.LISTENING_FOR_WAKE_WORD
    
    state_mgr.set_state(NottyState.WAKE_DETECTED)
    assert state_mgr.current_state == NottyState.WAKE_DETECTED
    
    state_mgr.set_state(NottyState.LISTENING_FOR_COMMAND)
    assert state_mgr.current_state == NottyState.LISTENING_FOR_COMMAND

    state_mgr.set_state(NottyState.PROCESSING)
    assert state_mgr.current_state == NottyState.PROCESSING

    state_mgr.set_state(NottyState.EXECUTING)
    assert state_mgr.current_state == NottyState.EXECUTING

    state_mgr.set_state(NottyState.SPEAKING)
    assert state_mgr.current_state == NottyState.SPEAKING

    state_mgr.set_state(NottyState.STOPPED)
    assert state_mgr.current_state == NottyState.STOPPED

def test_wake_word_phrase_detection():
    wake_detector = LocalWakeWordProvider()
    assert wake_detector.check_wake_phrase("hey notty") is True
    assert wake_detector.check_wake_phrase("Notty") is True
    assert wake_detector.check_wake_phrase("Hey Naughty") is True
    assert wake_detector.check_wake_phrase("hello notty please help me") is True
    assert wake_detector.check_wake_phrase("random sentence without wake word") is False

def test_action_validator_allowlist():
    # Valid allowlisted action
    res = ActionValidator.validate("open_application", {"app_name": "Chrome"})
    assert res.is_valid is True
    assert res.action == AllowedAction.OPEN_APPLICATION

    # Valid media action
    res_media = ActionValidator.validate("media_pause", {})
    assert res_media.is_valid is True
    assert res_media.action == AllowedAction.PAUSE_MEDIA

    # Valid volume action
    res_vol = ActionValidator.validate("volume_up", {"steps": 5})
    assert res_vol.is_valid is True
    assert res_vol.action == AllowedAction.VOLUME_UP

    # Valid lock computer
    res_lock = ActionValidator.validate("lock_computer", {})
    assert res_lock.is_valid is True
    assert res_lock.action == AllowedAction.LOCK_COMPUTER

def test_action_validator_security_rejections():
    # Prohibit arbitrary shell command injection
    res_cmd = ActionValidator.validate("open_application", {"app_name": "cmd.exe /c del file.txt"})
    assert res_cmd.is_valid is False

    res_powershell = ActionValidator.validate("open_application", {"app_name": "powershell.exe"})
    assert res_powershell.is_valid is False

    # Prohibit unauthorized action name
    res_unauth = ActionValidator.validate("execute_any_command", {"command": "rmdir /s /q C:\\"})
    assert res_unauth.is_valid is False

    # Prohibit path traversal
    res_traversal = ActionValidator.validate("open_file", {"file_path": "../../../Windows/System32/config/SAM"})
    assert res_traversal.is_valid is False

def test_notty_core_command_execution():
    from app.notty.core import NottyAgentCore
    from unittest.mock import MagicMock

    mock_wake = MagicMock()
    mock_stt = MagicMock()
    mock_tts = MagicMock()

    core = NottyAgentCore(wake_word_provider=mock_wake, stt_provider=mock_stt, tts_provider=mock_tts)
    
    # Test executing "open chrome"
    res = core.execute_command("open chrome")
    assert res["status"] == "success"
    assert "Chrome" in res["reply"] or "Google Chrome" in res["reply"]
    mock_tts.speak.assert_called()

def test_startup_manager():
    # Verify command string generation without throwing exceptions
    cmd = WindowsStartupManager.get_launcher_command()
    assert "notty_launcher.py" in cmd
