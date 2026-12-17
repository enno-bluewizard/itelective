from typing import Any

from ..core.database import get_connection
from ..core.formatting import category_emoji, category_tile, money, stock_status
from ..core.uploads import image_src


def _serialize(row: dict[str, Any]) -> dict[str, Any]:
    stock = int(row["stock"])
    image = (row.get("image_url") or "").strip()
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": float(row["price"]),
        "price_text": money(row["price"]),
        "stock": stock,
        "status": stock_status(stock),
        "archived": bool(row["archived"]),
        "image_url": image_src(image),  # what the browser loads
        "image_raw": image,  # what is stored (used by the edit form)
        "has_image": bool(image),
        "emoji": category_emoji(row["category"]),
        "tile": category_tile(row["category"]),
    }


def list_products(include_archived: bool = True) -> list[dict[str, Any]]:
    """Newest product first."""
    query = "SELECT * FROM products"
    if not include_archived:
        query += " WHERE archived = 0"
    query += " ORDER BY id DESC"
    with get_connection() as db:
        rows = db.execute(query).fetchall()
    return [_serialize(row) for row in rows]


def create_product(name: str, category: str, price: float, stock: int, image_url: str) -> int:
    with get_connection() as db:
        db.execute(
            "INSERT INTO products (name, category, price, stock, archived, image_url) VALUES (%s, %s, %s, %s, 0, %s)",
            (name, category, price, stock, image_url),
        )
        return db.lastrowid()


def update_product(product_id: int, name: str, category: str, price: float, stock: int, image_url: str) -> None:
    with get_connection() as db:
        db.execute(
            "UPDATE products SET name = %s, category = %s, price = %s, stock = %s, image_url = %s WHERE id = %s",
            (name, category, price, stock, image_url, product_id),
        )


def toggle_archived(product_id: int) -> tuple[str, bool] | None:
    """Flip the archived flag. Returns (name, is_archived_now) or None if missing."""
    with get_connection() as db:
        row = db.execute("SELECT name, archived FROM products WHERE id = %s", (product_id,)).fetchone()
        if row is None:
            return None
        archived = 0 if row["archived"] else 1
        db.execute("UPDATE products SET archived = %s WHERE id = %s", (archived, product_id))
    return row["name"], bool(archived)


def category_names() -> list[str]:
    with get_connection() as db:
        rows = db.execute("SELECT DISTINCT category FROM products ORDER BY category").fetchall()
    seen: dict[str, str] = {}
    for row in rows:  # collapse "workspace" / "Workspace"
        seen.setdefault(row["category"].lower(), row["category"])
    return sorted(seen.values(), key=str.lower)
