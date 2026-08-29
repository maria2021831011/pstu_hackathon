from datetime import datetime

from pydantic import BaseModel, Field


class TransferRequest(BaseModel):
    receiver_email: str
    amount: float = Field(gt=0)


class TransferResponse(BaseModel):
    transaction_id: str
    receiver_email: str
    amount: float
    currency: str
    status: str


class TransactionHistoryResponse(BaseModel):
    transaction_id: str
    sender_id: str
    receiver_id: str
    amount: float
    currency: str
    type: str
    status: str
    created_at: datetime