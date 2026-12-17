"""Small display helpers shared by repositories and UI."""

import zlib
from datetime import datetime

from ..config import CURRENCY, LOW_STOCK_LIMIT, OVERSTOCK_LIMIT


def money(value: float) -> str:
    return f"{CURRENCY}{float(value):,.2f}"


def stock_status(stock: int) -> str:
    if stock <= 0:
        return "Out of Stock"
    if stock <= LOW_STOCK_LIMIT:
        return "Low Stock"
    if stock >= OVERSTOCK_LIMIT:
        return "Overstock"
    return "In Stock"


def nice_datetime(value: datetime) -> str:
    return value.strftime("%b %d, %Y %I:%M %p")


_EMOJI = {
    "keyboard": "⌨️", "mice": "🖱️", "mouse": "🖱️", "monitor": "🖥️", "display": "🖥️",
    "game": "🎮", "controller": "🕹️", "storage": "💾", "stream": "🎙️", "audio": "🎧",
    "speaker": "🔊", "collectible": "🧸", "simulation": "🏎️", "adapter": "🔌",
    "accessor": "🎒", "workspace": "💼", "gaming": "👾",
}


def category_emoji(category: str) -> str:
    key = category.lower()
    for fragment, emoji in _EMOJI.items():
        if fragment in key:
            return emoji
    return "📦"


def category_tile(category: str) -> str:
    """Deterministic pastel gradient per category (used when a product has no photo)."""
    hue = zlib.crc32(category.lower().encode("utf-8")) % 360
    return (
        f"linear-gradient(135deg, hsl({hue} 80% 90%) 0%, hsl({(hue + 40) % 360} 75% 80%) 100%)"
    )
