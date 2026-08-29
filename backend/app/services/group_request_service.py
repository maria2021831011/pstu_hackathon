from datetime import datetime, timezone

from fastapi import HTTPException

from app.repositories.user_repository import (
    find_user_by_email,
    find_user_by_id,
)

from app.repositories.group_request_repository import (
    create_group_request as create_group_request_repo,
    get_user_group_requests,
    get_group_request,
    update_participant_status,
)

from app.services.transfer_service import transfer_money


def create_group_request(
    creator_id: str,
    title: str,
    participants: list,
):
    if not participants:
        raise HTTPException(
            status_code=400,
            detail="At least one participant is required",
        )

    participant_data = []
    total_amount = 0
    used_users = set()

    for participant in participants:
        user = find_user_by_email(participant.email)

        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"User not found: {participant.email}",
            )

        user_id = str(user["_id"])

        if user_id == creator_id:
            raise HTTPException(
                status_code=400,
                detail="Creator cannot be a participant",
            )

        if user_id in used_users:
            raise HTTPException(
                status_code=400,
                detail="Duplicate participant",
            )

        used_users.add(user_id)

        amount = participant.amount

        participant_data.append({
            "user_id": user_id,
            "email": participant.email,
            "amount": amount,
            "status": "PENDING",
        })

        total_amount += amount

    data = {
        "creator_id": creator_id,
        "title": title,
        "total_amount": total_amount,
        "status": "PENDING",
        "participants": participant_data,
        "created_at": datetime.now(timezone.utc),
    }

    return create_group_request_repo(data)


def list_group_requests(user_id: str):
    requests = get_user_group_requests(user_id)

    result = []

    for request in requests:
        result.append({
            "request_id": str(request["_id"]),
            "title": request["title"],
            "creator_id": request["creator_id"],
            "total_amount": request["total_amount"],
            "status": request["status"],
            "participants": request["participants"],
        })

    return result


def pay_group_request(
    request_id: str,
    user_id: str,
):
    request = get_group_request(request_id)

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Group request not found",
        )

    participant = next(
        (
            p
            for p in request["participants"]
            if p["user_id"] == user_id
        ),
        None,
    )

    if not participant:
        raise HTTPException(
            status_code=403,
            detail="You are not part of this request",
        )

    if participant["status"] == "PAID":
        raise HTTPException(
            status_code=400,
            detail="Already paid",
        )

    creator_user = find_user_by_id(request["creator_id"])

    if not creator_user:
        raise HTTPException(
            status_code=404,
            detail="Creator not found",
        )

    transaction = transfer_money(
        sender_id=user_id,
        receiver_email=creator_user["email"],
        amount=participant["amount"],
        idempotency_key=f"group-{request_id}-{user_id}",
    )

    update_participant_status(
        request_id=request_id,
        user_id=user_id,
        status="PAID",
    )

    updated_request = get_group_request(request_id)

    all_paid = all(
        p["status"] == "PAID"
        for p in updated_request["participants"]
    )

    if all_paid:
        from app.core.database import group_requests_collection
        from bson import ObjectId

        group_requests_collection.update_one(
            {"_id": ObjectId(request_id)},
            {"$set": {"status": "COMPLETED"}},
        )

    return transaction