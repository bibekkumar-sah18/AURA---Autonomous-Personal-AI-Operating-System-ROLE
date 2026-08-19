from typing import Dict, Any

def process_speech_transcript(transcript: str) -> Dict[str, Any]:
    cleaned = transcript.strip()
    return {
        "text": cleaned,
        "confidence": 0.95,
        "detected_language": "en-US"
    }

def generate_voice_response(text: str) -> Dict[str, Any]:
    return {
        "text": text,
        "voice_name": "en-US-AuraNeural",
        "audio_format": "mp3",
        "audio_url": None # Frontend handles speech synthesis natively or connects to voice stream
    }
