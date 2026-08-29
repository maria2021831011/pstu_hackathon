from fastapi import APIRouter, Depends, Header, HTTPException, Request

from app.dependencies.auth import get_current_user

from app.schemas.transaction import (
    TransferRequest,
    TransferResponse,
)

from app.services.transfer_service import (
    transfer_money,
)
from app.services.audit_service import log_event


router = APIRouter(
    prefix="/api/v1/transfers",
    tags=["Money Transfer"],
)


@router.post(
    "",
    response_model=TransferResponse,
)
def transfer(
    data: TransferRequest,
    request: Request,
    idempotency_key: str = Header(...),
    current_user=Depends(get_current_user),
):
    user_id = str(current_user["_id"])
    try:
        result = transfer_money(
            sender_id=user_id,
            receiver_email=data.receiver_email,
            amount=data.amount,
            idempotency_key=idempotency_key,
        )
    except HTTPException as exc:
        log_event(
            user_id=user_id,
            action="transfer.create",
            request=request,
            status="failure",
            metadata={
                "receiver_email": data.receiver_email,
                "amount": data.amount,
                "reason": str(exc.detail),
            },
        )
        raise
    log_event(
        user_id=user_id,
        action="transfer.create",
        request=request,
        resource="transaction",
        resource_id=str(getattr(result, "transaction_id", "") or ""),
        metadata={"receiver_email": data.receiver_email, "amount": data.amount},
    )
    return result