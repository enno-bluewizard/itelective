from collections import Counter
from datetime import date, timedelta
from typing import Any

from .. import config
from ..core.database import get_connection
from ..core.formatting import money
from .orders import STATUSES, parse_details

PALETTE = ["#6366f1", "#22c55e", "#f59e0b", "#06b6d4", "#ec4899", "#8b5cf6", "#ef4444", "#14b8a6"]
STATUS_FILL = {
    "Placed": "#94a3b8",
    "Packed": "#f59e0b",
    "Shipped": "#3b82f6",
    "Out for Delivery": "#8b5cf6",
    "Delivered": "#22c55e",
}


def dashboard_data(days: int = 14) -> dict[str, Any]:
    with get_connection() as db:
        orders = db.execute("SELECT total, details, created_at, status FROM orders").fetchall()
        products = db.execute("SELECT category, stock, archived FROM products").fetchall()

    revenue = sum(float(o["total"]) for o in orders)

    # Sales per day (last N days, zero-filled so the chart has no gaps)
    today = date.today()
    per_day: dict[date, list[float]] = {today - timedelta(days=i): [0.0, 0] for i in range(days - 1, -1, -1)}
    for order in orders:
        day = order["created_at"].date()
        if day in per_day:
            per_day[day][0] += float(order["total"])
            per_day[day][1] += 1
    sales = [
        {"day": d.strftime("%b %d"), "revenue": round(v[0], 2), "orders": int(v[1])}
        for d, v in per_day.items()
    ]

    # Best sellers by units
    units: Counter[str] = Counter()
    for order in orders:
        for name, qty in parse_details(order["details"]):
            units[name] += qty
    top = [
        {"name": (name if len(name) <= 24 else name[:23] + "…"), "units": qty}
        for name, qty in units.most_common(6)
    ]

    # Stock per category (active products only)
    stock: Counter[str] = Counter()
    labels: dict[str, str] = {}
    for p in products:
        if not p["archived"]:
            key = p["category"].lower()
            labels.setdefault(key, p["category"])
            stock[key] += int(p["stock"])
    by_category = [
        {"category": labels[k], "stock": v, "fill": PALETTE[i % len(PALETTE)]}
        for i, (k, v) in enumerate(stock.most_common(8))
    ]

    statuses = Counter(o["status"] for o in orders)
    status_pie = [
        {"name": s, "value": statuses[s], "fill": STATUS_FILL[s]} for s in STATUSES if statuses[s]
    ]

    active = [p for p in products if not p["archived"]]
    return {
        "stats": {
            "revenue": money(revenue),
            "orders": len(orders),
            "products": len(active),
            "low_stock": sum(1 for p in active if int(p["stock"]) <= config.LOW_STOCK_LIMIT),
            "to_ship": sum(1 for o in orders if o["status"] != "Delivered"),
        },
        "sales": sales,
        "top_products": top,
        "stock_by_category": by_category,
        "status_pie": status_pie,
    }
