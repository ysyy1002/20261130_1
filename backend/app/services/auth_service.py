"""③ Service: 로그인 규칙. 비밀번호를 해시로 비교하고, 맞으면 토큰을 발급한다.

(맛보기) 실제 서비스의 로그인·토큰(JWT)·권한 설계는 "API 아키텍처 & 인증 보안" 과목에서 다룬다.
"""
import hmac
import logging
import secrets

from app.db import hash_password
from app.errors import AppError
from app.repositories import user_repo

logger = logging.getLogger("flow")


def login(username: str, password: str) -> dict:
    logger.info("[3 Service] 로그인 확인")
    user = user_repo.find_by_username(username)
    if user is None or not hmac.compare_digest(hash_password(password, user["salt"]), user["password_hash"]):
        raise AppError(401, "LOGIN_FAILED", "아이디 또는 비밀번호가 맞지 않습니다")
    token = secrets.token_urlsafe(24)
    user_repo.save_session(token, user["id"])
    logger.info("[3 Service] 토큰 발급 user_id=%s", user["id"])  # 토큰 값은 남기지 않는다
    return {"token": token, "username": user["username"]}


def user_from_token(token: str | None) -> dict:
    if not token:
        raise AppError(401, "UNAUTHORIZED", "로그인이 필요합니다")
    user = user_repo.find_user_by_token(token)
    if user is None:
        raise AppError(401, "UNAUTHORIZED", "로그인이 만료되었거나 올바르지 않습니다")
    return user
