import reflex as rx

from ..components.common import page_title, product_image, stock_badge
from ..components.layout import admin_shell
from ..components.photo_upload import photo_upload
from ..state.admin_products import AdminProductsState as S


def _row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.hstack(
                rx.box(product_image(item, "48px", "8px"), width="48px", flex_shrink="0"),
                rx.vstack(
                    rx.text(item["name"], weight="bold", size="2"),
                    rx.cond(item["archived"], rx.badge("Archived", color_scheme="gray", size="1")),
                    spacing="1",
                    align="start",
                ),
                align="center",
                spacing="3",
            ),
            style={"min_width": "260px"},
        ),
        rx.table.cell(item["category"], align="center"),
        rx.table.cell(item["price_text"], align="center"),
        rx.table.cell(item["stock"], align="center"),
        rx.table.cell(stock_badge(item["status"])),
        rx.table.cell(
            rx.hstack(
                rx.button(rx.icon("pencil", size=14), "Edit", size="1", variant="soft",
                          on_click=S.start_edit(item["id"])),
                rx.button(
                    rx.cond(item["archived"], rx.icon("archive-restore", size=14), rx.icon("archive", size=14)),
                    rx.cond(item["archived"], "Restore", "Archive"),
                    size="1",
                    variant="soft",
                    color_scheme=rx.cond(item["archived"], "green", "orange"),
                    on_click=S.toggle_archive(item["id"]),
                ),
                spacing="2",
            )
        ),
        align="center",
        opacity=rx.cond(item["archived"], "0.55", "1"),
    )


def _edit_field(label: str, value, on_change, **props) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        rx.input(value=value, on_change=on_change, width="100%", **props),
        spacing="1",
        width="100%",
        align="start",
    )


def _edit_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Edit product"),
            rx.vstack(
                _edit_field("Name", S.edit_name, S.set_edit_name),
                _edit_field("Category", S.edit_category, S.set_edit_category),
                rx.hstack(
                    _edit_field("Price", S.edit_price, S.set_edit_price, type="number", step="0.01"),
                    _edit_field("Stock", S.edit_stock, S.set_edit_stock, type="number"),
                    width="100%",
                    spacing="3",
                ),
                rx.text("Product picture", size="2", weight="medium"),
                photo_upload("edit_photo", S.handle_upload, S.edit_image_preview, S.clear_edit_image,
                             S.edit_image_url, S.set_edit_image_url),
                spacing="3",
                width="100%",
            ),
            rx.flex(
                rx.dialog.close(rx.button("Cancel", variant="soft", color_scheme="gray")),
                rx.button("Save changes", on_click=S.save_edit),
                spacing="3",
                justify="end",
                margin_top="16px",
            ),
            max_width="460px",
        ),
        open=S.edit_open,
        on_open_change=S.set_edit_open,
    )


def admin_products_page() -> rx.Component:
    content = rx.vstack(
        rx.hstack(
            page_title("Products", "Newest products appear first."),
            rx.spacer(),
            rx.link(rx.button(rx.icon("plus", size=16), "Add new product", size="3"), href="/admin/products/new"),
            width="100%",
            align="end",
            wrap="wrap",
        ),
        rx.card(
            rx.vstack(
                rx.hstack(
                    rx.input(
                        rx.input.slot(rx.icon("search", size=16)),
                        placeholder="Search by name or category…",
                        value=S.search,
                        on_change=S.set_search,
                        max_width="360px",
                        width="100%",
                    ),
                    rx.badge(S.visible_items.length().to_string() + " items", variant="soft"),
                    width="100%",
                    align="center",
                    justify="between",
                ),
                rx.scroll_area(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("Product"),
                                rx.table.column_header_cell("Category", align="center"),
                                rx.table.column_header_cell("Price", align="center"),
                                rx.table.column_header_cell("Stock", align="center"),
                                rx.table.column_header_cell("Status"),
                                rx.table.column_header_cell("Actions"),
                            )
                        ),
                        rx.table.body(rx.foreach(S.visible_items, _row)),
                        width="100%",
                    ),
                    max_height="70vh",
                    type="auto",
                ),
                spacing="4",
                width="100%",
            ),
            width="100%",
        ),
        _edit_dialog(),
        spacing="5",
        width="100%",
    )
    return admin_shell(content, "products", S.tick)
