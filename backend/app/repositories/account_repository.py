from datetime import datetime, timezone

from app.core.database import accounts_collection


def find_account_by_user_id(user_id: str):
    return accounts_collection.find_one(
        {
            "user_id": user_id
        }
    )


def create_account(user_id: str):
    account = {
        "user_id": user_id,
        "balance": 100000.00,
        "currency": "BDT",
        "created_at": datetime.now(timezone.utc),
    }

    result = accounts_collection.insert_one(account)

    return {
        **account,
        "id": str(result.inserted_id),
    }


def decrease_balance(
    user_id: str,
    amount: float,
    session,
):
    return accounts_collection.update_one(
        {
            "user_id": user_id,
            "balance": {
                "$gte": amount
            },
        },
        {
            "$inc": {
                "balance": -amount
            }
        },
        session=session,
    )


def increase_balance(
    user_id: str,
    amount: float,
    session,
):
    return accounts_collection.update_one(
        {
            "user_id": user_id
        },
        {
            "$inc": {
                "balance": amount
            }
        },
        session=session,
    )