"""② Router: 요청을 받아 Service/Repository에 넘긴다."""
import logging

from fastapi import APIRouter

from app.repositories import menu_repo

router = APIRouter(prefix="/menus", tags=["메뉴"])
logger = logging.getLogger("flow")


@router.get("")
def list_menus():
    logger.info("[2 Router] GET /menus 받음")
    return menu_repo.list_menus()  # 규칙이 없는 단순 조회는 Repository를 바로 불러도 된다
