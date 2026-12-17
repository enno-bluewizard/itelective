import re
from datetime import datetime
from typing import Any

from .. import config
from ..core.database import get_connection
from ..core.formatting import money, nice_datetime
from . import notifications

STATUSES = [step[0] for step in config.ORDER_FLOW]
STATUS_COLORS = {
    "Placed": "gray",
    "Packed": "amber",
    "Shipped": "blue",
    "Out for Delivery": "violet",
    "Delivered": "green",
}


class CheckoutError(Exception):
    pass


def tracking_number(order_id: int) -> str:
    return f"RFX{order_id:08d}PH"


def _serialize(row: dict[str, Any]) -> dict[str, Any]:
    status = row["status"] if row["status"] in STATUSES else "Placed"
    index = STATUSES.index(status)
    next_status = STATUSES[index + 1] if index + 1 < len(STATUSES) else ""
    return {
        "id": row["id"],
        "tracking_no": tracking_number(row["id"]),
        "customer": row["customer"],
        "total_text": money(row["total"]),
        "details": row["details"],
        "created_at": nice_datetime(row["created_at"]),
        "status": status,
        "color": STATUS_COLORS[status],
        "next_status": next_status,
        "progress": int(round(100 * (index + 1) / len(STATUSES))),
    }


def list_orders(user_id: int | None = None, limit: int = 100) -> list[dict[str, Any]]:
    query = "SELECT * FROM orders"
    params: tuple[Any, ...] = ()
    if user_id is not None:
        query += " WHERE user_id = %s"
        params = (user_id,)
    query += f" ORDER BY id DESC LIMIT {int(limit)}"
    with get_connection() as db:
        rows = db.execute(query, params).fetchall()
    return [_serialize(row) for row in rows]


def tracking_steps(order_id: int) -> list[dict[str, Any]]:
    """Shopee-style timeline: every stage of the flow, flagged done/current, with timestamps."""
    with get_connection() as db:
        order = db.execute("SELECT status FROM orders WHERE id = %s", (order_id,)).fetchone()
        events = db.execute(
            "SELECT status, created_at FROM order_events WHERE order_id = %s ORDER BY id", (order_id,)
        ).fetchall()
    if order is None:
        return []
    current = STATUSES.index(order["status"]) if order["status"] in STATUSES else 0
    times = {event["status"]: nice_datetime(event["created_at"]) for event in events}
    steps = []
    for index, (status, title, description) in enumerate(config.ORDER_FLOW):
        steps.append(
            {
                "title": title,
                "description": description,
                "time": times.get(status, ""),
                "done": index <= current,
                "current": index == current,
            }
        )
    return steps


def place_order(user_id: int, customer: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate against live stock, deduct it, record the order and notify the admin — atomically."""
    if not items:
        raise CheckoutError("Your cart is empty.")
    now = datetime.now()
    with get_connection() as db:
        total = 0.0
        details: list[str] = []
        for item in sorted(items, key=lambda i: i["id"]):  # stable lock order avoids deadlocks
            quantity = int(item["quantity"])
            row = db.execute(
                "SELECT id, name, price, stock, archived FROM products WHERE id = %s FOR UPDATE",
                (item["id"],),
            ).fetchone()
            if row is None or row["archived"]:
                raise CheckoutError(f"{item['name']} is no longer available.")
            if int(row["stock"]) < quantity:
                raise CheckoutError(f"Only {row['stock']} of {row['name']} left in stock.")
            total += float(row["price"]) * quantity
            details.append(f"{row['name']} x{quantity}")
            new_stock = int(row["stock"]) - quantity
            db.execute("UPDATE products SET stock = %s WHERE id = %s", (new_stock, row["id"]))
            if new_stock <= config.LOW_STOCK_LIMIT:
                notifications.create(
                    db,
                    "admin",
                    "Out of stock" if new_stock == 0 else "Low stock",
                    f"{row['name']} has {new_stock} left.",
                    kind="stock",
                )
        total = round(total, 2)
        db.execute(
            "INSERT INTO orders (customer, total, details, created_at, user_id, status) VALUES (%s, %s, %s, %s, %s, 'Placed')",
            (customer, total, ", ".join(details), now, user_id),
        )
        order_id = db.lastrowid()
        db.execute(
            "INSERT INTO order_events (order_id, status, note, created_at) VALUES (%s, 'Placed', 'Order placed', %s)",
            (order_id, now),
        )
        notifications.create(
            db,
            "admin",
            f"New order #{order_id}",
            f"{customer} ordered {len(items)} item(s) — {money(total)}",
            kind="order",
        )
    return {"id": order_id, "total": total}


def advance_status(order_id: int) -> tuple[str, str] | None:
    """Move an order to its next tracking stage and notify the customer.
    Returns (tracking_no, new_status), or None if it cannot advance."""
    with get_connection() as db:
        order = db.execute("SELECT id, user_id, status FROM orders WHERE id = %s FOR UPDATE", (order_id,)).fetchone()
        if order is None or order["status"] not in STATUSES:
            return None
        index = STATUSES.index(order["status"])
        if index + 1 >= len(STATUSES):
            return None
        new_status = STATUSES[index + 1]
        db.execute("UPDATE orders SET status = %s WHERE id = %s", (new_status, order_id))
        db.execute(
            "INSERT INTO order_events (order_id, status, note, created_at) VALUES (%s, %s, %s, %s)",
            (order_id, new_status, new_status, datetime.now()),
        )
        if order["user_id"]:
            title = config.ORDER_FLOW[index + 1][1]
            notifications.create(
                db,
                "user",
                f"Order #{order_id}: {title}",
                config.ORDER_FLOW[index + 1][2],
                kind="tracking",
                user_id=order["user_id"],
            )
    return tracking_number(order_id), new_status


_LINE = re.compile(r"(.+?) x(\d+)(?:, |$)")


def parse_details(details: str) -> list[tuple[str, int]]:
    """'Mouse x2, Keyboard x1' -> [('Mouse', 2), ('Keyboard', 1)] (works for legacy rows too)."""
    return [(name.strip(), int(qty)) for name, qty in _LINE.findall(details)]
