from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user

from app.schemas.group_request import (
    GroupRequestCreate,
    GroupRequestResponse,
)

from app.services.group_request_service import (
    create_group_request,
    list_group_requests,
    pay_group_request,
)


router = APIRouter(
    prefix="/api/v1/group-requests",
    tags=["Group Money Requests"],
)


@router.post(
    "",
    response_model=GroupRequestResponse,
)
def create_request(
    data: GroupRequestCreate,
    current_user=Depends(get_current_user),
):
    return create_group_request(
        creator_id=str(current_user["_id"]),
        title=data.title,
        participants=data.participants,
    )


@router.get("")
def get_requests(
    current_user=Depends(get_current_user),
):
    return list_group_requests(
        str(current_user["_id"])
    )


@router.post("/{request_id}/pay")
def pay_request(
    request_id: str,
    current_user=Depends(get_current_user),
):
    return pay_group_request(
        request_id=request_id,
        user_id=str(current_user["_id"]),
    )