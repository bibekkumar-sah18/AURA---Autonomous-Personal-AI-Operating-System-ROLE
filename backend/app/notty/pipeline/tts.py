import threading
import queue
import time
import subprocess
from typing import Optional
from app.notty.pipeline.base import BaseTextToSpeechProvider
from app.notty.config import notty_config

class WindowsSapiTTSProvider(BaseTextToSpeechProvider):
    """
    High-performance native Windows Text-to-Speech provider using SAPI5 / pyttsx3.
    Operates on a dedicated worker thread to prevent audio blocking.
    """

    def __init__(self):
        self._speech_queue = queue.Queue()
        self._is_running = True
        self._is_speaking = False
        self._worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self._worker_thread.start()

    def _speech_worker(self):
        """Dedicated background thread managing TTS engine instance."""
        engine = None
        try:
            import pyttsx3
            engine = pyttsx3.init('sapi5')
            engine.setProperty('rate', notty_config.TTS_RATE)
            engine.setProperty('volume', notty_config.TTS_VOLUME)
            
            # Select best available voice (e.g. David / Zira)
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if "zira" in voice.name.lower() or "david" in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
        except Exception:
            engine = None

        while self._is_running:
            try:
                item = self._speech_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            if item is None: # Exit signal
                break

            text, done_event = item
            self._is_speaking = True
            try:
                if engine:
                    engine.say(text)
                    engine.runAndWait()
                else:
                    # Fallback to direct PowerShell SpeechSynthesizer if pyttsx3 failed
                    escaped_text = text.replace('"', '`"')
                    cmd = f"Add-Type -AssemblyName System.speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{escaped_text}')"
                    subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, timeout=10)
            except Exception:
                pass
            finally:
                self._is_speaking = False
                if done_event:
                    done_event.set()
                self._speech_queue.task_done()

    def speak(self, text: str, wait: bool = True) -> bool:
        if not text or not text.strip():
            return True

        cleaned_text = text.strip()
        done_event = threading.Event() if wait else None
        self._speech_queue.put((cleaned_text, done_event))

        if wait and done_event:
            return done_event.wait(timeout=15.0)
        return True

    def stop(self):
        """Drains the pending queue."""
        while not self._speech_queue.empty():
            try:
                self._speech_queue.get_nowait()
                self._speech_queue.task_done()
            except Exception:
                break

    def is_speaking(self) -> bool:
        return self._is_speaking

    def shutdown(self):
        self._is_running = False
        self._speech_queue.put(None)
