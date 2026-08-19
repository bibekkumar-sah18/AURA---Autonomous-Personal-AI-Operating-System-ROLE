import speech_recognition as sr  # type: ignore[import-untyped,import-not-found]
from typing import Optional
from app.notty.pipeline.base import BaseSpeechToTextProvider
from app.notty.config import notty_config

class StandardSpeechToTextProvider(BaseSpeechToTextProvider):
    """
    Speech-to-Text provider with ambient noise adjustment, configurable timeouts,
    and low-latency recognition.
    """

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = notty_config.DYNAMIC_ENERGY_THRESHOLD
        self.recognizer.energy_threshold = notty_config.MIN_ENERGY_THRESHOLD
        self.recognizer.pause_threshold = 0.8
        self.recognizer.non_speaking_duration = 0.5

    def calibrate_microphone(self, source, duration: float = 1.0):
        try:
            self.recognizer.adjust_for_ambient_noise(source, duration=duration)
        except Exception:
            pass

    def listen_and_transcribe(self, timeout: float = 6.0, phrase_time_limit: float = 8.0) -> Optional[str]:
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                try:
                    audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                except sr.WaitTimeoutError:
                    return None

                if not audio:
                    return None

                try:
                    transcript = self.recognizer.recognize_google(audio)
                    return transcript.strip() if transcript else None
                except sr.UnknownValueError:
                    return None
                except sr.RequestError:
                    # If network request fails or offline, fallback to sphinx if present or None
                    try:
                        transcript = self.recognizer.recognize_sphinx(audio)
                        return transcript.strip() if transcript else None
                    except Exception:
                        return None
        except Exception:
            return None

    def transcribe_audio_data(self, audio_data: bytes, sample_rate: int = 16000) -> Optional[str]:
        try:
            audio = sr.AudioData(audio_data, sample_rate, 2)
            return self.recognizer.recognize_google(audio).strip()
        except Exception:
            return None
