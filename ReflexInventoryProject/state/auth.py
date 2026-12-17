from typing import Any

import reflex as rx

from ..repositories import users


class AuthState(rx.State):
    is_logged_in: bool = False
    role: str = ""
    user_id: int = 0
    username: str = ""
    display_name: str = ""
    auth_error: str = ""

    # ---- pages -----------------------------------------------------------------
    def open_auth_page(self):
        """on_load of / and /register: send signed-in people to their home page."""
        self.auth_error = ""
        if self.is_logged_in:
            return rx.redirect("/admin" if self.role == "admin" else "/store")

    def login(self, form_data: dict[str, Any]):
        account = users.authenticate(str(form_data.get("username", "")), str(form_data.get("password", "")))
        if account is None:
            self.auth_error = "Wrong username or password."
            return
        self._sign_in(account)
        return rx.redirect("/admin" if account["role"] == "admin" else "/store")

    def register(self, form_data: dict[str, Any]):
        password = str(form_data.get("password", ""))
        if password != str(form_data.get("confirm", "")):
            self.auth_error = "Passwords do not match."
            return
        try:
            users.register_customer(
                str(form_data.get("username", "")), str(form_data.get("full_name", "")), password
            )
        except users.RegistrationError as error:
            self.auth_error = str(error)
            return
        account = users.authenticate(str(form_data.get("username", "")), password)
        self._sign_in(account)
        return rx.redirect("/store")

    def logout(self):
        self.reset()  # clears this state and every sub-state (cart, notifications, ...)
        return rx.redirect("/")

    # ---- helpers ---------------------------------------------------------------
    def _sign_in(self, account: dict[str, Any]) -> None:
        self.is_logged_in = True
        self.role = account["role"]
        self.user_id = account["id"]
        self.username = account["username"]
        self.display_name = account["full_name"]
        self.auth_error = ""

    def _guard(self, role: str):
        """Return a redirect when the visitor may not see a page of this role."""
        if not self.is_logged_in:
            return rx.redirect("/")
        if self.role != role:
            return rx.redirect("/admin" if self.role == "admin" else "/store")
        return None
