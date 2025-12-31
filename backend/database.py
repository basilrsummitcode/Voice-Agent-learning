from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Using SQLite for local development/deployment
SQLALCHEMY_DATABASE_URL = "sqlite:///./margin_alert_system.db"
# For production cloud run, we might swap this to a mounted volume or Cloud SQL later if needed,
# but for this specific "Synced" architecture, a local SQLite file is intended.

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
