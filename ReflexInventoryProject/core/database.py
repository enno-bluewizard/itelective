"""Database helper (MySQL, or SQLite when there is no MySQL) plus schema creation / migration / seeding."""

import os
import re
import sqlite3
import ssl
from datetime import datetime
from pathlib import Path
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from .. import config
from .photo_seed import seed_photo_products
from .security import hash_password


class DatabaseConnection:
    def __init__(self, database: str | None = config.MYSQL_DATABASE, autocommit: bool = False) -> None:
        options: dict[str, Any] = {"ssl": ssl.create_default_context()} if config.MYSQL_SSL else {}
        self._connection = pymysql.connect(
            **options,
            host=config.MYSQL_HOST,
            port=config.MYSQL_PORT,
            user=config.MYSQL_USER,
            password=config.MYSQL_PASSWORD,
            database=database,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=autocommit,
            connect_timeout=5,
        )

    def __enter__(self) -> "DatabaseConnection":
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> None:
        try:
            if exc_type is None:
                self._connection.commit()
            else:
                self._connection.rollback()
        finally:
            self._connection.close()

    def execute(self, query: str, parameters: tuple[Any, ...] = ()) -> Any:
        cursor = self._connection.cursor()
        cursor.execute(query, parameters)
        if cursor.description is None:
            cursor.close()
        return cursor

    def executemany(self, query: str, parameters: list[tuple[Any, ...]]) -> None:
        cursor = self._connection.cursor()
        cursor.executemany(query, parameters)
        cursor.close()

    def lastrowid(self) -> int:
        return int(self._connection.insert_id())


SQLITE_PATH = Path(__file__).resolve().parents[2] / "local_store.db"

sqlite3.register_adapter(datetime, lambda value: value.isoformat(" "))
sqlite3.register_converter("DATETIME", lambda raw: datetime.fromisoformat(raw.decode()))


def _to_sqlite(query: str) -> str:
    """Translate the small amount of MySQL-only syntax this app uses."""
    query = query.replace("%s", "?").replace(" FOR UPDATE", "")
    query = query.replace("INT NOT NULL AUTO_INCREMENT PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
    query = re.sub(r",\s*INDEX \w+ \([^)]*\)", "", query)
    return query.replace(" ENGINE=InnoDB DEFAULT CHARSET=utf8mb4", "")


class SqliteConnection(DatabaseConnection):
    def __init__(self) -> None:
        self._connection = sqlite3.connect(SQLITE_PATH, timeout=15, detect_types=sqlite3.PARSE_DECLTYPES)
        self._connection.row_factory = lambda cursor, row: {
            column[0]: value for column, value in zip(cursor.description, row)
        }
        self._last_id = 0

    def execute(self, query: str, parameters: tuple[Any, ...] = ()) -> Any:
        if "FOR UPDATE" in query and not self._connection.in_transaction:
            self._connection.execute("BEGIN IMMEDIATE")
        cursor = self._connection.execute(_to_sqlite(query), parameters)
        self._last_id = cursor.lastrowid or self._last_id
        return cursor

    def executemany(self, query: str, parameters: list[tuple[Any, ...]]) -> None:
        self._connection.executemany(_to_sqlite(query), parameters)

    def lastrowid(self) -> int:
        return int(self._last_id)


def _choose_sqlite() -> bool:
    """DB_ENGINE=mysql or sqlite forces one. Otherwise: MySQL if it answers, SQLite on a laptop without it."""
    engine = os.getenv("DB_ENGINE", "auto").lower()
    if engine in ("mysql", "sqlite"):
        return engine == "sqlite"
    if os.getenv("RENDER") or config.MYSQL_HOST not in ("127.0.0.1", "localhost"):
        return False  # an online app must never silently switch to an empty local database
    try:
        with DatabaseConnection(database=None):
            return False
    except pymysql.err.OperationalError as error:
        if error.args and error.args[0] != 2003:
            return False  # MySQL is running but refused us: show that error instead
        print(f"MySQL is not running, so the app is using a local database file: {SQLITE_PATH.name}")
        return True


USE_SQLITE = _choose_sqlite()


def get_connection() -> DatabaseConnection:
    return SqliteConnection() if USE_SQLITE else DatabaseConnection()


def _column_exists(connection: DatabaseConnection, table: str, column: str) -> bool:
    if USE_SQLITE:
        columns = connection.execute(f"PRAGMA table_info(`{table}`)").fetchall()
        return any(row["name"] == column for row in columns)
    row = connection.execute(
        """
        SELECT COUNT(*) AS n FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = %s AND column_name = %s
        """,
        (table, column),
    ).fetchone()
    return row["n"] > 0


def _add_column(connection: DatabaseConnection, table: str, column: str, ddl: str) -> None:
    if not _column_exists(connection, table, column):
        connection.execute(f"ALTER TABLE `{table}` ADD COLUMN {ddl}")


def initialize_database() -> None:
    """Create the database/tables if needed, migrate older schemas, seed demo accounts."""
    if not re.fullmatch(r"[A-Za-z0-9_]+", config.MYSQL_DATABASE):
        raise ValueError("MYSQL_DATABASE may contain only letters, numbers, and underscores.")

    if not USE_SQLITE:
        _create_mysql_database()
    _create_tables()


def _create_mysql_database() -> None:
    try:
        server_connection = DatabaseConnection(database=None, autocommit=True)
    except pymysql.err.OperationalError as error:
        raise RuntimeError(
            f"Could not connect to MySQL at {config.MYSQL_HOST}:{config.MYSQL_PORT} as '{config.MYSQL_USER}'.\n"
            "- On a laptop: open XAMPP and click Start next to MySQL.\n"
            "- Different database or password: set the MYSQL_* values in a .env file next to rxconfig.py.\n"
            f"Details: {error}"
        ) from None

    with server_connection as server:
        server.execute(
            f"CREATE DATABASE IF NOT EXISTS `{config.MYSQL_DATABASE}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )


def _create_tables() -> None:
    with get_connection() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                full_name VARCHAR(255) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(20) NOT NULL DEFAULT 'user',
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                category VARCHAR(255) NOT NULL,
                price DECIMAL(10, 2) NOT NULL,
                stock INT NOT NULL,
                archived TINYINT(1) NOT NULL DEFAULT 0
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        _add_column(db, "products", "image_url", "image_url VARCHAR(500) NOT NULL DEFAULT ''")

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                customer VARCHAR(255) NOT NULL,
                total DECIMAL(10, 2) NOT NULL,
                details TEXT NOT NULL,
                created_at DATETIME NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        _add_column(db, "orders", "user_id", "user_id INT NULL")
        _add_column(db, "orders", "status", "status VARCHAR(32) NOT NULL DEFAULT 'Placed'")

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS order_events (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                order_id INT NOT NULL,
                status VARCHAR(32) NOT NULL,
                note VARCHAR(255) NOT NULL DEFAULT '',
                created_at DATETIME NOT NULL,
                INDEX idx_order_events_order (order_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                role VARCHAR(20) NOT NULL,
                user_id INT NULL,
                kind VARCHAR(30) NOT NULL DEFAULT 'info',
                title VARCHAR(255) NOT NULL,
                message VARCHAR(500) NOT NULL DEFAULT '',
                is_read TINYINT(1) NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                INDEX idx_notifications_target (role, user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )

        # Seed demo accounts (password stored only as a salted hash).
        for username, full_name, password, role in config.DEFAULT_ACCOUNTS:
            exists = db.execute("SELECT id FROM users WHERE username = %s", (username,)).fetchone()
            if exists is None:
                db.execute(
                    "INSERT INTO users (username, full_name, password_hash, role) VALUES (%s, %s, %s, %s)",
                    (username, full_name, hash_password(password), role),
                )

        # Old checkouts were stored under the generic name "Customer": link them to the demo user.
        demo = db.execute("SELECT id FROM users WHERE username = 'user'").fetchone()
        if demo is not None:
            db.execute(
                "UPDATE orders SET user_id = %s WHERE user_id IS NULL AND customer = 'Customer'",
                (demo["id"],),
            )

        # Give pre-existing orders a first tracking event so their timeline is not empty.
        db.execute(
            """
            INSERT INTO order_events (order_id, status, note, created_at)
            SELECT o.id, 'Placed', 'Order placed', o.created_at FROM orders o
            WHERE NOT EXISTS (SELECT 1 FROM order_events e WHERE e.order_id = o.id)
            """
        )

        existing = db.execute("SELECT COUNT(*) AS count FROM products").fetchone()
        if existing["count"] == 0:
            db.executemany(
                "INSERT INTO products (name, category, price, stock, archived) VALUES (%s, %s, %s, %s, 0)",
                [
                    ("Wireless Mouse", "Accessories", 24.99, 32),
                    ("Mechanical Keyboard", "Accessories", 79.99, 8),
                    ("USB-C Hub", "Adapters", 39.50, 55),
                    ("27-inch Monitor", "Displays", 249.00, 4),
                    ("Laptop Stand", "Workspace", 35.00, 18),
                ],
            )

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS product_images (
                name VARCHAR(64) NOT NULL PRIMARY KEY,
                data MEDIUMBLOB NOT NULL
            )
            """
        )
        seed_photo_products(db)
