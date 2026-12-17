"""Central settings. Everything tweakable lives here."""

import os

# --- MySQL / MariaDB ---------------------------------------------------------
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "reflex_inventory")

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
