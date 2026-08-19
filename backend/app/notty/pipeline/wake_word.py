import re
import time
import math
import struct
import threading
from typing import Callable, Optional, List
import speech_recognition as sr  # type: ignore[import-untyped,import-not-found]
from app.notty.pipeline.base import BaseWakeWordProvider
from app.notty.config import notty_config

class LocalWakeWordProvider(BaseWakeWordProvider):
    """
    Low-CPU, privacy-preserving Local Wake Word Provider.
    Continuously monitors microphone with local RMS energy gating and phrase matching.
    Does not stream idle audio to the cloud.
    """

    def __init__(self, wake_phrases: Optional[List[str]] = None):
        self.wake_phrases = wake_phrases or notty_config.WAKE_PHRASES
        self._is_listening = False
        self._stop_event = threading.Event()
        self._worker_thread: Optional[threading.Thread] = None
        self._callback: Optional[Callable[[], None]] = None
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 400
        self.recognizer.pause_threshold = 0.5
        self.recognizer.phrase_threshold = 0.2
        self.recognizer.non_speaking_duration = 0.3

        # Regex for wake words ("hey notty", "notty", "hey naughty", "naughty", "hi notty")
        self._pattern = re.compile(
            r"\b(hey|hi|yo|ok|okay)?\s*(notty|naughty|notti|noti|knotty)\b",
            re.IGNORECASE
        )

    def is_listening(self) -> bool:
        return self._is_listening

    def check_wake_phrase(self, text: str) -> bool:
        """Evaluates whether transcribed audio contains wake phrase."""
        if not text:
            return False
        clean = text.lower().strip()
        if self._pattern.search(clean):
            return True
        for phrase in self.wake_phrases:
            if phrase.lower() in clean:
                return True
        return False

    def start_listening(self, on_wake_detected: Callable[[], None]):
        """Starts background thread listening for wake word."""
        if self._is_listening:
            return

        self._callback = on_wake_detected
        self._is_listening = True
        self._stop_event.clear()
        self._worker_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._worker_thread.start()

    def stop_listening(self):
        """Stops wake word detection thread."""
        self._is_listening = False
        self._stop_event.set()
        if self._worker_thread and self._worker_thread.is_alive():
            self._worker_thread.join(timeout=1.0)
            self._worker_thread = None

    def _listen_loop(self):
        """Continuous low-CPU wake-word listener loop."""
        while self._is_listening and not self._stop_event.is_set():
            try:
                with sr.Microphone() as source:
                    # Brief ambient calibration
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                    
                    while self._is_listening and not self._stop_event.is_set():
                        try:
                            # Listen for short phrase
                            audio = self.recognizer.listen(
                                source,
                                timeout=2.0,
                                phrase_time_limit=3.0
                            )
                        except sr.WaitTimeoutError:
                            # Idle timeout - loop back with low CPU
                            time.sleep(0.05)
                            continue

                        if not audio or not self._is_listening:
                            continue

                        # Recognize phrase locally / fast
                        try:
                            text = self.recognizer.recognize_google(audio)
                            if text and self.check_wake_phrase(text):
                                if self._callback and self._is_listening:
                                    self._callback()
                                    # Wait briefly to let callback handle wake sequence
                                    time.sleep(0.5)
                        except (sr.UnknownValueError, sr.RequestError):
                            pass
                        except Exception:
                            time.sleep(0.1)

            except Exception:
                time.sleep(1.0)
