import os
from pathlib import Path
from pydantic import BaseModel
from typing import List

class NottySettings(BaseModel):
    # Identity & Activation
    ASSISTANT_NAME: str = "NOTTY"
    WAKE_PHRASES: List[str] = ["hey notty", "notty", "hey naughty", "naughty", "hi notty"]
    GREETING_RESPONSE: str = "Yes boss."
    
    # Audio & Timeouts
    SAMPLE_RATE: int = 16000
    CHUNK_SIZE: int = 1024
    COMMAND_TIMEOUT_SECONDS: float = 6.0
    SILENCE_TIMEOUT_SECONDS: float = 2.5
    MIN_ENERGY_THRESHOLD: int = 300
    DYNAMIC_ENERGY_THRESHOLD: bool = True
    
    # Voice Synthesis
    TTS_RATE: int = 185
    TTS_VOLUME: float = 1.0
    
    # Windows Startup
    REGISTRY_APP_NAME: str = "AURA_Notty_Assistant"
    
    # Paths & Storage
    NOTTY_DATA_DIR: Path = Path(os.path.expanduser("~/.aura_notty"))

notty_config = NottySettings()
notty_config.NOTTY_DATA_DIR.mkdir(parents=True, exist_ok=True)
