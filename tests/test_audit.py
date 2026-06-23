import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Base
from src.db.models import AuditLog
from src.core.audit import log_audit

def test_log_audit_writes_to_db():
    # Setup test in-memory db
    engine = create_engine("sqlite:///:memory:")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = Session()
    try:
        # Execute audit log
        log_audit(db, "resume_upload", "Uploaded John Doe resume version 1.")
        
        # Verify db entry
        log_entries = db.query(AuditLog).all()
        assert len(log_entries) == 1
        assert log_entries[0].action == "resume_upload"
        assert log_entries[0].details == "Uploaded John Doe resume version 1."
        assert log_entries[0].timestamp is not None
    finally:
        db.close()
