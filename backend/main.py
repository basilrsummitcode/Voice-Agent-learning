from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from .config import config
from .models import VoiceRequest, VoiceResponse, TextRequest
from .agent import VoiceAgent
from .utils import decode_audio, encode_audio
from .websocket_handler import manager

app = FastAPI(title="Voice AI Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = VoiceAgent()

@app.get("/")
async def root():
    return {"message": "Voice AI Agent API is running"}

@app.get("/api/agents")
async def get_agents():
    from .prompts import SYSTEM_PROMPTS
    return {"agents": list(SYSTEM_PROMPTS.keys())}

@app.post("/api/voice/process", response_model=VoiceResponse)
async def process_voice(request: VoiceRequest):
    try:
        audio_bytes = decode_audio(request.audio_base64)
        result = await agent.process_request(audio_bytes, request.agent_type, request.session_id)
        if not result:
            raise HTTPException(status_code=400, detail="Could not process audio")
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/voice/text")
async def process_text(request: TextRequest):
    try:
        llm_text, session_id = await agent.get_llm_response(request.text, request.session_id, request.agent_type)
        audio_bytes = agent.synthesize_speech(llm_text)
        
        return {
            "llm_response": llm_text,
            "audio_base64": encode_audio(audio_bytes),
            "session_id": session_id
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/voice")
async def websocket_endpoint(websocket: WebSocket):
    await manager.handle_websocket(websocket)

# --- Margin Alert System Endpoints ---

from .database import engine, Base
from .sync_service import sync_customers_from_sheets, sync_logs_to_sheets

# Initialize DB
Base.metadata.create_all(bind=engine)

@app.get("/cron/sync")
async def trigger_sync():
    """Manually trigger synchronization with Sheets"""
    sync_customers_from_sheets()
    sync_logs_to_sheets()
    return {"status": "Sync completed"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=config.PORT)
