import reflex as rx

from ..components.common import empty_state, order_status_badge, page_title
from ..components.layout import customer_shell
from ..components.tracking import tracking_dialog
from ..state.customer_orders import CustomerOrdersState as S


def _order_card(order) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text("Order #" + order["id"].to_string(), weight="bold", size="4"),
                    rx.text(order["tracking_no"].to(str) + "  ·  " + order["created_at"].to(str), size="2", color="gray"),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                order_status_badge(order),
                width="100%",
                align="start",
            ),
            rx.text(order["details"], size="2"),
            rx.progress(value=order["progress"], max=100, size="2", color_scheme=order["color"], width="100%"),
            rx.hstack(
                rx.heading(order["total_text"], size="5"),
                rx.spacer(),
                rx.button(rx.icon("truck", size=16), "Track order", on_click=S.track_order(order["id"])),
                width="100%",
                align="center",
            ),
            spacing="3",
            width="100%",
        ),
        width="100%",
    )


def my_orders_page() -> rx.Component:
    content = rx.vstack(
        page_title("My orders", "Track every parcel from checkout to your doorstep."),
        rx.cond(
            S.my_orders.length() > 0,
            rx.grid(
                rx.foreach(S.my_orders, _order_card),
                columns=rx.breakpoints(initial="1", md="2"),
                spacing="4",
                width="100%",
            ),
            empty_state("package", "No orders yet", "Once you check out, your orders and their tracking show up here.",
                        rx.link(rx.button("Start shopping"), href="/store")),
        ),
        tracking_dialog(S),
        spacing="5",
        width="100%",
    )
    return customer_shell(content, "orders", S.tick_orders)
