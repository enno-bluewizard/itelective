import reflex as rx

from ..core.formatting import money
from ..core.uploads import image_src, save_photo
from ..repositories import products
from .admin_products import parse_product_form
from .helpers import popup
from .notifications import NotificationState


class AddProductState(NotificationState):
    """The dedicated 'Add new product' page."""

    name: str = ""
    category: str = ""
    price: str = ""
    stock: str = ""
    image_url: str = ""
    known_categories: list[str] = []

    def set_name(self, value: str):
        self.name = value

    def set_category(self, value: str):
        self.category = value

    def set_price(self, value: str):
        self.price = value

    def set_stock(self, value: str):
        self.stock = value

    def set_image_url(self, value: str):
        self.image_url = value

    async def handle_upload(self, files: list[rx.UploadFile]):
        path, error = await save_photo(files)
        if error:
            return popup("error", "Upload failed", error, "chime")
        self.image_url = path

    def clear_image(self):
        self.image_url = ""

    @rx.var
    def image_preview(self) -> str:
        return image_src(self.image_url)

    def open_form(self):
        redirect = self._guard("admin")
        if redirect:
            return redirect
        self.known_categories = products.category_names()
        return self._poll_notifications()

    def tick(self, _date: str = ""):
        if self.is_logged_in and self.role == "admin":
            return self._poll_notifications()

    @rx.var
    def preview_price(self) -> str:
        try:
            return money(float(self.price))
        except ValueError:
            return money(0)

    def submit(self):
        parsed = parse_product_form(self.name, self.category, self.price, self.stock)
        if isinstance(parsed, str):
            return popup("error", "Can't add product", parsed, "chime")
        name, category, price, stock = parsed
        products.create_product(name, category, price, stock, self.image_url.strip())
        self.name = self.category = self.price = self.stock = self.image_url = ""
        return [
            rx.redirect("/admin/products"),
            *popup("success", "Product added", f"{name} is now live in the store.", "pop"),
        ]
