from pydantic import BaseModel, Field


class Participant(BaseModel):
    email: str
    amount: float = Field(gt=0)


class GroupRequestCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    participants: list[Participant]


class GroupRequestResponse(BaseModel):
    request_id: str
    title: str
    creator_id: str
    total_amount: float
    status: str
    participants: list[dict]