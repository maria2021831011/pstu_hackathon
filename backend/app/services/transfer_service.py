from fastapi import HTTPException

from app.core.database import client

from app.repositories.account_repository import (
    decrease_balance,
    increase_balance,
    find_account_by_user_id,
)

from app.repositories.transaction_repository import (
    create_transaction,
    find_by_idempotency_key,
)

from app.repositories.user_repository import (
    find_user_by_email,
)


def transfer_money(
    sender_id: str,
    receiver_email: str,
    amount: float,
    idempotency_key: str,
):

    # 1. Prevent duplicate requests
    existing = find_by_idempotency_key(
        idempotency_key
    )

    if existing:
        return {
            "transaction_id": str(
                existing["_id"]
            ),
            "receiver_email": receiver_email,
            "amount": existing["amount"],
            "currency": existing["currency"],
            "status": existing["status"],
        }

    # 2. Find receiver
    receiver = find_user_by_email(
        receiver_email
    )

    if not receiver:
        raise HTTPException(
            status_code=404,
            detail="Receiver not found",
        )

    receiver_id = str(
        receiver["_id"]
    )

    # 3. Prevent self-transfer
    if sender_id == receiver_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot transfer money to yourself",
        )

    # 4. Check sender account
    sender_account = find_account_by_user_id(
        sender_id
    )

    if not sender_account:
        raise HTTPException(
            status_code=404,
            detail="Sender account not found",
        )

    # 5. Atomic transaction
    with client.start_session() as session:

        with session.start_transaction():

            # Debit sender
            debit = decrease_balance(
                sender_id,
                amount,
                session,
            )

            if debit.modified_count != 1:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient balance",
                )

            # Credit receiver
            credit = increase_balance(
                receiver_id,
                amount,
                session,
            )

            if credit.modified_count != 1:
                raise HTTPException(
                    status_code=500,
                    detail="Receiver account update failed",
                )

            # Record transaction
            transaction = create_transaction(
                sender_id=sender_id,
                receiver_id=receiver_id,
                amount=amount,
                idempotency_key=idempotency_key,
                session=session,
            )

    return {
        "transaction_id": transaction[
            "transaction_id"
        ],
        "receiver_email": receiver_email,
        "amount": amount,
        "currency": "BDT",
        "status": "COMPLETED",
    }