import logging
from typing import Optional
from sqlalchemy.orm import Session
from src.db.models import AuditLog

logger = logging.getLogger("ai_interview_assistant.core.audit")

class AuditLog:  # We can declare a local class or just insert in DB model directly.
    pass

# We will define a helper function to insert directly into the DB.
def log_audit(db: Session, action: str, details: str) -> None:
    """Inserts a structured log into the audit_logs table."""
    logger.info(f"AUDIT LOG - Action: {action} | Details: {details}")
    try:
        from src.db.models import AuditLog as DBAuditLog
        log_entry = DBAuditLog(
            action=action,
            details=details
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        logger.error(f"Failed to write audit log: {e}")
