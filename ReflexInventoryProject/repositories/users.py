import re
from typing import Any

from ..core.database import get_connection
from ..core.security import hash_password, verify_password


class RegistrationError(ValueError):
    pass


def authenticate(username: str, password: str) -> dict[str, Any] | None:
    with get_connection() as db:
        row = db.execute(
            "SELECT id, username, full_name, password_hash, role FROM users WHERE username = %s",
            (username.strip().lower(),),
        ).fetchone()
    if row is None or not verify_password(password, row["password_hash"]):
        return None
    return {"id": row["id"], "username": row["username"], "full_name": row["full_name"], "role": row["role"]}


def register_customer(username: str, full_name: str, password: str) -> None:
    username = username.strip().lower()
    full_name = full_name.strip()
    if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
        raise RegistrationError("Username must be 3-30 letters, numbers or underscores.")
    if not full_name:
        raise RegistrationError("Please enter your name.")
    if len(password) < 6:
        raise RegistrationError("Password must be at least 6 characters.")
    with get_connection() as db:
        if db.execute("SELECT id FROM users WHERE username = %s", (username,)).fetchone():
            raise RegistrationError("That username is already taken.")
        db.execute(
            "INSERT INTO users (username, full_name, password_hash, role) VALUES (%s, %s, %s, 'user')",
            (username, full_name, hash_password(password)),
        )
