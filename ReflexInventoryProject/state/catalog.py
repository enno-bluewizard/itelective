from typing import Any

import reflex as rx

from ..repositories import products
from .notifications import NotificationState


class CatalogState(NotificationState):
    """Customer-side product browsing (active products, newest first)."""

    products: list[dict[str, Any]] = []
    search: str = ""
    category: str = "All"

    def set_search(self, value: str):
        self.search = value

    def set_category(self, value: str):
        self.category = value

    def _load_catalog(self) -> None:
        self.products = products.list_products(include_archived=False)

    @rx.var
    def categories(self) -> list[str]:
        seen: dict[str, str] = {}
        for item in self.products:
            seen.setdefault(item["category"].lower(), item["category"])
        return ["All", *sorted(seen.values(), key=str.lower)]

    @rx.var
    def filtered_products(self) -> list[dict[str, Any]]:
        term = self.search.strip().lower()
        return [
            item
            for item in self.products
            if (self.category == "All" or item["category"].lower() == self.category.lower())
            and (not term or term in item["name"].lower())
        ]
