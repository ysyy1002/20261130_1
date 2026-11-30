import logging

from app.db import connect

logger = logging.getLogger("flow")


def find_by_username(username: str) -> dict | None:
    logger.info("[4 Repository] SELECT users WHERE username=…")
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None


def save_session(token: str, user_id: int) -> None:
    with connect() as conn:
        conn.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user_id))


def find_user_by_token(token: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT u.id, u.username FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?", (token,)
        ).fetchone()
        return dict(row) if row else None
