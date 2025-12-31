import sys
import os

# Add current directory to path so we can import backend
sys.path.append(os.getcwd())

try:
    print("Attempting to import VoiceAgent...")
    from backend.agent import VoiceAgent
    print("Import successful.")

    print("Attempting to initialize VoiceAgent...")
    agent = VoiceAgent()
    print("Initialization successful.")

except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"FAILED: {e}")
