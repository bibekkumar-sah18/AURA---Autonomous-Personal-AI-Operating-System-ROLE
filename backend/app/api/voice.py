from fastapi import APIRouter, Body
from typing import Dict, Any
from app.services import voice_service

router = APIRouter(prefix="/voice", tags=["Voice Assistant Pipeline"])

@router.post("/transcript")
def parse_voice_transcript(payload: Dict[str, Any] = Body(...)):
    text = payload.get("transcript", "")
    return voice_service.process_speech_transcript(text)

@router.post("/synthesize")
def synthesize_voice(payload: Dict[str, Any] = Body(...)):
    text = payload.get("text", "")
    return voice_service.generate_voice_response(text)
