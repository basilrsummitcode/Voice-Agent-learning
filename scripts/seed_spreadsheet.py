from backend.sheets_manager import sheets_client
from backend.config import config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_initial_sheets():
    if not config.SPREADSHEET_ID:
        logger.error("SPREADSHEET_ID is missing in .env")
        return

    logger.info(f"Connecting to Spreadsheet: {config.SPREADSHEET_ID}")

    # 1. Customer Data
    # A=ID, B=Name, C=Phone, D=Email, E=Margin%, F=MT5_ID
    logger.info("Initializing Customer_Data...")
    sheets_client.append_row("Customer_Data!A1", ["customer_id", "name", "phone_number", "email", "margin_remaining_pct", "mt5_account_id"])
    sheets_client.append_row("Customer_Data!A2", ["CUST001", "John Doe", "+15550101", "john@example.com", "45%", "MT5_1001"])
    sheets_client.append_row("Customer_Data!A3", ["CUST002", "Alice Smith", "+15550102", "alice@example.com", "25%", "MT5_1002"]) # Red Alert Candidate
    sheets_client.append_row("Customer_Data!A4", ["CUST003", "Bob Jones", "+15550103", "bob@example.com", "10%", "MT5_1003"]) # Liquidation Candidate

    # 2. Threshold Data
    logger.info("Initializing Threshold_Config...")
    sheets_client.append_row("Threshold_Config!A1", ["config_key", "value"])
    sheets_client.append_row("Threshold_Config!A2", ["yellow_threshold", "40"])
    sheets_client.append_row("Threshold_Config!A3", ["red_threshold", "30"])
    sheets_client.append_row("Threshold_Config!A4", ["liquidation_threshold", "20"])

    # 3. Notification Log
    logger.info("Initializing Notification_Log (Headers)...")
    sheets_client.append_row("Notification_Log!A1", ["notification_id", "customer_id", "alert_type", "channel", "sent_time", "status"])

    # 4. Call Log
    logger.info("Initializing Call_Log (Headers)...")
    sheets_client.append_row("Call_Log!A1", ["call_id", "customer_id", "trigger_reason", "call_status", "duration", "intent", "summary", "timestamp"])

    # 5. Action Log
    logger.info("Initializing Action_Log (Headers)...")
    sheets_client.append_row("Action_Log!A1", ["action_id", "customer_id", "action_required", "source", "status"])

    logger.info("✅ Spreadsheet successfully populated with dummy data.")

if __name__ == "__main__":
    create_initial_sheets()
