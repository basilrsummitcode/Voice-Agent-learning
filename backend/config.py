import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
    GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
    PORT = int(os.getenv("PORT", 8000))
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # Audio Configuration
    SAMPLE_RATE = 16000
    CHANNELS = 1
    
    # Gemini Configuration
    GEMINI_MODEL = "gemini-2.0-flash-exp"
    TEMPERATURE = 0.7
    MAX_TOKENS = 1000

    # Sheets Configuration
    SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
    
config = Config()
