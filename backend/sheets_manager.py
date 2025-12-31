import os
import logging
from google.oauth2 import service_account
from googleapiclient.discovery import build
from .config import config

logger = logging.getLogger(__name__)

class SheetsManager:
    def __init__(self):
        self.spreadsheet_id = config.SPREADSHEET_ID
        self.creds = None
        self.service = None
        self._authenticate()

    def _authenticate(self):
        try:
            # In Cloud Run, use default credentials or specific service account file
            if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
                 self.creds = service_account.Credentials.from_service_account_file(
                    os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
                    scopes=['https://www.googleapis.com/auth/spreadsheets']
                )
            else:
                # Fallback purely for local dev without file (less likely to work without setup)
                import google.auth
                self.creds, _ = google.auth.default(scopes=['https://www.googleapis.com/auth/spreadsheets'])
            
            self.service = build('sheets', 'v4', credentials=self.creds)
        except Exception as e:
            logger.error(f"Failed to authenticate with Sheets: {e}")
            raise

    def get_sheet_data(self, range_name: str):
        """Reads data from a specific range (e.g. 'Customer_Data!A2:F')"""
        if not self.spreadsheet_id:
            logger.warning("No SPREADSHEET_ID configured.")
            return []
            
        try:
            sheet = self.service.spreadsheets()
            result = sheet.values().get(spreadsheetId=self.spreadsheet_id,
                                        range=range_name).execute()
            values = result.get('values', [])
            return values
        except Exception as e:
            logger.error(f"Error reading sheet {range_name}: {e}")
            return []

    def append_row(self, range_name: str, values: list):
        """Appends a row to the sheet"""
        if not self.spreadsheet_id:
            return
            
        try:
            body = {
                'values': [values]
            }
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id, range=range_name,
                valueInputOption='USER_ENTERED', body=body).execute()
        except Exception as e:
            logger.error(f"Error appending to sheet {range_name}: {e}")

sheets_client = SheetsManager()
