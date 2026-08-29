from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user
from app.schemas.ai_insight import AIInsightsResponse
from app.services.ai_insight_service import get_ai_insights


router = APIRouter(
    prefix="/api/v1/ai",
    tags=["AI"],
)


@router.get(
    "/insights",
    response_model=AIInsightsResponse,
    summary="AI Smart Spending Assistant insights",
)
def ai_insights(current_user=Depends(get_current_user)):
    return get_ai_insights(str(current_user["_id"]))
