"""③ Service: 주문 규칙 (메뉴가 있는지, 합계 계산)."""
import logging

from app.errors import AppError
from app.repositories import menu_repo, order_repo

logger = logging.getLogger("flow")


def create_order(user_id: int, menu_id: int, quantity: int) -> dict:
    logger.info("[3 Service] 주문 규칙 확인 menu_id=%s quantity=%s", menu_id, quantity)
    menu = menu_repo.get_menu(menu_id)
    if menu is None:
        raise AppError(404, "MENU_NOT_FOUND", f"{menu_id}번 메뉴가 없습니다")
    order = order_repo.insert_order(user_id, menu_id, quantity, menu["price"] * quantity)
    return {**order, "name": menu["name"]}
