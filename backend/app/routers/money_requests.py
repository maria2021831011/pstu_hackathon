from fastapi import APIRouter, Depends, HTTPException, Request

from app.dependencies.auth import get_current_user
from app.schemas.money_request import MoneyRequestCreate, MoneyRequestResponse
from app.services.money_request_service import (
    create_money_request_for_user,
    list_money_requests,
    pay_money_request,
)
from app.services.audit_service import log_event

router = APIRouter(
    prefix="/api/v1/money-requests",
    tags=["Money Requests"],
)


@router.post("", response_model=MoneyRequestResponse)
def create_request(
    data: MoneyRequestCreate,
    request: Request,
    current_user=Depends(get_current_user),
):
    user_id = str(current_user["_id"])
    request_obj = create_money_request_for_user(
        requester_id=user_id,
        payer_email=data.payer_email,
        amount=data.amount,
        note=data.note,
    )
    rid = str(request_obj["_id"])
    log_event(
        user_id=user_id,
        action="money_request.create",
        request=request,
        resource="money_request",
        resource_id=rid,
        metadata={"payer_email": data.payer_email, "amount": data.amount},
    )
    return {
        "request_id": rid,
        "requester_id": request_obj["requester_id"],
        "payer_id": request_obj["payer_id"],
        "payer_email": request_obj["payer_email"],
        "amount": request_obj["amount"],
        "currency": request_obj["currency"],
        "note": request_obj.get("note"),
        "status": request_obj["status"],
        "created_at": request_obj["created_at"],
    }


@router.get("")
def get_requests(current_user=Depends(get_current_user)):
    return list_money_requests(str(current_user["_id"]))


@router.post("/{request_id}/pay")
def pay_request(request_id: str, request: Request, current_user=Depends(get_current_user)):
    user_id = str(current_user["_id"])
    try:
        result = pay_money_request(request_id=request_id, payer_id=user_id)
    except HTTPException as exc:
        log_event(
            user_id=user_id,
            action="money_request.pay",
            request=request,
            resource="money_request",
            resource_id=request_id,
            status="failure",
            metadata={"reason": str(exc.detail)},
        )
        raise
    log_event(
        user_id=user_id,
        action="money_request.pay",
        request=request,
        resource="money_request",
        resource_id=request_id,
    )
    return result
