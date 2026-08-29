from pydantic import BaseModel


class AccountResponse(BaseModel):
    id: str
    user_id: str
    balance: float
    currency: str