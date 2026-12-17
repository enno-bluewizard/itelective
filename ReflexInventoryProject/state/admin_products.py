from typing import Any

import reflex as rx

from ..core.uploads import image_src, save_photo
from ..repositories import products
from .helpers import popup
from .notifications import NotificationState


def parse_product_form(name: str, category: str, price: str, stock: str) -> tuple[str, str, float, int] | str:
    """Validate a product form. Returns the cleaned values, or an error message string."""
    try:
        price_value = float(price)
        stock_value = int(stock)
    except (TypeError, ValueError):
        return "Enter a valid price and stock quantity."
    name, category = name.strip(), category.strip()
    if not name or not category:
        return "Name and category are required."
    if price_value < 0 or stock_value < 0:
        return "Price and stock cannot be negative."
    return name, category, price_value, stock_value


class AdminProductsState(NotificationState):
    """Inventory list + edit dialog. (Adding a product lives on its own page.)"""

    items: list[dict[str, Any]] = []
    search: str = ""

    edit_open: bool = False
    edit_id: int = 0
    edit_name: str = ""
    edit_category: str = ""
    edit_price: str = ""
    edit_stock: str = ""
    edit_image_url: str = ""

    def set_search(self, value: str):
        self.search = value

    def set_edit_open(self, value: bool):
        self.edit_open = value

    def set_edit_name(self, value: str):
        self.edit_name = value

    def set_edit_category(self, value: str):
        self.edit_category = value

    def set_edit_price(self, value: str):
        self.edit_price = value

    def set_edit_stock(self, value: str):
        self.edit_stock = value

    def set_edit_image_url(self, value: str):
        self.edit_image_url = value

    async def handle_upload(self, files: list[rx.UploadFile]):
        path, error = await save_photo(files)
        if error:
            return popup("error", "Upload failed", error, "chime")
        self.edit_image_url = path

    def clear_edit_image(self):
        self.edit_image_url = ""

    @rx.var
    def edit_image_preview(self) -> str:
        return image_src(self.edit_image_url)

    def _load(self) -> None:
        self.items = products.list_products(include_archived=True)

    def open_products(self):
        redirect = self._guard("admin")
        if redirect:
            return redirect
        self._load()
        return self._poll_notifications()

    def tick(self, _date: str = ""):
        if not (self.is_logged_in and self.role == "admin"):
            return
        self._load()  # the edit dialog has its own copy of the fields, so typing is never overwritten
        return self._poll_notifications()

    @rx.var
    def visible_items(self) -> list[dict[str, Any]]:
        term = self.search.strip().lower()
        if not term:
            return self.items
        return [i for i in self.items if term in i["name"].lower() or term in i["category"].lower()]

    def start_edit(self, product_id: int):
        item = next((i for i in self.items if i["id"] == product_id), None)
        if item is None:
            return
        self.edit_id = product_id
        self.edit_name = item["name"]
        self.edit_category = item["category"]
        self.edit_price = str(item["price"])
        self.edit_stock = str(item["stock"])
        self.edit_image_url = item["image_raw"]
        self.edit_open = True

    def save_edit(self):
        parsed = parse_product_form(self.edit_name, self.edit_category, self.edit_price, self.edit_stock)
        if isinstance(parsed, str):
            return popup("error", "Can't save", parsed, "chime")
        name, category, price, stock = parsed
        products.update_product(self.edit_id, name, category, price, stock, self.edit_image_url.strip())
        self.edit_open = False
        self._load()
        return popup("success", "Product updated", name, "pop")

    def toggle_archive(self, product_id: int):
        result = products.toggle_archived(product_id)
        self._load()
        if result is None:
            return
        name, archived = result
        return popup("info", "Product archived" if archived else "Product restored", name, "pop")
