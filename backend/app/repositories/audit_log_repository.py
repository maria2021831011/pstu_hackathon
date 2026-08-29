"""Audit log persistence for user activity tracking.

Stores immutable entries: user_id, action, resource, metadata, ip, user_agent,
and both UTC and BD timestamps.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from bson import ObjectId

from app.core.database import audit_logs_collection
from app.utils.timezone import now_bd, now_utc


def create_log(
    user_id: Optional[str],
    action: str,
    *,
    resource: Optional[str] = None,
    resource_id: Optional[str] = None,
    status: str = "success",
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
    message: Optional[str] = None,
) -> str:
    """Insert one audit log entry. Returns the inserted document id as string."""
    utc_now = now_utc()
    bd_now = now_bd()

    doc = {
        "user_id": str(user_id) if user_id else None,
        "action": action,
        "resource": resource,
        "resource_id": resource_id,
        "status": status,
        "ip": ip,
        "user_agent": user_agent,
        "metadata": metadata or {},
        "message": message,
        "created_at_utc": utc_now,
        "created_at_bd": bd_now,
    }

    result = audit_logs_collection.insert_one(doc)
    return str(result.inserted_id)


def get_user_logs(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Fetch the most recent audit logs for a user (BD timestamps serialized)."""
    cursor = (
        audit_logs_collection.find({"user_id": str(user_id)})
        .sort("created_at_utc", -1)
        .limit(int(limit))
    )
    out: List[Dict[str, Any]] = []
    for doc in cursor:
        out.append({
            "id": str(doc.get("_id")),
            "user_id": doc.get("user_id"),
            "action": doc.get("action"),
            "resource": doc.get("resource"),
            "resource_id": doc.get("resource_id"),
            "status": doc.get("status"),
            "ip": doc.get("ip"),
            "user_agent": doc.get("user_agent"),
            "metadata": doc.get("metadata") or {},
            "message": doc.get("message"),
            "created_at_utc": doc["created_at_utc"].isoformat() if isinstance(doc.get("created_at_utc"), datetime) else doc.get("created_at_utc"),
            "created_at_bd": doc["created_at_bd"].isoformat() if isinstance(doc.get("created_at_bd"), datetime) else doc.get("created_at_bd"),
        })
    return out
