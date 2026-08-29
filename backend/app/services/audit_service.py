"""Audit service — single entry point for logging user activity.

Failures are intentionally swallowed so logging never breaks business flow.
"""
import logging
from typing import Any, Dict, Optional

from fastapi import Request

from app.repositories.audit_log_repository import create_log

logger = logging.getLogger(__name__)


def _client_meta(request: Optional[Request]) -> Dict[str, Any]:
    if request is None:
        return {"ip": None, "user_agent": None}
    ip = None
    try:
        ip = request.client.host if request.client else None
    except Exception:
        ip = None
    ua = request.headers.get("user-agent") if request.headers else None
    return {"ip": ip, "user_agent": ua}


def log_event(
    user_id: Optional[str],
    action: str,
    *,
    request: Optional[Request] = None,
    resource: Optional[str] = None,
    resource_id: Optional[str] = None,
    status: str = "success",
    metadata: Optional[Dict[str, Any]] = None,
    message: Optional[str] = None,
) -> None:
    """Persist an audit entry. Never raises."""
    try:
        meta = _client_meta(request)
        create_log(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            status=status,
            ip=meta["ip"],
            user_agent=meta["user_agent"],
            metadata=metadata,
            message=message,
        )
    except Exception as exc:  # pragma: no cover - logging must not break flow
        logger.warning("audit_log_failed action=%s err=%s", action, exc)
