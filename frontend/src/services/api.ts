export const API_BASE_URL = "http://localhost:8000/api";
export const WS_BASE_URL = "ws://localhost:8000/ws/voice";

export interface Agent {
    name: string;
    description: string;
}

export interface VoiceResponse {
    transcript: string;
    llm_response: string;
    audio_base64: string;
    session_id: string;
    timestamp: string;
}
