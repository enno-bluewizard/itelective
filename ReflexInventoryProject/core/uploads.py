"""Saving product photos picked in the admin forms, and turning stored paths into browser URLs."""

import secrets
from pathlib import Path

import reflex as rx

ALLOWED = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_BYTES = 5 * 1024 * 1024
UPLOAD_PREFIX = "/_upload/"


def image_src(stored: str) -> str:
    """Uploaded photos live on the Reflex backend; make their URL absolute for the browser."""
    stored = (stored or "").strip()
    if stored.startswith(UPLOAD_PREFIX):
        config = rx.config.get_config()
        return config.api_url.rstrip("/") + (getattr(config, "backend_path", "") or "") + stored
    return stored


async def save_photo(files: list) -> tuple[str, str]:
    """Store the first uploaded file. Returns (stored_path, error_message)."""
    if not files:
        return "", "No file was received."
    file = files[0]
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        return "", "Please choose a JPG, PNG, WEBP or GIF image."
    data = await file.read()
    if len(data) > MAX_BYTES:
        return "", "That image is larger than 5 MB."
    name = f"product-{secrets.token_hex(6)}{suffix}"
    (rx.get_upload_dir() / name).write_bytes(data)
    return UPLOAD_PREFIX + name, ""
