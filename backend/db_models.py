from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Enum
from .database import Base
from datetime import datetime
import datetime as dt

class Customer(Base):
    __tablename__ = "customers"

    id = Column(String, primary_key=True, index=True)  # Google Sheet Row ID or explicit ID
    name = Column(String)
    phone_number = Column(String, index=True)
    email = Column(String)
    margin_remaining_pct = Column(Float)
    mt5_account_id = Column(String)
    last_updated_ts = Column(DateTime, default=dt.datetime.utcnow)

class AlertLog(Base):
    __tablename__ = "alert_logs"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, index=True)
    alert_type = Column(String)  # 'YELLOW', 'RED', 'LIQUIDATION'
    channel = Column(String)     # 'SMS', 'WHATSAPP', 'EMAIL'
    sent_ts = Column(DateTime, default=dt.datetime.utcnow)
    
    # Sync Status
    synced_to_sheet = Column(Boolean, default=False)

class CallLog(Base):
    __tablename__ = "call_logs"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, index=True)
    trigger_reason = Column(String) # 'RED_ESCALATION', 'LIQUIDATION'
    call_status = Column(String)    # 'COMPLETED', 'NO_ANSWER', 'FAILED'
    duration_seconds = Column(Integer, default=0)
    customer_intent = Column(String, nullable=True) # 'TOP_UP', 'CLOSE', 'SPEAK_ADMIN'
    transcript_summary = Column(String, nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    
    # Sync Status
    synced_to_sheet = Column(Boolean, default=False)

class ActionLog(Base):
    __tablename__ = "action_logs"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, index=True)
    action_required = Column(String) # 'CLOSE_POSITIONS', 'TOP_UP'
    source = Column(String)          # 'VOICE_AGENT', 'LINK_CLICK'
    status = Column(String, default="PENDING")
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    
    # Sync Status
    synced_to_sheet = Column(Boolean, default=False)
