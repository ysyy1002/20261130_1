"""⑤ DB: SQLite 파일 하나에 표(table)를 만들고, 처음 실행할 때 예시 데이터를 넣는다.

교과3에서 이 부분이 PostgreSQL 같은 DB 서버로 바뀐다. Repository만 이 파일을 쓴다.
"""
import hashlib
import logging
import os
import sqlite3

from app.config import DB_PATH

logger = logging.getLogger("flow")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id)
);
CREATE TABLE IF NOT EXISTS menus (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL, category TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    menu_id INTEGER NOT NULL REFERENCES menus(id), quantity INTEGER NOT NULL, total_price INTEGER NOT NULL
);
"""

SEED_MENUS = [("아메리카노", 4000, "coffee"), ("카페라떼", 4500, "coffee"), ("얼그레이", 4000, "tea"), ("치즈케이크", 6000, "dessert")]
# 실습용 계정 (로컬 데모 전용 값)
DEMO_USER, DEMO_PASSWORD = "demo", "demo1234"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: str) -> str:
    """비밀번호는 되돌릴 수 없게 바꿔서 저장한다 (원래 비밀번호는 DB에 없다)."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM menus").fetchone()[0] == 0:
            conn.executemany("INSERT INTO menus (name, price, category) VALUES (?, ?, ?)", SEED_MENUS)
            salt = os.urandom(8).hex()
            conn.execute(
                "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                (DEMO_USER, hash_password(DEMO_PASSWORD, salt), salt),
            )
            logger.info("[5 DB] 처음 실행: 표 만들고 예시 데이터 넣음 → %s", DB_PATH)
