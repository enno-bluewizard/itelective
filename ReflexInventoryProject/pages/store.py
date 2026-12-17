import reflex as rx

from ..components.common import product_image, stock_badge
from ..components.layout import customer_shell
from ..state.cart import CartState


def _product_card(item) -> rx.Component:
    stock = item["stock"].to(int)
    return rx.card(
        rx.vstack(
            rx.box(product_image(item, "190px"), width="100%"),
            rx.hstack(rx.badge(item["category"], variant="soft"), rx.spacer(), stock_badge(item["status"]), width="100%"),
            rx.text(item["name"], weight="bold", size="3", style={"min_height": "2.9em", "line_height": "1.45"}),
            rx.text(rx.cond(stock > 0, stock.to_string() + " in stock", "Sold out"), size="2", color="gray"),
            rx.hstack(
                rx.heading(item["price_text"], size="5", color="var(--indigo-11)"),
                rx.button(
                    rx.icon("shopping-cart", size=16),
                    "Add",
                    on_click=CartState.add_to_cart(item["id"]),
                    disabled=stock <= 0,
                ),
                width="100%",
                justify="between",
                align="center",
            ),
            spacing="3",
            align="start",
        ),
        width="100%",
        _hover={"box_shadow": "0 10px 30px rgba(79,70,229,0.15)", "transform": "translateY(-2px)"},
        transition="all .18s ease",
    )


def _category_pill(name) -> rx.Component:
    return rx.button(
        name,
        on_click=CartState.set_category(name),
        variant=rx.cond(CartState.category == name, "solid", "soft"),
        radius="full",
        size="2",
    )


def store_page() -> rx.Component:
    content = rx.vstack(
        rx.box(
            rx.vstack(
                rx.heading("Level up your setup", size="8", color="white"),
                rx.text("New arrivals appear first. Stock and prices update automatically.",
                        color="rgba(255,255,255,0.85)"),
                rx.input(
                    rx.input.slot(rx.icon("search", size=16)),
                    placeholder="Search products…",
                    value=CartState.search,
                    on_change=CartState.set_search,
                    size="3",
                    radius="full",
                    max_width="460px",
                    width="100%",
                ),
                spacing="3",
                align="start",
            ),
            width="100%",
            padding=rx.breakpoints(initial="24px", sm="36px"),
            border_radius="20px",
            background="linear-gradient(120deg,#4f46e5 0%,#7c3aed 60%,#db2777 100%)",
        ),
        rx.flex(rx.foreach(CartState.categories, _category_pill), wrap="wrap", spacing="2", width="100%"),
        rx.hstack(
            rx.heading("Products", size="5"),
            rx.badge(CartState.filtered_products.length(), variant="soft"),
            align="center",
        ),
        rx.cond(
            CartState.filtered_products.length() > 0,
            rx.grid(
                rx.foreach(CartState.filtered_products, _product_card),
                columns=rx.breakpoints(initial="1", xs="2", md="3", lg="4"),
                spacing="4",
                width="100%",
            ),
            rx.center(rx.text("No products match your search.", color="gray"), padding="48px", width="100%"),
        ),
        spacing="5",
        width="100%",
    )
    return customer_shell(content, "store", CartState.tick)
