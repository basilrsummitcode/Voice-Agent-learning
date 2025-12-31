import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
from google.cloud import speech
from google.cloud import texttospeech
import uuid
import time
from typing import Dict, Optional, Tuple, AsyncGenerator
from .config import config
from .prompts import SYSTEM_PROMPTS
from .utils import encode_audio

class VoiceAgent:
    def __init__(self):
        self.speech_client = speech.SpeechClient()
        self.tts_client = texttospeech.TextToSpeechClient()
        
        # Initialize Vertex AI
        vertexai.init(project=config.GCP_PROJECT_ID, location=config.GCP_LOCATION)
        self.model = GenerativeModel(config.GEMINI_MODEL)
        
        # Store active chat sessions: session_id -> ChatSession
        self.sessions: Dict[str, ChatSession] = {}

    def _get_session(self, session_id: Optional[str], agent_type: str) -> Tuple[str, ChatSession]:
        """Retrieves or creates a chat session."""
        if not session_id or session_id not in self.sessions:
            session_id = str(uuid.uuid4())
            system_prompt = SYSTEM_PROMPTS.get(agent_type, SYSTEM_PROMPTS["general_assistant"])
            
            # Start a new chat with the system prompt
            # Note: Gemini 2.0 Flash might handle system prompts differently, 
            # but usually it's passed in generation_config or as the first message.
            # Here we'll rely on the context. 
            # For simplicity, we are starting a chat. 
            chat = self.model.start_chat()
            # Send system prompt as first history (or just keep it in mind for context).
            # To strictly follow "system prompt", we might need to adjust based on exact SDK version.
            # Assuming standard chat start for now.
            # Sending system prompt as the first "user" message or context injection is a common pattern if system_instruction isn't directly supported.
            # Recent Vertex AI SDKs support `system_instruction` in GenerativeModel constructor.
            
            # Re-initializing model with system prompt for this session would be ideal but expensive.
            # We will send the system prompt as the first message "System: ..." or rely on the prompt being passed in the loop.
            # Better approach: Use system_instruction if available in this SDK version.
            # Let's assume we can just prepend it or the model handles it.
            # We will send it as a strict instruction in the first turn.
            chat.send_message(f"System Instruction: {system_prompt}")
            
            self.sessions[session_id] = chat
        
        return session_id, self.sessions[session_id]

    def transcribe_audio(self, audio_bytes: bytes) -> str:
        """Transcribes audio bytes to text using Google Cloud STT."""
        audio = speech.RecognitionAudio(content=audio_bytes)
        config_stt = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,

            language_code="en-US",
            enable_automatic_punctuation=True,
        )

        print(f"DEBUG: Processing audio bytes of size: {len(audio_bytes)}")
        try:
            response = self.speech_client.recognize(config=config_stt, audio=audio)
        except Exception as e:
            print(f"STT Error: {e}")
            return ""
        
        transcript = ""
        for result in response.results:
            transcript += result.alternatives[0].transcript
        
        print(f"DEBUG: Transcription result: '{transcript}'")
        return transcript

    async def get_llm_response(self, text: str, session_id: Optional[str], agent_type: str) -> Tuple[str, str]:
        """Gets response from Gemini LLM."""
        session_id, chat = self._get_session(session_id, agent_type)
        
        response = chat.send_message(text, generation_config={
            "temperature": config.TEMPERATURE,
            "max_output_tokens": config.MAX_TOKENS,
        })
        
        return response.text, session_id

    def synthesize_speech(self, text: str) -> bytes:
        """Synthesizes text to speech using Google Cloud TTS."""
        input_text = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Neural2-F",
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0
        )

        response = self.tts_client.synthesize_speech(
            input=input_text, voice=voice, audio_config=audio_config
        )

        return response.audio_content

    async def process_request(self, audio_bytes: bytes, agent_type: str, session_id: Optional[str] = None):
        """Processes a full voice request: Audio -> Text -> LLM -> Audio."""
        # 1. Transcribe
        transcript = self.transcribe_audio(audio_bytes)
        if not transcript:
            return None
        
        # 2. LLM
        llm_response_text, session_id = await self.get_llm_response(transcript, session_id, agent_type)
        
        # 3. TTS
        audio_response = self.synthesize_speech(llm_response_text)
        
        return {
            "transcript": transcript,
            "llm_response": llm_response_text,
            "audio_base64": encode_audio(audio_response),
            "session_id": session_id,
            "timestamp": str(time.time())
        }
