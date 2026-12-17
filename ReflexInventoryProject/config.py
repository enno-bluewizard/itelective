"""Central settings. Everything tweakable lives here."""

import os
from pathlib import Path


def _load_env_file() -> None:
    """Read settings from a `.env` file next to rxconfig.py, if there is one.

    Real environment variables (for example the ones set on Render) take priority.
    """
    path = Path(__file__).resolve().parents[1] / ".env"
    if not path.is_file():
        return
    raw = path.read_bytes()
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    for line in raw.decode(encoding).splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


_load_env_file()

# --- MySQL / MariaDB ---------------------------------------------------------
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "reflex_inventory")
# Online databases such as TiDB Cloud require an encrypted connection.
MYSQL_SSL = os.getenv(
    "MYSQL_SSL", "true" if MYSQL_HOST.endswith(".tidbcloud.com") else "false"
).lower() in ("1", "true", "yes")

# --- Storefront --------------------------------------------------------------
CURRENCY = "₱"
LOW_STOCK_LIMIT = 5        # stock <= this  -> "Low Stock"
OVERSTOCK_LIMIT = 50       # stock >= this  -> "Overstock"
REFRESH_INTERVAL_MS = 5000  # automatic refresh / notification polling

# --- Demo accounts (created once, stored hashed in the `users` table) ---------
DEFAULT_ACCOUNTS = [
    # username, display name, password, role
    ("admin", "Administrator", "admin123", "admin"),
    ("user", "Customer", "user123", "user"),
]

# --- Order tracking ----------------------------------------------------------
# (status stored in DB, title shown to the customer, description)
ORDER_FLOW = [
    ("Placed", "Order Placed", "Your order has been placed and is awaiting the seller."),
    ("Packed", "Packed", "The seller has packed your parcel."),
    ("Shipped", "Shipped", "Your parcel was handed over to the courier."),
    ("Out for Delivery", "Out for Delivery", "The courier is on the way to your address."),
    ("Delivered", "Delivered", "Parcel delivered. Enjoy your purchase!"),
]
