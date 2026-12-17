"""Application entry point: theme, sounds, and the route table. All logic lives in the sub-packages."""

import reflex as rx

from .config import REFRESH_INTERVAL_MS  # noqa: F401  (re-exported for convenience)
from .core.database import initialize_database
from .core.uploads import image_api
from .pages.admin_add_product import admin_add_product_page
from .pages.admin_dashboard import admin_dashboard_page
from .pages.admin_orders import admin_orders_page
from .pages.admin_products import admin_products_page
from .pages.auth_pages import login_page, register_page
from .pages.cart import cart_page
from .pages.my_orders import my_orders_page
from .pages.store import store_page
from .state.admin_add_product import AddProductState
from .state.admin_dashboard import AdminDashboardState
from .state.admin_orders import AdminOrdersState
from .state.admin_products import AdminProductsState
from .state.auth import AuthState
from .state.customer_orders import CustomerOrdersState
from .state.cart import CartState

initialize_database()

# Audio cues used by the pop-up notifications (files live in assets/).
SOUND_SCRIPT = """
window.rfxSounds = window.rfxSounds || {};
window.rfxPlay = function (name) {
  try {
    var audio = window.rfxSounds[name] || (window.rfxSounds[name] = new Audio('/' + name + '.wav'));
    audio.currentTime = 0;
    audio.volume = 0.8;
    var p = audio.play();
    if (p && p.catch) { p.catch(function () {}); }
  } catch (e) {}
};
"""

app = rx.App(
    theme=rx.theme(accent_color="indigo", gray_color="slate", radius="large", scaling="100%"),
    stylesheets=["https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"],
    style={"font_family": "Inter, system-ui, sans-serif"},
    head_components=[rx.script(SOUND_SCRIPT)],
    api_transformer=image_api,
)

# --- shared -----------------------------------------------------------------------
app.add_page(login_page, route="/", title="Sign in | Reflex Store", on_load=AuthState.open_auth_page)
app.add_page(register_page, route="/register", title="Sign up | Reflex Store", on_load=AuthState.open_auth_page)

# --- customer ---------------------------------------------------------------------
app.add_page(store_page, route="/store", title="Shop | Reflex Store", on_load=CartState.open_store)
app.add_page(cart_page, route="/cart", title="Your cart | Reflex Store", on_load=CartState.open_store)
app.add_page(my_orders_page, route="/orders", title="My orders | Reflex Store", on_load=CustomerOrdersState.open_orders)

# --- admin ------------------------------------------------------------------------
app.add_page(admin_dashboard_page, route="/admin", title="Dashboard | Reflex Admin", on_load=AdminDashboardState.open_dashboard)
app.add_page(admin_products_page, route="/admin/products", title="Products | Reflex Admin", on_load=AdminProductsState.open_products)
app.add_page(admin_add_product_page, route="/admin/products/new", title="Add product | Reflex Admin", on_load=AddProductState.open_form)
app.add_page(admin_orders_page, route="/admin/orders", title="Orders | Reflex Admin", on_load=AdminOrdersState.open_orders)
