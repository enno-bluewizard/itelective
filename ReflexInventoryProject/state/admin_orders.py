from typing import Any

from ..repositories import orders
from .helpers import popup
from .notifications import NotificationState


class AdminOrdersState(NotificationState):
    """Order management: every checkout, with a Shopee-style tracking flow the admin advances."""

    orders: list[dict[str, Any]] = []
    tracking_open: bool = False
    tracking_order: dict[str, Any] = {}
    tracking_steps: list[dict[str, Any]] = []

    def set_tracking_open(self, value: bool):
        self.tracking_open = value

    def _load(self) -> None:
        self.orders = orders.list_orders()
        if self.tracking_open and self.tracking_order:
            self._load_tracking(int(self.tracking_order["id"]))

    def _load_tracking(self, order_id: int) -> None:
        self.tracking_order = next((o for o in self.orders if o["id"] == order_id), {})
        self.tracking_steps = orders.tracking_steps(order_id)

    def open_orders(self):
        redirect = self._guard("admin")
        if redirect:
            return redirect
        self._load()
        return self._poll_notifications()

    def tick(self, _date: str = ""):
        if not (self.is_logged_in and self.role == "admin"):
            return
        self._load()
        return self._poll_notifications()

    def track(self, order_id: int):
        self._load_tracking(order_id)
        self.tracking_open = True

    def advance(self, order_id: int):
        result = orders.advance_status(order_id)
        self._load()
        if result is None:
            return popup("warning", "Nothing to update", "This order is already delivered.", "chime")
        tracking_no, status = result
        return popup("success", "Tracking updated", f"{tracking_no} → {status}. The customer was notified.", "pop")
