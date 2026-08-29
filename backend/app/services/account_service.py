from fastapi import HTTPException

from app.repositories.account_repository import (
    create_account,
    find_account_by_user_id,
)


INITIAL_BALANCE = 100000.00


def create_initial_account(user_id: str):

    existing_account = find_account_by_user_id(user_id)

    if existing_account:
        return existing_account

    return create_account(user_id)


def get_user_account(user_id: str):

    account = find_account_by_user_id(user_id)

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found",
        )

    return {
        "id": str(account["_id"]),
        "user_id": account["user_id"],
        "balance": account["balance"],
        "currency": account["currency"],
    }