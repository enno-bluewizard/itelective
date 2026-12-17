import reflex as rx

from ..components.common import order_status_badge, page_title
from ..components.layout import admin_shell
from ..components.tracking import tracking_dialog
from ..state.admin_orders import AdminOrdersState as S


def _row(order) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.vstack(
                rx.text("#" + order["id"].to_string(), weight="bold"),
                rx.text(order["tracking_no"], size="1", color="gray"),
                spacing="0",
            )
        ),
        rx.table.cell(order["customer"]),
        rx.table.cell(order["details"], style={"max_width": "320px", "white_space": "normal"}),
        rx.table.cell(order["total_text"], style={"white_space": "nowrap"}),
        rx.table.cell(order["created_at"], style={"white_space": "nowrap"}),
        rx.table.cell(
            rx.vstack(
                order_status_badge(order),
                rx.progress(value=order["progress"], max=100, size="1", color_scheme=order["color"], width="110px"),
                spacing="1",
                align="start",
            )
        ),
        rx.table.cell(
            rx.hstack(
                rx.button("Track", size="1", variant="soft", on_click=S.track(order["id"])),
                rx.cond(
                    order["next_status"] != "",
                    rx.button(
                        rx.icon("arrow-right", size=14),
                        "Mark " + order["next_status"].to(str),
                        size="1",
                        on_click=S.advance(order["id"]),
                    ),
                    rx.badge("Complete", color_scheme="green", variant="soft"),
                ),
                spacing="2",
            )
        ),
        align="center",
    )


def admin_orders_page() -> rx.Component:
    content = rx.vstack(
        page_title("Orders", "Update each parcel's tracking stage — the customer is notified instantly."),
        rx.card(
            rx.scroll_area(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Order"),
                            rx.table.column_header_cell("Customer"),
                            rx.table.column_header_cell("Items"),
                            rx.table.column_header_cell("Total"),
                            rx.table.column_header_cell("Placed"),
                            rx.table.column_header_cell("Status"),
                            rx.table.column_header_cell("Actions"),
                        )
                    ),
                    rx.table.body(rx.foreach(S.orders, _row)),
                    width="100%",
                ),
                max_height="72vh",
                type="auto",
            ),
            width="100%",
        ),
        tracking_dialog(S),
        spacing="5",
        width="100%",
    )
    return admin_shell(content, "orders", S.tick)
