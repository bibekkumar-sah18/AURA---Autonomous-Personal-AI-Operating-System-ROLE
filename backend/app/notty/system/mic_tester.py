import speech_recognition as sr  # type: ignore[import-untyped,import-not-found]
from typing import Dict, Any

class MicrophoneTester:
    """
    Diagnostics and health check for host microphone devices.
    """

    @classmethod
    def check_microphone(cls) -> Dict[str, Any]:
        """Tests microphone availability and measures ambient noise levels."""
        try:
            mic_names = sr.Microphone.list_microphone_names()
            if not mic_names:
                return {
                    "status": "Unavailable",
                    "available": False,
                    "device_count": 0,
                    "devices": [],
                    "message": "No audio input devices found."
                }

            # Attempt a brief capture to verify input stream
            r = sr.Recognizer()
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                energy = r.energy_threshold

            return {
                "status": "Ready",
                "available": True,
                "device_count": len(mic_names),
                "default_device": mic_names[0] if mic_names else "Default",
                "ambient_energy": round(energy, 2),
                "message": f"Microphone ready ({len(mic_names)} devices detected)."
            }
        except Exception as e:
            return {
                "status": "Unavailable",
                "available": False,
                "device_count": 0,
                "error": str(e),
                "message": f"Microphone error: {str(e)}"
            }
