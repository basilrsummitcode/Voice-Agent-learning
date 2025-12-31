from sqlalchemy.orm import Session
from .database import  SessionLocal
from .db_models import Customer, AlertLog, CallLog, ActionLog
from .sheets_manager import sheets_client
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Sheet Ranges
SHEET_CUSTOMERS = "Customer_Data!A2:F" # Adapt columns 
SHEET_THRESHOLDS = "Threshold_Config!A2:B"
SHEET_ALERTS = "Notification_Log!A:F"
SHEET_CALLS = "Call_Log!A:H"
SHEET_ACTIONS = "Action_Log!A:E"

def sync_customers_from_sheets():
    """Reads Customer Data from Sheets and updates SQLite"""
    try:
        data = sheets_client.get_sheet_data(SHEET_CUSTOMERS)
        if not data:
            return
        
        db = SessionLocal()
        for row in data:
            # Assumes columns: CustomerID, Name, Phone, Email, Margin%, MT5_ID
            if len(row) < 5: continue
            
            try:
                c_id = row[0]
                margin_val = float(row[4].replace('%','')) if row[4] else 0.0
                
                customer = db.query(Customer).filter(Customer.id == c_id).first()
                if not customer:
                    customer = Customer(id=c_id)
                    db.add(customer)
                
                customer.name = row[1]
                customer.phone_number = row[2]
                customer.email = row[3]
                customer.margin_remaining_pct = margin_val
                customer.mt5_account_id = row[5] if len(row) > 5 else None
                customer.last_updated_ts = datetime.utcnow()
                
            except Exception as e:
                logger.error(f"Error parsing row {row}: {e}")
                continue
                
        db.commit()
        db.close()
        logger.info("Customer sync completed.")
    except Exception as e:
        logger.error(f"Sync customers failed: {e}")

def sync_logs_to_sheets():
    """Pushes unsynced logs from SQLite to Sheets"""
    db = SessionLocal()
    
    # 1. Alert Logs
    alerts = db.query(AlertLog).filter(AlertLog.synced_to_sheet == False).all()
    for alert in alerts:
        row = [
            str(alert.id), alert.customer_id, alert.alert_type, 
            alert.channel, str(alert.sent_ts), "SENT"
        ]
        sheets_client.append_row(SHEET_ALERTS, row)
        alert.synced_to_sheet = True
        
    # 2. Call Logs
    calls = db.query(CallLog).filter(CallLog.synced_to_sheet == False).all()
    for call in calls:
        row = [
             str(call.id), call.customer_id, call.trigger_reason,
             call.call_status, call.duration_seconds, call.customer_intent,
             call.transcript_summary, str(call.created_at)
        ]
        sheets_client.append_row(SHEET_CALLS, row)
        call.synced_to_sheet = True

    # 3. Action Logs
    actions = db.query(ActionLog).filter(ActionLog.synced_to_sheet == False).all()
    for action in actions:
        row = [
            str(action.id), action.customer_id, action.action_required,
            action.source, action.status
        ]
        sheets_client.append_row(SHEET_ACTIONS, row)
        action.synced_to_sheet = True
        
    db.commit()
    db.close()
    logger.info("Logs sync completed.")
