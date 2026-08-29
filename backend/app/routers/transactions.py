from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user

from app.schemas.transaction import (
    TransactionHistoryResponse,
)

from app.services.transaction_service import (
    get_transaction_history,
)


router = APIRouter(
    prefix="/api/v1/transactions",
    tags=["Transactions"],
)


@router.get(
    "/history",
    response_model=list[TransactionHistoryResponse],
)
def transaction_history(
    current_user=Depends(get_current_user),
):
    return get_transaction_history(
        str(current_user["_id"])
    )