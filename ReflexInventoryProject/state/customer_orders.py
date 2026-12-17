from typing import Any

import reflex as rx

from ..repositories import orders
from .cart import CartState


class CustomerOrdersState(CartState):
    """'My Orders' page with Shopee-style tracking."""

    my_orders: list[dict[str, Any]] = []
    tracking_open: bool = False
    tracking_order: dict[str, Any] = {}
    tracking_steps: list[dict[str, Any]] = []

    def set_tracking_open(self, value: bool):
        self.tracking_open = value

    def _load_orders(self) -> None:
        self.my_orders = orders.list_orders(user_id=self.user_id)
        if self.tracking_open and self.tracking_order:
            self._load_tracking(int(self.tracking_order["id"]))

    def _load_tracking(self, order_id: int) -> None:
        self.tracking_order = next((o for o in self.my_orders if o["id"] == order_id), {})
        self.tracking_steps = orders.tracking_steps(order_id)

    def open_orders(self):
        redirect = self._guard("user")
        if redirect:
            return redirect
        self._load_catalog()
        self._load_orders()
        return self._poll_notifications()

    def tick_orders(self, _date: str = ""):
        if not (self.is_logged_in and self.role == "user"):
            return
        self._load_orders()
        return self._poll_notifications()

    def track_order(self, order_id: int):
        self._load_tracking(order_id)
        self.tracking_open = True
