from app.repositories.transaction_repository import (
    get_user_transactions,
)


def get_transaction_history(
    user_id: str,
):
    transactions = get_user_transactions(
        user_id
    )

    return [
        {
            "transaction_id": str(
                transaction["_id"]
            ),
            "sender_id": transaction["sender_id"],
            "receiver_id": transaction["receiver_id"],
            "amount": transaction["amount"],
            "currency": transaction["currency"],
            "type": transaction["type"],
            "status": transaction["status"],
            "created_at": transaction["created_at"],
        }
        for transaction in transactions
    ]