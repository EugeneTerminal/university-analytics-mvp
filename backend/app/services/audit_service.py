from typing import Any

from sqlalchemy.orm import Session

from app.models.entities import AuditLog, User


def log_action(db: Session, user: User | None, action: str, entity_type: str, entity_id: str | int, payload: dict[str, Any] | None = None) -> None:
    audit_log = AuditLog(
        user_id=user.id if user else None,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        payload_json=payload or {},
    )
    db.add(audit_log)
