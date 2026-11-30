"""⑦ 인증 확인: 요청 헤더 Authorization: Bearer <토큰> 에서 누구인지 알아낸다."""
from fastapi import Header

from app.services import auth_service


def current_user(authorization: str | None = Header(default=None)) -> dict:
    token = authorization.removeprefix("Bearer ").strip() if authorization else None
    return auth_service.user_from_token(token)
