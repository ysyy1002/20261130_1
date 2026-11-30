"""④ Repository: SQL은 여기에만 있다."""
import logging

from app.db import connect

logger = logging.getLogger("flow")


def list_menus() -> list[dict]:
    logger.info("[4 Repository] SELECT * FROM menus")
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT id, name, price, category FROM menus ORDER BY id")]


def get_menu(menu_id: int) -> dict | None:
    logger.info("[4 Repository] SELECT menus WHERE id=%s", menu_id)
    with connect() as conn:
        row = conn.execute("SELECT id, name, price, category FROM menus WHERE id = ?", (menu_id,)).fetchone()
        return dict(row) if row else None
