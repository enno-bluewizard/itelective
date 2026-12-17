"""Page shells: top navigation for customers and for admins."""

import reflex as rx

from ..state.auth import AuthState
from ..state.cart import CartState
from .common import auto_refresh
from .notification_bell import notification_bell

PAGE_BG = "#f6f7fd"


def _nav_link(label: str, icon: str, href: str, active: bool) -> rx.Component:
    return rx.link(
        rx.button(
            rx.icon(icon, size=16),
            rx.text(label, display=rx.breakpoints(initial="none", sm="inline")),
            variant="solid" if active else "ghost",
            margin="0",
            color_scheme="indigo" if active else "gray",
            size="2",
        ),
        href=href,
        underline="none",
    )


def _topbar(brand: str, links: list[rx.Component], extra: list[rx.Component]) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.hstack(
                rx.center(rx.icon("zap", size=18, color="white"), width="32px", height="32px",
                          border_radius="9px", background="linear-gradient(135deg,#6366f1,#8b5cf6)"),
                rx.text(brand, weight="bold", size="4", display=rx.breakpoints(initial="none", sm="block")),
                spacing="2",
                align="center",
            ),
            rx.hstack(*links, spacing="1"),
            rx.spacer(),
            rx.hstack(
                *extra,
                notification_bell(),
                rx.text(AuthState.display_name, size="2", color="gray",
                        display=rx.breakpoints(initial="none", md="block")),
                rx.icon_button(rx.icon("log-out", size=16), variant="soft", color_scheme="red",
                               on_click=AuthState.logout, aria_label="Log out"),
                spacing="3",
                align="center",
            ),
            width="100%",
            max_width="1280px",
            margin="0 auto",
            padding="10px 20px",
            align="center",
            spacing="4",
        ),
        position="sticky",
        top="0",
        z_index="20",
        background="rgba(255,255,255,0.85)",
        backdrop_filter="blur(10px)",
        border_bottom="1px solid var(--gray-4)",
        width="100%",
    )


def _body(content: rx.Component) -> rx.Component:
    return rx.box(
        content,
        width="100%",
        max_width="1280px",
        margin="0 auto",
        padding=rx.breakpoints(initial="16px", sm="24px"),
    )


def customer_shell(content: rx.Component, active: str, tick) -> rx.Component:
    cart_button = rx.link(
        rx.box(
            rx.icon_button(rx.icon("shopping-cart", size=18),
                           variant="solid" if active == "cart" else "soft", radius="full",
                           aria_label="Cart"),
            rx.cond(
                CartState.cart_count > 0,
                rx.badge(CartState.cart_count, color_scheme="red", variant="solid", radius="full",
                         position="absolute", top="-6px", right="-6px"),
            ),
            position="relative",
        ),
        href="/cart",
    )
    return rx.box(
        auto_refresh(tick),
        _topbar(
            "Reflex Store",
            [
                _nav_link("Shop", "store", "/store", active == "store"),
                _nav_link("My Orders", "package", "/orders", active == "orders"),
            ],
            [cart_button],
        ),
        _body(content),
        min_height="100vh",
        background=PAGE_BG,
    )


def admin_shell(content: rx.Component, active: str, tick) -> rx.Component:
    return rx.box(
        auto_refresh(tick),
        _topbar(
            "Reflex Admin",
            [
                _nav_link("Dashboard", "layout-dashboard", "/admin", active == "dashboard"),
                _nav_link("Products", "boxes", "/admin/products", active == "products"),
                _nav_link("Orders", "truck", "/admin/orders", active == "orders"),
            ],
            [],
        ),
        _body(content),
        min_height="100vh",
        background=PAGE_BG,
    )
