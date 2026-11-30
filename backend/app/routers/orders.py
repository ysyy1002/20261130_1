import logging

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.deps import current_user
from app.repositories import order_repo
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["주문"])
logger = logging.getLogger("flow")


class OrderIn(BaseModel):
    menu_id: int
    quantity: int = Field(ge=1, le=20)


@router.post("", status_code=201)
def create_order(body: OrderIn, user: dict = Depends(current_user)):
    logger.info("[2 Router] POST /orders 받음 (로그인 확인 통과 user_id=%s)", user["id"])
    return order_service.create_order(user["id"], body.menu_id, body.quantity)


@router.get("")
def my_orders(user: dict = Depends(current_user)):
    logger.info("[2 Router] GET /orders 받음")
    return order_repo.list_orders(user["id"])
