import logging

from app.db import connect

logger = logging.getLogger("flow")


def insert_order(user_id: int, menu_id: int, quantity: int, total_price: int) -> dict:
    logger.info("[4 Repository] INSERT INTO orders")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO orders (user_id, menu_id, quantity, total_price) VALUES (?, ?, ?, ?)",
            (user_id, menu_id, quantity, total_price),
        )
        return {"id": cur.lastrowid, "menu_id": menu_id, "quantity": quantity, "total_price": total_price}


def list_orders(user_id: int) -> list[dict]:
    logger.info("[4 Repository] SELECT orders JOIN menus WHERE user_id=…")
    with connect() as conn:
        rows = conn.execute(
            "SELECT o.id, m.name, o.quantity, o.total_price FROM orders o JOIN menus m ON m.id = o.menu_id "
            "WHERE o.user_id = ? ORDER BY o.id DESC",
            (user_id,),
        )
        return [dict(r) for r in rows]
