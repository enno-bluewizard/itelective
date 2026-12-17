from typing import Any

from ..repositories import analytics
from .notifications import NotificationState


class AdminDashboardState(NotificationState):
    stats: dict[str, Any] = {}
    sales: list[dict[str, Any]] = []
    top_products: list[dict[str, Any]] = []
    stock_by_category: list[dict[str, Any]] = []
    status_pie: list[dict[str, Any]] = []

    def _load(self) -> None:
        data = analytics.dashboard_data()
        self.stats = data["stats"]
        self.sales = data["sales"]
        self.top_products = data["top_products"]
        self.stock_by_category = data["stock_by_category"]
        self.status_pie = data["status_pie"]

    def open_dashboard(self):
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
