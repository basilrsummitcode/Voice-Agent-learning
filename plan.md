Build Voice AI Agent with Vertex AI
Project Overview
Build a production-ready voice AI agent application using Google Cloud Vertex AI that handles:

Speech-to-Text (STT) conversion
LLM processing with predefined agent prompts
Text-to-Speech (TTS) output
Real-time voice conversations

Tech Stack Requirements

Backend: Python 3.9+ with FastAPI
Cloud Services:

Google Cloud Vertex AI (Gemini 2.0 Flash)
Google Cloud Speech-to-Text API
Google Cloud Text-to-Speech API


Real-time Communication: WebSockets
Frontend: React with TypeScript (optional web interface)
Audio Processing: Web Audio API or PyAudio

Core Features to Implement
1. Voice Agent Core Class
Create a VoiceAgent class with:

Predefined agent types: customer_support, sales, appointment_scheduler, general_assistant, receptionist
Each agent type has a specific system prompt that defines personality and behavior
Methods: transcribe_audio(), get_llm_response(), synthesize_speech()
Conversation history management
Configurable voice parameters (speed, pitch, gender)

2. API Endpoints (FastAPI)
POST /api/voice/process - Process audio file and return response
POST /api/voice/text - Text input, get audio response
GET /api/agents - List available agent types
POST /api/session/start - Start new conversation session
POST /api/session/end - End conversation session
WebSocket /ws/voice - Real-time voice streaming
3. WebSocket Handler

Accept streaming audio chunks
Process in real-time with streaming STT
Send back streaming TTS responses
Handle interruptions and voice activity detection
Session management for multiple concurrent users

4. Frontend Interface (Optional)

Microphone input capture
Audio playback controls
Agent type selector dropdown
Conversation transcript display
Visual feedback for speaking/listening states
Audio waveform visualization

Detailed Implementation Guide
Phase 1: Setup & Configuration

Set up GCP project and enable required APIs
Create service account with proper permissions
Install dependencies: google-cloud-speech, google-cloud-texttospeech, google-cloud-aiplatform, fastapi, websockets, uvicorn
Create .env file for configuration:

   GCP_PROJECT_ID=your-project-id
   GCP_LOCATION=us-central1
   PORT=8000
Phase 2: Core Voice Agent
Implement the voice processing pipeline:
Speech-to-Text Configuration:

Audio encoding: LINEAR16
Sample rate: 16000 Hz
Language: en-US
Enable automatic punctuation
Use streaming recognition for real-time

LLM Configuration (Vertex AI):

Model: gemini-2.0-flash-exp
Temperature: 0.7
Max tokens: 150 (keep responses concise)
Streaming enabled for lower latency

Text-to-Speech Configuration:

Voice: en-US-Neural2-F (or configurable)
Audio encoding: LINEAR16
Sample rate: 16000 Hz
Speaking rate: 1.0 (adjustable)

Phase 3: API Layer
Create FastAPI application with:

CORS middleware for web clients
Error handling and logging
Rate limiting
Request validation with Pydantic models
Health check endpoint

Request/Response Models:
pythonclass VoiceRequest(BaseModel):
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
Phase 4: WebSocket Real-time Streaming
Implement bidirectional WebSocket communication:

Client sends audio chunks in real-time
Server streams transcription updates
Server streams LLM response chunks
Server streams audio response chunks
Handle connection lifecycle and cleanup

WebSocket Message Protocol:
json// Client → Server
{
  "type": "audio_chunk" | "audio_end" | "text" | "ping",
  "data": "base64_audio_or_text",
  "session_id": "uuid"
}

// Server → Client
{
  "type": "transcription" | "llm_response" | "audio_chunk" | "status" | "error",
  "data": "content",
  "is_final": boolean,
  "session_id": "uuid"
}
Phase 5: Predefined Agent Prompts
Create a prompt library with detailed system instructions:
Customer Support Agent:

Empathetic and solution-oriented
Asks clarifying questions
Provides step-by-step guidance
Professional but warm tone

Sales Agent:

Enthusiastic and persuasive
Focuses on benefits and value
Handles objections gracefully
Natural conversation flow

Appointment Scheduler:

Efficient and organized
Confirms details carefully
Manages availability checking
Clear communication of times/dates

Phase 6: Error Handling & Edge Cases

No audio detected → prompt user
API rate limits → queue requests
Network interruptions → reconnect logic
Invalid audio format → conversion
Long silences → timeout handling
Concurrent sessions → proper isolation

Phase 7: Testing & Optimization

Unit tests for each component
Integration tests for full pipeline
Load testing for concurrent users
Latency optimization (<2s response time)
Audio quality validation
Memory leak prevention

File Structure
voice-ai-agent/
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── agent.py                # VoiceAgent class
│   ├── prompts.py              # Predefined prompts
│   ├── websocket_handler.py    # WebSocket logic
│   ├── models.py               # Pydantic models
│   ├── config.py               # Configuration
│   └── utils.py                # Helper functions
├── frontend/ (optional)
│   ├── src/
│   │   ├── components/
│   │   │   ├── VoiceRecorder.tsx
│   │   │   ├── AgentSelector.tsx
│   │   │   └── Transcript.tsx
│   │   ├── hooks/
│   │   │   └── useVoiceAgent.ts
│   │   └── App.tsx
├── tests/
│   ├── test_agent.py
│   ├── test_api.py
│   └── test_websocket.py
├── requirements.txt
├── .env.example
├── README.md
└── docker-compose.yml (optional)
Deployment Considerations

Docker containerization
Cloud Run or GKE for auto-scaling
Load balancer for WebSocket connections
CDN for static frontend assets
Monitoring with Cloud Logging/Monitoring
Cost optimization (batch TTS requests when possible)

Performance Targets

End-to-end latency: < 2 seconds
STT accuracy: > 95%
Concurrent users: 100+
Uptime: 99.9%

Security Requirements

API key authentication
Rate limiting per user/IP
Input validation and sanitization
HTTPS/WSS only
No PII logging
Session timeout after inactivity

Optional Enhancements

Multi-language support
Custom voice training
Conversation analytics dashboard
Webhook integrations
Call recording and playback
Sentiment analysis
Voice interruption handling
Background noise suppression