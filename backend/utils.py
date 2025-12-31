import base64

def encode_audio(audio_content: bytes) -> str:
    """Encodes audio bytes to base64 string."""
    return base64.b64encode(audio_content).decode("utf-8")

def decode_audio(base64_audio: str) -> bytes:
    """Decodes base64 string to audio bytes."""
    return base64.b64decode(base64_audio)
