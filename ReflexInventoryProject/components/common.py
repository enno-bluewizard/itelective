"""Small reusable UI pieces: product picture, stock badge, auto-refresh timer, empty states."""

import reflex as rx

from .. import config


def auto_refresh(handler) -> rx.Component:
    """Invisible timer that calls `handler` every REFRESH_INTERVAL_MS (the 'automatic refresh')."""
    return rx.moment(interval=config.REFRESH_INTERVAL_MS, on_change=handler, display="none")


def product_image(item, height: str = "180px", radius: str = "12px") -> rx.Component:
    """Real photo when the product has an image URL, otherwise a colourful category tile."""
    return rx.cond(
        item["has_image"],
        rx.image(
            src=item["image_url"],
            alt=item["name"],
            width="100%",
            height=height,
            object_fit="cover",
            border_radius=radius,
            loading="lazy",
        ),
        rx.center(
            rx.text(item["emoji"], font_size="3rem", line_height="1"),
            width="100%",
            height=height,
            background=item["tile"],
            border_radius=radius,
        ),
    )


def stock_badge(status) -> rx.Component:
    color = rx.match(
        status,
        ("Low Stock", "red"),
        ("Out of Stock", "gray"),
        ("Overstock", "orange"),
        "green",
    )
    return rx.badge(status, color_scheme=color, variant="soft")


def order_status_badge(order) -> rx.Component:
    return rx.badge(order["status"], color_scheme=order["color"], variant="soft", size="2")


def empty_state(icon: str, title: str, text: str, *actions: rx.Component) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.center(rx.icon(icon, size=30, color="var(--indigo-9)"), width="68px", height="68px",
                      border_radius="50%", background="var(--indigo-3)"),
            rx.heading(title, size="5"),
            rx.text(text, color="gray", text_align="center"),
            *actions,
            align="center",
            spacing="3",
        ),
        padding="56px 16px",
        width="100%",
    )


def page_title(title: str, subtitle: str = "") -> rx.Component:
    return rx.vstack(
        rx.heading(title, size="7"),
        rx.cond(subtitle != "", rx.text(subtitle, color="gray", size="3")),
        spacing="1",
        align="start",
    )
