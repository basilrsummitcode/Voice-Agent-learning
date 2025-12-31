from fastapi import WebSocket, WebSocketDisconnect
from typing import List, Dict
import json
import logging
from .agent import VoiceAgent
from .utils import decode_audio, encode_audio

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.agent = VoiceAgent()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_text(json.dumps(message))

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

    async def handle_websocket(self, websocket: WebSocket):
        await self.connect(websocket)
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                msg_type = message.get("type")
                session_id = message.get("session_id")
                
                if msg_type == "audio_chunk":
                    # For a true streaming implementation, we would feed this into a stream
                    # but for this basic implementation, we might wait for "audio_end" or 
                    # process chunks if we had a streaming logic.
                    # As a simplified approach for the MVP:
                    # We will assume the client sends "audio_end" or a full blob for now, 
                    # OR we just acknowledge receipt.
                    # The Plan calls for "streaming STT".
                    
                    # Placeholder for streaming logic
                    pass

                elif msg_type == "audio_end" or msg_type == "full_audio":
                    # Process the collected audio (or the payload provided)
                    # Assuming client sends base64 audio in 'data' for now to make it work reliably
                    audio_data = message.get("data")
                    if audio_data:
                        audio_bytes = decode_audio(audio_data)
                        
                        # Process
                        result = await self.agent.process_request(
                            audio_bytes, 
                            agent_type=message.get("agent_type", "general_assistant"),
                            session_id=session_id
                        )
                        
                        if result:
                            # Send Transcript
                            await self.send_personal_message({
                                "type": "transcription",
                                "data": result["transcript"],
                                "is_final": True,
                                "session_id": result["session_id"]
                            }, websocket)
                            
                            # Send LLM Response
                            await self.send_personal_message({
                                "type": "llm_response",
                                "data": result["llm_response"],
                                "is_final": True,
                                "session_id": result["session_id"]
                            }, websocket)
                            
                            # Send Audio Response
                            await self.send_personal_message({
                                "type": "audio_chunk",
                                "data": result["audio_base64"],
                                "is_final": True,
                                "session_id": result["session_id"]
                            }, websocket)
                            
                elif msg_type == "text":
                    text = message.get("data")
                    agent_type = message.get("agent_type", "general_assistant")
                    
                    llm_text, sess_id = await self.agent.get_llm_response(text, session_id, agent_type)
                    
                    audio_bytes = self.agent.synthesize_speech(llm_text)
                    audio_b64 = encode_audio(audio_bytes)
                    
                    await self.send_personal_message({
                        "type": "llm_response",
                        "data": llm_text,
                        "is_final": True,
                        "session_id": sess_id
                    }, websocket)
                    
                    await self.send_personal_message({
                        "type": "audio_chunk",
                        "data": audio_b64,
                        "is_final": True,
                        "session_id": sess_id
                    }, websocket)

        except WebSocketDisconnect:
            self.disconnect(websocket)
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            await self.send_personal_message({"type": "error", "data": str(e)}, websocket)
            self.disconnect(websocket)

manager = ConnectionManager()
