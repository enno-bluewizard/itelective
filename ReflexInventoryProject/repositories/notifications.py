from typing import Any

from ..core.database import DatabaseConnection, get_connection
from ..core.formatting import nice_datetime
from datetime import datetime


def create(
    db: DatabaseConnection,
    role: str,
    title: str,
    message: str,
    kind: str = "info",
    user_id: int | None = None,
) -> None:
    """Insert a notification using an existing connection (so it joins the caller's transaction)."""
    db.execute(
        """
        INSERT INTO notifications (role, user_id, kind, title, message, is_read, created_at)
        VALUES (%s, %s, %s, %s, %s, 0, %s)
        """,
        (role, user_id, kind, title[:255], message[:500], datetime.now()),
    )


def _where(role: str, user_id: int) -> tuple[str, tuple[Any, ...]]:
    if role == "admin":
        return "role = 'admin'", ()
    return "role = 'user' AND user_id = %s", (user_id,)


def latest(role: str, user_id: int, limit: int = 15) -> list[dict[str, Any]]:
    where, params = _where(role, user_id)
    with get_connection() as db:
        rows = db.execute(
            f"SELECT * FROM notifications WHERE {where} ORDER BY id DESC LIMIT {int(limit)}", params
        ).fetchall()
    return [
        {
            "id": row["id"],
            "kind": row["kind"],
            "title": row["title"],
            "message": row["message"],
            "is_read": bool(row["is_read"]),
            "time": nice_datetime(row["created_at"]),
        }
        for row in rows
    ]


def unread_count(role: str, user_id: int) -> int:
    where, params = _where(role, user_id)
    with get_connection() as db:
        return int(
            db.execute(f"SELECT COUNT(*) AS n FROM notifications WHERE {where} AND is_read = 0", params).fetchone()["n"]
        )


def mark_all_read(role: str, user_id: int) -> None:
    where, params = _where(role, user_id)
    with get_connection() as db:
        db.execute(f"UPDATE notifications SET is_read = 1 WHERE {where}", params)
