"""Shopee-style vertical tracking timeline + the dialog that shows it."""

import reflex as rx

DONE = "var(--green-9)"
CURRENT = "var(--indigo-9)"
TODO = "var(--gray-5)"


def _step(step, index, total) -> rx.Component:
    circle = rx.center(
        rx.cond(step["done"], rx.icon("check", size=14, color="white")),
        width="26px",
        height="26px",
        border_radius="50%",
        flex_shrink="0",
        background=rx.cond(step["current"], CURRENT, rx.cond(step["done"], DONE, TODO)),
        box_shadow=rx.cond(step["current"], "0 0 0 5px var(--indigo-4)", "none"),
    )
    connector = rx.cond(
        index < total - 1,
        rx.box(
            width="2px",
            flex="1",
            min_height="34px",
            background=rx.cond(step["done"].to(bool) & ~step["current"].to(bool), DONE, TODO),
        ),
    )
    return rx.hstack(
        rx.vstack(circle, connector, align="center", spacing="0"),
        rx.vstack(
            rx.text(step["title"], weight="bold", size="3",
                    color=rx.cond(step["done"], "var(--gray-12)", "var(--gray-9)")),
            rx.text(step["description"], size="2", color="gray"),
            rx.cond(step["time"] != "", rx.text(step["time"], size="1", color="var(--indigo-10)")),
            spacing="0",
            align="start",
            padding_bottom="18px",
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def timeline(steps) -> rx.Component:
    return rx.vstack(
        rx.foreach(steps, lambda step, index: _step(step, index, steps.length())),
        spacing="0",
        width="100%",
    )


def tracking_dialog(state) -> rx.Component:
    """`state` must expose tracking_open / set_tracking_open / tracking_order / tracking_steps."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Track order"),
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.text("Tracking number", size="1", color="gray"),
                        rx.text(state.tracking_order["tracking_no"], weight="bold", size="3"),
                        spacing="0",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.badge(state.tracking_order["status"], color_scheme=state.tracking_order["color"],
                             size="2", variant="soft"),
                    width="100%",
                    align="center",
                ),
                rx.text(state.tracking_order["details"], size="2", color="gray"),
                rx.divider(),
                timeline(state.tracking_steps),
                spacing="4",
                width="100%",
            ),
            rx.flex(
                rx.dialog.close(rx.button("Close", variant="soft", color_scheme="gray")),
                justify="end",
                margin_top="12px",
            ),
            max_width="460px",
        ),
        open=state.tracking_open,
        on_open_change=state.set_tracking_open,
    )
