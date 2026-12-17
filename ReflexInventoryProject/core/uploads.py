"""Saving product photos picked in the admin forms, and turning stored paths into browser URLs.

Uploads are stored in the database (not on disk), so they survive restarts on hosts like Render.
"""

import io
import secrets

import reflex as rx
from PIL import Image, ImageOps
from starlette.applications import Starlette
from starlette.responses import Response
from starlette.routing import Route

MAX_BYTES = 5 * 1024 * 1024
UPLOAD_PREFIX = "/_upload/"
DB_PREFIX = "/product-image/"


def image_src(stored: str) -> str:
    """Uploaded photos are served by the Reflex backend; make their URL absolute for the browser."""
    stored = (stored or "").strip()
    if stored.startswith((UPLOAD_PREFIX, DB_PREFIX)):
        config = rx.config.get_config()
        return config.api_url.rstrip("/") + (getattr(config, "backend_path", "") or "") + stored
    return stored


async def save_photo(files: list) -> tuple[str, str]:
    """Store the first uploaded file. Returns (stored_path, error_message)."""
    if not files:
        return "", "No file was received."
    data = await files[0].read()
    if len(data) > MAX_BYTES:
        return "", "That image is larger than 5 MB."
    try:
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
        image.thumbnail((1000, 1000))
        image = image.convert("RGBA")
        flat = Image.new("RGB", image.size, "white")
        flat.paste(image, mask=image.getchannel("A"))
        out = io.BytesIO()
        flat.save(out, "JPEG", quality=85)
    except Exception:
        return "", "That file could not be read as an image. Try a JPG or PNG."

    from .database import get_connection

    name = f"{secrets.token_hex(12)}.jpg"
    try:
        with get_connection() as db:
            db.execute("INSERT INTO product_images (name, data) VALUES (%s, %s)", (name, out.getvalue()))
    except Exception as error:
        print(f"Photo upload failed: {error!r}")
        return "", "The photo could not be saved to the database. Please try again."
    return DB_PREFIX + name, ""


def _serve_image(request):
    from .database import get_connection

    with get_connection() as db:
        row = db.execute(
            "SELECT data FROM product_images WHERE name = %s", (request.path_params["name"],)
        ).fetchone()
    if row is None:
        return Response(status_code=404)
    return Response(row["data"], media_type="image/jpeg",
                    headers={"Cache-Control": "public, max-age=31536000, immutable"})


image_api = Starlette(routes=[Route(DB_PREFIX + "{name}", _serve_image)])
