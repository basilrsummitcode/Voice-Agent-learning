import sys
import os

sys.path.append(os.getcwd())

try:
    print("Attempting to import SheetsManager...")
    from backend.sheets_manager import sheets_client
    print("Import successful. Sheets Client initialized.")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"FAILED: {e}")
