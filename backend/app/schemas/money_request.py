from datetime import datetime

from pydantic import BaseModel, Field


class MoneyRequestCreate(BaseModel):
    payer_email: str
    amount: float = Field(gt=0)
    note: str | None = None


class MoneyRequestResponse(BaseModel):
    request_id: str
    requester_id: str
    payer_id: str
    payer_email: str
    amount: float
    currency: str
    note: str | None = None
    status: str
    created_at: datetime
