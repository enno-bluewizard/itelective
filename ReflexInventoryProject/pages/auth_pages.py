import reflex as rx

from ..state.auth import AuthState


def _error() -> rx.Component:
    return rx.cond(
        AuthState.auth_error != "",
        rx.callout(AuthState.auth_error, icon="triangle_alert", color_scheme="red", width="100%"),
    )


def _hero() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.center(rx.icon("zap", size=26, color="white"), width="52px", height="52px", border_radius="14px",
                      background="rgba(255,255,255,0.2)"),
            rx.heading("Reflex Store", size="8", color="white"),
            rx.text("Gaming gear, games & collectibles — live stock, live order tracking.",
                    color="rgba(255,255,255,0.85)", size="4", max_width="420px"),
            spacing="4",
            align="start",
        ),
        display=rx.breakpoints(initial="none", md="flex"),
        align_items="center",
        padding="56px",
        flex="1",
        background="linear-gradient(135deg,#4f46e5 0%,#7c3aed 55%,#c026d3 100%)",
    )


def _shell(card: rx.Component) -> rx.Component:
    return rx.flex(
        _hero(),
        rx.center(card, flex="1", padding="24px", background="#f8fafc"),
        min_height="100vh",
        width="100%",
    )


def login_page() -> rx.Component:
    card = rx.card(
        rx.form(
            rx.vstack(
                rx.heading("Welcome back", size="7"),
                rx.text("Sign in to continue", color="gray"),
                rx.vstack(
                    rx.text("Username", size="2", weight="medium"),
                    rx.input(name="username", placeholder="admin or user", size="3", width="100%", required=True),
                    spacing="1", width="100%", align="start",
                ),
                rx.vstack(
                    rx.text("Password", size="2", weight="medium"),
                    rx.input(name="password", type="password", placeholder="••••••••", size="3", width="100%", required=True),
                    spacing="1", width="100%", align="start",
                ),
                _error(),
                rx.button("Sign in", type="submit", size="3", width="100%"),
                rx.hstack(
                    rx.text("New here?", size="2", color="gray"),
                    rx.link("Create an account", href="/register", size="2"),
                    justify="center", width="100%",
                ),
                rx.divider(),
                rx.text("Demo accounts", size="2", weight="bold"),
                rx.text("Admin: admin / admin123", size="2", color="gray"),
                rx.text("Customer: user / user123", size="2", color="gray"),
                spacing="4",
                width="100%",
            ),
            on_submit=AuthState.login,
            reset_on_submit=False,
        ),
        width="min(420px, 100%)",
        size="4",
    )
    return _shell(card)


def register_page() -> rx.Component:
    def field(label: str, name: str, placeholder: str, type: str = "text") -> rx.Component:
        return rx.vstack(
            rx.text(label, size="2", weight="medium"),
            rx.input(name=name, type=type, placeholder=placeholder, size="3", width="100%", required=True),
            spacing="1", width="100%", align="start",
        )

    card = rx.card(
        rx.form(
            rx.vstack(
                rx.heading("Create account", size="7"),
                rx.text("Join to start shopping", color="gray"),
                field("Full name", "full_name", "Juan Dela Cruz"),
                field("Username", "username", "juan_dc"),
                field("Password", "password", "At least 6 characters", "password"),
                field("Confirm password", "confirm", "Repeat password", "password"),
                _error(),
                rx.button("Sign up", type="submit", size="3", width="100%"),
                rx.hstack(
                    rx.text("Already registered?", size="2", color="gray"),
                    rx.link("Sign in", href="/", size="2"),
                    justify="center", width="100%",
                ),
                spacing="4",
                width="100%",
            ),
            on_submit=AuthState.register,
        ),
        width="min(420px, 100%)",
        size="4",
    )
    return _shell(card)
