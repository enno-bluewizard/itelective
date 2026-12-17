from typing import Any

import reflex as rx

from ..repositories import notifications
from .auth import AuthState
from .helpers import play


class NotificationState(AuthState):
    """Notification bell + live pop-ups for both admins and customers."""

    notifications: list[dict[str, Any]] = []
    unread_count: int = 0
    _last_notification_id: int = 0
    _notifications_primed: bool = False

    def _poll_notifications(self) -> list:
        """Reload the bell. Anything newer than what we already saw is shown as a pop-up with sound."""
        rows = notifications.latest(self.role, self.user_id)
        events: list = []
        if self._notifications_primed:
            fresh = [row for row in rows if row["id"] > self._last_notification_id]
            for row in reversed(fresh):  # oldest first
                events.append(
                    rx.toast.info(
                        row["title"],
                        description=row["message"],
                        position="bottom-right",
                        duration=7000,
                        close_button=True,
                    )
                )
            if fresh:
                events.append(play("chime"))
        if rows:
            self._last_notification_id = max(self._last_notification_id, rows[0]["id"])
        self._notifications_primed = True
        self.notifications = rows
        self.unread_count = notifications.unread_count(self.role, self.user_id)
        return events

    def mark_notifications_read(self):
        notifications.mark_all_read(self.role, self.user_id)
        self.unread_count = 0
