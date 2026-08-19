import threading
import enum
from typing import Callable, List, Dict, Any, Optional

class NottyState(str, enum.Enum):
    STARTING = "STARTING"
    READY = "READY"
    LISTENING_FOR_WAKE_WORD = "LISTENING_FOR_WAKE_WORD"
    WAKE_DETECTED = "WAKE_DETECTED"
    LISTENING_FOR_COMMAND = "LISTENING_FOR_COMMAND"
    PROCESSING = "PROCESSING"
    EXECUTING = "EXECUTING"
    SPEAKING = "SPEAKING"
    ERROR = "ERROR"
    STOPPED = "STOPPED"

class NottyStateManager:
    """
    Thread-safe state manager for Notty desktop agent.
    Tracks state transitions and notifies UI/Tray listeners.
    """

    def __init__(self):
        self._lock = threading.RLock()
        self._state: NottyState = NottyState.STARTING
        self._wake_word_enabled: bool = True
        self._microphone_status: str = "Ready"
        self._ai_status: str = "Connected"
        self._last_transcript: str = ""
        self._last_response: str = ""
        self._last_action: Optional[str] = None
        self._error_message: Optional[str] = None
        self._listeners: List[Callable[[NottyState, Dict[str, Any]], None]] = []

    @property
    def current_state(self) -> NottyState:
        with self._lock:
            return self._state

    def set_state(self, new_state: NottyState, error_message: Optional[str] = None):
        with self._lock:
            if error_message:
                self._error_message = error_message
            elif new_state != NottyState.ERROR:
                self._error_message = None

            self._state = new_state
            data = self.get_snapshot()

        # Notify observers outside the lock
        for listener in list(self._listeners):
            try:
                listener(new_state, data)
            except Exception:
                pass

    @property
    def wake_word_enabled(self) -> bool:
        with self._lock:
            return self._wake_word_enabled

    def set_wake_word_enabled(self, enabled: bool):
        with self._lock:
            self._wake_word_enabled = enabled
            if not enabled and self._state == NottyState.LISTENING_FOR_WAKE_WORD:
                self._state = NottyState.READY
            elif enabled and self._state == NottyState.READY:
                self._state = NottyState.LISTENING_FOR_WAKE_WORD
            data = self.get_snapshot()

        for listener in list(self._listeners):
            try:
                listener(self._state, data)
            except Exception:
                pass

    @property
    def microphone_status(self) -> str:
        with self._lock:
            return self._microphone_status

    def set_microphone_status(self, status: str):
        with self._lock:
            self._microphone_status = status
            data = self.get_snapshot()

        for listener in list(self._listeners):
            try:
                listener(self._state, data)
            except Exception:
                pass

    @property
    def ai_status(self) -> str:
        with self._lock:
            return self._ai_status

    def set_ai_status(self, status: str):
        with self._lock:
            self._ai_status = status
            data = self.get_snapshot()

        for listener in list(self._listeners):
            try:
                listener(self._state, data)
            except Exception:
                pass

    def record_interaction(self, transcript: str, response: str, action: Optional[str] = None):
        with self._lock:
            self._last_transcript = transcript
            self._last_response = response
            self._last_action = action

    def add_listener(self, callback: Callable[[NottyState, Dict[str, Any]], None]):
        with self._lock:
            if callback not in self._listeners:
                self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[NottyState, Dict[str, Any]], None]):
        with self._lock:
            if callback in self._listeners:
                self._listeners.remove(callback)

    def get_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "state": self._state.value,
                "wake_word_enabled": self._wake_word_enabled,
                "microphone_status": self._microphone_status,
                "ai_status": self._ai_status,
                "last_transcript": self._last_transcript,
                "last_response": self._last_response,
                "last_action": self._last_action,
                "error_message": self._error_message,
            }

# Global State Instance
notty_state = NottyStateManager()
