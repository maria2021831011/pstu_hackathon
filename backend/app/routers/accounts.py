from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user
from app.services.account_service import get_user_account


router = APIRouter(
    prefix="/api/v1/accounts",
    tags=["Accounts"],
)


@router.get("/me")
def get_my_account(
    current_user=Depends(get_current_user),
):
    return get_user_account(
        str(current_user["_id"])
    )