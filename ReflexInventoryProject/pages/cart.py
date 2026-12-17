import reflex as rx

from ..components.common import empty_state, page_title, product_image
from ..components.layout import customer_shell
from ..state.cart import CartState


def _line(line) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.box(product_image(line, "84px", "10px"), width="84px", flex_shrink="0"),
            rx.vstack(
                rx.text(line["name"], weight="bold"),
                rx.text(line["price_text"].to(str) + " each", size="2", color="gray"),
                rx.hstack(
                    rx.icon_button(rx.icon("minus", size=14), size="1", variant="soft",
                                   on_click=CartState.change_quantity(line["id"], -1)),
                    rx.text(line["quantity"], weight="bold", min_width="28px", text_align="center"),
                    rx.icon_button(rx.icon("plus", size=14), size="1", variant="soft",
                                   on_click=CartState.change_quantity(line["id"], 1)),
                    align="center",
                ),
                spacing="2",
                align="start",
                flex="1",
            ),
            rx.vstack(
                rx.text(line["subtotal_text"], weight="bold", size="4"),
                rx.icon_button(rx.icon("trash-2", size=16), variant="ghost", color_scheme="red",
                               on_click=CartState.remove_from_cart(line["id"]), aria_label="Remove"),
                align="end",
                justify="between",
                height="84px",
            ),
            spacing="4",
            align="center",
            width="100%",
        ),
        width="100%",
    )


def _summary() -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.heading("Order summary", size="5"),
            rx.hstack(rx.text("Items", color="gray"), rx.spacer(), rx.text(CartState.cart_count), width="100%"),
            rx.hstack(rx.text("Shipping", color="gray"), rx.spacer(), rx.text("Free"), width="100%"),
            rx.divider(),
            rx.hstack(rx.text("Total", weight="bold"), rx.spacer(),
                      rx.heading(CartState.cart_total_text, size="6", color="var(--indigo-11)"), width="100%"),
            rx.button("Place order", on_click=CartState.checkout, size="3", width="100%"),
            rx.link(rx.button("Continue shopping", variant="soft", width="100%"), href="/store", width="100%"),
            spacing="4",
            width="100%",
        ),
        width="100%",
        position=rx.breakpoints(initial="static", md="sticky"),
        top="84px",
    )


def cart_page() -> rx.Component:
    content = rx.vstack(
        page_title("Your cart"),
        rx.cond(
            CartState.cart.length() > 0,
            rx.grid(
                rx.vstack(rx.foreach(CartState.cart, _line), spacing="3", width="100%"),
                _summary(),
                columns=rx.breakpoints(initial="1", md="2fr 1fr"),
                spacing="5",
                width="100%",
                align="start",
            ),
            empty_state(
                "shopping-cart",
                "Your cart is empty",
                "Add something from the store and it will show up here.",
                rx.link(rx.button("Browse products"), href="/store"),
            ),
        ),
        spacing="5",
        width="100%",
    )
    return customer_shell(content, "cart", CartState.tick)
