from pydantic import BaseModel
from typing import Optional

class VoiceRequest(BaseModel):
    audio_base64: str
    agent_type: str = "general_assistant"
    session_id: Optional[str] = None

class TextRequest(BaseModel):
    text: str
    agent_type: str = "general_assistant"
    session_id: Optional[str] = None

class VoiceResponse(BaseModel):
    transcript: str
    llm_response: str
    audio_base64: str
    session_id: str
    timestamp: str
