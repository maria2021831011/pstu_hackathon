from datetime import datetime, timezone

from fastapi import HTTPException

from app.repositories.money_request_repository import (
    create_money_request,
    get_money_request,
    get_user_money_requests,
    update_money_request_status,
)
from app.repositories.user_repository import find_user_by_email, find_user_by_id
from app.services.transfer_service import transfer_money


def create_money_request_for_user(requester_id: str, payer_email: str, amount: float, note: str | None = None):
    payer = find_user_by_email(payer_email)

    if not payer:
        raise HTTPException(status_code=404, detail="Payer not found")

    payer_id = str(payer["_id"])

    if requester_id == payer_id:
        raise HTTPException(status_code=400, detail="You cannot request money from yourself")

    request_data = {
        "requester_id": requester_id,
        "payer_id": payer_id,
        "payer_email": payer_email,
        "amount": amount,
        "currency": "BDT",
        "note": note,
        "status": "PENDING",
        "created_at": datetime.now(timezone.utc),
    }

    return create_money_request(request_data)


def list_money_requests(user_id: str):
    requests = get_user_money_requests(user_id)
    result = []

    for request in requests:
        result.append({
            "request_id": str(request["_id"]),
            "requester_id": request["requester_id"],
            "payer_id": request["payer_id"],
            "payer_email": request["payer_email"],
            "amount": request["amount"],
            "currency": request["currency"],
            "note": request.get("note"),
            "status": request["status"],
            "created_at": request["created_at"],
        })

    return result


def pay_money_request(request_id: str, payer_id: str):
    request = get_money_request(request_id)

    if not request:
        raise HTTPException(status_code=404, detail="Money request not found")

    if request["payer_id"] != payer_id:
        raise HTTPException(status_code=403, detail="You are not the payer for this request")

    if request["status"] == "PAID":
        raise HTTPException(status_code=400, detail="Request already paid")

    payer = find_user_by_id(payer_id)
    if not payer:
        raise HTTPException(status_code=404, detail="Payer not found")

    requester = find_user_by_id(request["requester_id"])
    if not requester:
        raise HTTPException(status_code=404, detail="Requester not found")

    transaction = transfer_money(
        sender_id=payer_id,
        receiver_email=requester["email"],
        amount=request["amount"],
        idempotency_key=f"money-request-{request_id}-{payer_id}",
    )

    update_money_request_status(request_id, "PAID")
    return transaction
