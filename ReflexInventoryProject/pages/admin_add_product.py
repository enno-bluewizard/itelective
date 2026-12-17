import reflex as rx

from ..components.common import product_image
from ..components.layout import admin_shell
from ..components.photo_upload import photo_upload
from ..state.admin_add_product import AddProductState as S


def _field(label: str, hint: str, control: rx.Component) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        control,
        rx.cond(hint != "", rx.text(hint, size="1", color="gray")),
        spacing="1",
        width="100%",
        align="start",
    )


def _preview() -> rx.Component:
    # Same card the customer will see, so the admin sees the picture before publishing.
    preview_item = {
        "has_image": S.image_url != "",
        "image_url": S.image_preview,
        "name": S.name,
        "emoji": "📦",
        "tile": "linear-gradient(135deg, hsl(230 80% 92%) 0%, hsl(270 75% 84%) 100%)",
    }
    return rx.card(
        rx.vstack(
            rx.text("Live preview", size="2", color="gray"),
            product_image(preview_item, "200px"),
            rx.text(rx.cond(S.name != "", S.name, "Product name"), weight="bold"),
            rx.badge(rx.cond(S.category != "", S.category, "Category"), variant="soft"),
            rx.heading(S.preview_price, size="5", color="var(--indigo-11)"),
            spacing="3",
            align="start",
            width="100%",
        ),
        width="100%",
    )


def admin_add_product_page() -> rx.Component:
    form = rx.card(
        rx.vstack(
            rx.heading("Product details", size="5"),
            _field("Name", "", rx.input(placeholder="e.g. Logitech G502 X Plus", value=S.name,
                                        on_change=S.set_name, size="3", width="100%")),
            _field(
                "Category",
                "Pick an existing category or type a new one.",
                rx.fragment(
                    rx.input(placeholder="e.g. Mice", value=S.category, on_change=S.set_category,
                             size="3", width="100%", list="category-options"),
                    rx.el.datalist(rx.foreach(S.known_categories, lambda c: rx.el.option(value=c)),
                                   id="category-options"),
                ),
            ),
            rx.grid(
                _field("Price", "", rx.input(type="number", step="0.01", min="0", placeholder="0.00",
                                             value=S.price, on_change=S.set_price, size="3", width="100%")),
                _field("Stock", "", rx.input(type="number", min="0", placeholder="0",
                                             value=S.stock, on_change=S.set_stock, size="3", width="100%")),
                columns="2",
                spacing="3",
                width="100%",
            ),
            _field(
                "Product picture (optional)",
                "Without one, a coloured category tile is shown.",
                photo_upload("add_photo", S.handle_upload, S.image_preview, S.clear_image, S.image_url, S.set_image_url),
            ),
            rx.hstack(
                rx.link(rx.button("Cancel", variant="soft", color_scheme="gray", size="3"), href="/admin/products"),
                rx.button(rx.icon("plus", size=16), "Add product", on_click=S.submit, size="3"),
                spacing="3",
                justify="end",
                width="100%",
            ),
            spacing="4",
            width="100%",
        ),
        width="100%",
    )
    content = rx.vstack(
        rx.hstack(
            rx.link(rx.icon_button(rx.icon("arrow-left", size=18), variant="soft", aria_label="Back"),
                    href="/admin/products"),
            rx.vstack(
                rx.heading("Add new product", size="7"),
                rx.text("It will appear first in the store and inventory.", color="gray"),
                spacing="1",
                align="start",
            ),
            spacing="4",
            align="center",
        ),
        rx.grid(
            form,
            _preview(),
            columns=rx.breakpoints(initial="1", md="2fr 1fr"),
            spacing="5",
            width="100%",
            align="start",
        ),
        spacing="5",
        width="100%",
    )
    return admin_shell(content, "products", S.tick)
