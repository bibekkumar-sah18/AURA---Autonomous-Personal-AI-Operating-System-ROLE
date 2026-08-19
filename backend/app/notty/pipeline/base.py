from abc import ABC, abstractmethod
from typing import Callable, Optional

class BaseWakeWordProvider(ABC):
    """Abstract interface for local Wake Word detection."""

    @abstractmethod
    def start_listening(self, on_wake_detected: Callable[[], None]):
        """Starts continuous low-CPU listening for wake phrase."""
        pass

    @abstractmethod
    def stop_listening(self):
        """Stops wake word listening."""
        pass

    @abstractmethod
    def is_listening(self) -> bool:
        """Returns whether provider is currently listening."""
        pass

class BaseSpeechToTextProvider(ABC):
    """Abstract interface for Speech-to-Text conversion."""

    @abstractmethod
    def listen_and_transcribe(self, timeout: float = 6.0, phrase_time_limit: float = 8.0) -> Optional[str]:
        """Captures voice audio from microphone and returns transcribed text."""
        pass

    @abstractmethod
    def transcribe_audio_data(self, audio_data: bytes, sample_rate: int = 16000) -> Optional[str]:
        """Transcribes raw audio bytes."""
        pass

class BaseTextToSpeechProvider(ABC):
    """Abstract interface for Text-to-Speech synthesis."""

    @abstractmethod
    def speak(self, text: str, wait: bool = True) -> bool:
        """Synthesizes and speaks text out loud."""
        pass

    @abstractmethod
    def stop(self):
        """Immediately interrupts any ongoing speech synthesis."""
        pass
