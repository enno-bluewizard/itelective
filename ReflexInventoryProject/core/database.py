"""MySQL connection helper plus schema creation / migration / seeding."""

import re
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from .. import config
from .photo_seed import seed_photo_products
from .security import hash_password


class DatabaseConnection:
    def __init__(self, database: str | None = config.MYSQL_DATABASE, autocommit: bool = False) -> None:
        self._connection = pymysql.connect(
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


def get_connection() -> DatabaseConnection:
    return DatabaseConnection()


def _column_exists(connection: DatabaseConnection, table: str, column: str) -> bool:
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

    with DatabaseConnection(database=None, autocommit=True) as server:
        server.execute(
            f"CREATE DATABASE IF NOT EXISTS `{config.MYSQL_DATABASE}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )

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
