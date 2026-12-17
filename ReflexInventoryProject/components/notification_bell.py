import reflex as rx

from ..state.notifications import NotificationState

_KIND_ICON = {"order": "shopping-bag", "stock": "triangle-alert", "tracking": "truck"}


def _item(note) -> rx.Component:
    icon = rx.match(
        note["kind"],
        ("order", rx.icon("shopping-bag", size=16)),
        ("stock", rx.icon("triangle-alert", size=16)),
        ("tracking", rx.icon("truck", size=16)),
        rx.icon("bell", size=16),
    )
    return rx.hstack(
        rx.center(icon, width="32px", height="32px", border_radius="50%", flex_shrink="0",
                  background=rx.cond(note["is_read"], "var(--gray-3)", "var(--indigo-4)")),
        rx.vstack(
            rx.text(note["title"], weight=rx.cond(note["is_read"], "regular", "bold"), size="2"),
            rx.text(note["message"], size="1", color="gray"),
            rx.text(note["time"], size="1", color="gray"),
            spacing="0",
            align="start",
        ),
        spacing="3",
        align="start",
        padding="10px 12px",
        width="100%",
        background=rx.cond(note["is_read"], "transparent", "var(--indigo-2)"),
        border_radius="8px",
    )


def notification_bell() -> rx.Component:
    return rx.popover.root(
        rx.popover.trigger(
            rx.box(
                rx.icon_button(
                    rx.icon("bell", size=18),
                    variant="soft",
                    radius="full",
                    on_click=NotificationState.mark_notifications_read,
                    aria_label="Notifications",
                ),
                rx.cond(
                    NotificationState.unread_count > 0,
                    rx.badge(
                        NotificationState.unread_count,
                        color_scheme="red",
                        variant="solid",
                        radius="full",
                        position="absolute",
                        top="-6px",
                        right="-6px",
                    ),
                ),
                position="relative",
            )
        ),
        rx.popover.content(
            rx.vstack(
                rx.heading("Notifications", size="3"),
                rx.cond(
                    NotificationState.notifications.length() > 0,
                    rx.scroll_area(
                        rx.vstack(rx.foreach(NotificationState.notifications, _item), spacing="1", width="100%"),
                        max_height="360px",
                        type="auto",
                    ),
                    rx.text("You're all caught up.", color="gray", size="2"),
                ),
                spacing="3",
                width="100%",
            ),
            width="min(360px, 90vw)",
        ),
    )
