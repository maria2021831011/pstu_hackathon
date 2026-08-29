from datetime import datetime, timezone

from app.core.database import transactions_collection


def find_by_idempotency_key(
    idempotency_key: str,
):
    return transactions_collection.find_one(
        {
            "idempotency_key": idempotency_key
        }
    )


def create_transaction(
    sender_id: str,
    receiver_id: str,
    amount: float,
    idempotency_key: str,
    session,
):
    transaction = {
        "sender_id": sender_id,
        "receiver_id": receiver_id,
        "amount": amount,
        "currency": "BDT",
        "type": "TRANSFER",
        "status": "COMPLETED",
        "idempotency_key": idempotency_key,
        "created_at": datetime.now(timezone.utc),
    }

    result = transactions_collection.insert_one(
        transaction,
        session=session,
    )

    return {
        "transaction_id": str(result.inserted_id),
        **transaction,
    }
def get_user_transactions(
    user_id: str,
    limit: int = 50,
):
    transactions = transactions_collection.find(
        {
            "$or": [
                {"sender_id": user_id},
                {"receiver_id": user_id},
            ]
        }
    ).sort(
        "created_at",
        -1,
    ).limit(limit)

    return list(transactions)