"""Audit log read endpoint. Users can fetch their own activity log."""
from fastapi import APIRouter, Depends, Query

from app.dependencies.auth import get_current_user
from app.repositories.audit_log_repository import get_user_logs
from app.services.audit_service import log_event
from app.utils.timezone import now_bd

router = APIRouter(
    prefix="/api/v1/audit",
    tags=["Audit"],
)


@router.get("/me")
def my_audit_log(
    limit: int = Query(50, ge=1, le=200),
    current_user: dict = Depends(get_current_user),
):
    user_id = str(current_user["_id"])
    items = get_user_logs(user_id, limit=limit)
    bd_now = now_bd()
    log_event(
        user_id=user_id,
        action="audit.view",
        resource="audit",
        metadata={"limit": limit, "returned": len(items)},
    )
    return {
        "user_id": user_id,
        "server_time_bd": bd_now.isoformat(),
        "count": len(items),
        "items": items,
    }
