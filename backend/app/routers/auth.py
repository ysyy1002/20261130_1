import logging

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.deps import current_user
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["인증"])
logger = logging.getLogger("flow")


class LoginIn(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(body: LoginIn):
    logger.info("[2 Router] POST /auth/login 받음")  # 비밀번호는 남기지 않는다
    return auth_service.login(body.username, body.password)


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return user
