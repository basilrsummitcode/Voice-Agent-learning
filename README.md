# Vertex AI Voice Agent

A production-ready Voice AI Agent application using Google Cloud Vertex AI, Speech-to-Text, and Text-to-Speech.

## Features

- **Real-time Voice Conversation**: Talk to the AI naturally.
- **Multiple Personas**: Switch between Customer Support, Sales, Scheduler, etc.
- **Vertex AI (Gemini 2.0 Flash)**: Powered by Google's latest text-to-text models.
- **Premium UI**: Modern, glassmorphism-based interface with dark mode.
- **Waveform Visualizations**: Interactive visual feedback.

## Prerequisites

- Python 3.9+
- Node.js 18+
- Google Cloud Platform Account
- Enabled APIs:
  - Vertex AI API
  - Cloud Speech-to-Text API
  - Cloud Text-to-Speech API

## Setup

1. **Clone/Navigate** to project directory.
2. **Install Backend Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Install Frontend Dependencies**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```
4. **Configuration**:
   - Copy `.env.example` to `.env`
   - Fill in your `GCP_PROJECT_ID` and ensure `GOOGLE_APPLICATION_CREDENTIALS` points to your service account JSON key.

## Running the App

Simply run the start script:

```bash
chmod +x start.sh
./start.sh
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173` (or similar)

## Technologies

- **Backend**: FastAPI, Google Cloud SDK, Vertex AI
- **Frontend**: React, Vite, Tailwind-like styling (Vanilla CSS), Framer Motion, Lucide Icons
