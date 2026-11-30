import logging

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.deps import current_user
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI"])
logger = logging.getLogger("flow")


class RecommendIn(BaseModel):
    mood: str = Field(min_length=1, max_length=50)


@router.post("/recommend")
def recommend(body: RecommendIn, user: dict = Depends(current_user)):
    # 로그인한 사람만: AI 호출은 비용이 드니 아무나 부르지 못하게 한다
    logger.info("[2 Router] POST /ai/recommend 받음")
    return ai_service.recommend(body.mood)
