from typing import Any

import reflex as rx

from ..core.formatting import money
from ..repositories import orders
from .catalog import CatalogState
from .helpers import popup


class CartState(CatalogState):
    cart: list[dict[str, Any]] = []

    # ---- page loading / automatic refresh -------------------------------------
    def open_store(self):
        redirect = self._guard("user")
        if redirect:
            return redirect
        self._load_catalog()
        self._sync_cart()
        return self._poll_notifications()

    def tick(self, _date: str = ""):
        """Runs every few seconds on customer pages: fresh stock/prices, cart check, new notifications."""
        if not (self.is_logged_in and self.role == "user"):
            return
        self._load_catalog()
        events = self._poll_notifications()
        if self._sync_cart():
            events += popup("warning", "Your cart was updated", "Stock or prices changed for some items.", "chime")
        return events

    # ---- cart -------------------------------------------------------------------
    def _sync_cart(self) -> bool:
        """Re-price the cart against current stock. Returns True if something had to change."""
        live = {item["id"]: item for item in self.products}
        changed = False
        synced: list[dict[str, Any]] = []
        for line in self.cart:
            product = live.get(line["id"])
            if product is None or product["stock"] <= 0:
                changed = True
                continue
            quantity = min(line["quantity"], product["stock"])
            if quantity != line["quantity"] or product["price"] != line["price"]:
                changed = True
            synced.append(self._line(product, quantity))
        if synced != self.cart:
            self.cart = synced
        return changed

    @staticmethod
    def _line(product: dict[str, Any], quantity: int) -> dict[str, Any]:
        return {
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "price_text": product["price_text"],
            "quantity": quantity,
            "stock": product["stock"],
            "subtotal_text": money(product["price"] * quantity),
            "image_url": product["image_url"],
            "has_image": product["has_image"],
            "emoji": product["emoji"],
            "tile": product["tile"],
        }

    def _find(self, product_id: int) -> dict[str, Any] | None:
        return next((item for item in self.products if item["id"] == product_id), None)

    def add_to_cart(self, product_id: int):
        product = self._find(product_id)
        if product is None:
            return popup("error", "Item unavailable", "This product is no longer on sale.", "chime")
        in_cart = next((line for line in self.cart if line["id"] == product_id), None)
        quantity = (in_cart["quantity"] if in_cart else 0) + 1
        if quantity > product["stock"]:
            return popup(
                "warning",
                "Not enough stock",
                f"Only {product['stock']} available." if product["stock"] else "Sorry, this item is sold out.",
                "chime",
            )
        line = self._line(product, quantity)
        if in_cart is None:
            self.cart = [*self.cart, line]
        else:
            self.cart = [line if item["id"] == product_id else item for item in self.cart]
        return popup("success", "Added to cart", f"{product['name']}  ·  {self.cart_count} item(s) in your cart", "pop")

    def change_quantity(self, product_id: int, delta: int):
        product = self._find(product_id)
        line = next((item for item in self.cart if item["id"] == product_id), None)
        if line is None or product is None:
            return
        quantity = line["quantity"] + delta
        if quantity > product["stock"]:
            return popup("warning", "Not enough stock", f"Only {product['stock']} available.", "chime")
        if quantity <= 0:
            self.cart = [item for item in self.cart if item["id"] != product_id]
        else:
            self.cart = [
                self._line(product, quantity) if item["id"] == product_id else item for item in self.cart
            ]

    def remove_from_cart(self, product_id: int):
        self.cart = [line for line in self.cart if line["id"] != product_id]
        return popup("info", "Removed from cart", sound="pop")

    @rx.var
    def cart_count(self) -> int:
        return sum(int(line["quantity"]) for line in self.cart)

    @rx.var
    def cart_total_text(self) -> str:
        return money(sum(line["price"] * line["quantity"] for line in self.cart))

    # ---- checkout ---------------------------------------------------------------
    def checkout(self):
        if not self.cart:
            return popup("warning", "Your cart is empty", sound="chime")
        try:
            result = orders.place_order(self.user_id, self.display_name, self.cart)
        except orders.CheckoutError as error:
            self._load_catalog()
            self._sync_cart()
            return popup("error", "Checkout failed", str(error), "chime")
        self.cart = []
        self._load_catalog()
        return [
            rx.redirect("/orders"),
            *popup("success", f"Order #{result['id']} placed!", f"Total {money(result['total'])}. You can track it here.", "chime"),
        ]
