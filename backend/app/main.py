"""① 서버 시작점: 부품을 조립한다.

실행 (demo_fullstack/backend 에서):  uvicorn app.main:app --reload --port 8000
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.db import init_db
from app.errors import register_error_handlers
from app.routers import ai, auth, menus, orders

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")



@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # 서버가 켜질 때 DB 표를 준비한다
    yield


app = FastAPI(title="카페 풀스택 데모", lifespan=lifespan)

# ⑥ CORS: 브라우저가 "다른 주소(5500)의 화면이 이 서버(8000)를 불러도 되나?" 물을 때 허락할 주소 목록
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

register_error_handlers(app)
app.include_router(menus.router)
app.include_router(auth.router)
app.include_router(orders.router)
app.include_router(ai.router)

