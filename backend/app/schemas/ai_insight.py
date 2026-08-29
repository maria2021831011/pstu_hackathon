from typing import List

from pydantic import BaseModel, Field


class CategoryInsight(BaseModel):
    category: str
    total: float
    count: int
    percentage: float = Field(ge=0, le=100)


class UnusualExpense(BaseModel):
    transaction_id: str
    amount: float
    counterparty: str
    created_at: str
    note: str = ""


class MonthlySummary(BaseModel):
    month: str
    spent: float
    received: float
    net: float
    count: int


class SavingSuggestion(BaseModel):
    title: str
    detail: str
    potential_savings: float


class AIInsightsResponse(BaseModel):
    currency: str
    generated_at: str
    health_score: int = Field(ge=0, le=100)
    health_label: str
    health_insight: str
    top_categories: List[CategoryInsight]
    monthly_summary: List[MonthlySummary]
    unusual_expenses: List[UnusualExpense]
    suggestions: List[SavingSuggestion]
    totals: dict
