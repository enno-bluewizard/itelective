import reflex as rx

from ..components.common import page_title
from ..components.layout import admin_shell
from ..state.admin_dashboard import AdminDashboardState as S

rc = rx.recharts


def _stat(icon: str, label: str, value, color: str) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.center(rx.icon(icon, size=22, color=f"var(--{color}-11)"), width="46px", height="46px",
                      border_radius="12px", background=f"var(--{color}-4)"),
            rx.vstack(
                rx.text(label, size="2", color="gray"),
                rx.heading(value, size="6"),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
        ),
        width="100%",
    )


def _chart_card(title: str, subtitle: str, chart: rx.Component) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.vstack(rx.heading(title, size="4"), rx.text(subtitle, size="2", color="gray"), spacing="0", align="start"),
            chart,
            spacing="3",
            width="100%",
        ),
        width="100%",
    )


def _revenue_chart() -> rx.Component:
    return rc.area_chart(
        rc.area(data_key="revenue", stroke="#6366f1", fill="#6366f1", fill_opacity=0.18, type_="monotone"),
        rc.x_axis(data_key="day", tick_line=False, axis_line=False, font_size=12),
        rc.y_axis(tick_line=False, axis_line=False, font_size=12, width=70),
        rc.cartesian_grid(stroke_dasharray="3 3", vertical=False),
        rc.graphing_tooltip(),
        data=S.sales,
        width="100%",
        height=280,
    )


def _orders_chart() -> rx.Component:
    return rc.bar_chart(
        rc.bar(data_key="orders", fill="#06b6d4", radius=[6, 6, 0, 0]),
        rc.x_axis(data_key="day", tick_line=False, axis_line=False, font_size=12),
        rc.y_axis(tick_line=False, axis_line=False, font_size=12, allow_decimals=False, width=30),
        rc.cartesian_grid(stroke_dasharray="3 3", vertical=False),
        rc.graphing_tooltip(),
        data=S.sales,
        width="100%",
        height=280,
    )


def _top_chart() -> rx.Component:
    return rc.bar_chart(
        rc.bar(data_key="units", fill="#8b5cf6", radius=[0, 6, 6, 0]),
        rc.x_axis(type_="number", allow_decimals=False, font_size=12),
        rc.y_axis(data_key="name", type_="category", width=150, font_size=12, tick_line=False, axis_line=False),
        rc.graphing_tooltip(),
        data=S.top_products,
        layout="vertical",
        width="100%",
        height=280,
    )


def _stock_chart() -> rx.Component:
    return rc.bar_chart(
        rc.bar(data_key="stock", radius=[6, 6, 0, 0], fill="#22c55e"),
        rc.x_axis(data_key="category", tick_line=False, axis_line=False, font_size=11, interval=0, angle=-30, text_anchor="end", height=70),
        rc.y_axis(tick_line=False, axis_line=False, font_size=12, width=40),
        rc.cartesian_grid(stroke_dasharray="3 3", vertical=False),
        rc.graphing_tooltip(),
        data=S.stock_by_category,
        width="100%",
        height=280,
    )


def _status_chart() -> rx.Component:
    return rc.pie_chart(
        rc.pie(data=S.status_pie, data_key="value", name_key="name", cx="50%", cy="50%",
               inner_radius=55, outer_radius=95, padding_angle=3, stroke="#fff"),
        rc.graphing_tooltip(),
        rc.legend(),
        width="100%",
        height=280,
    )


def admin_dashboard_page() -> rx.Component:
    content = rx.vstack(
        page_title("Dashboard", "Live overview of sales, stock and fulfilment."),
        rx.grid(
            _stat("banknote", "Revenue", S.stats["revenue"], "indigo"),
            _stat("shopping-bag", "Orders", S.stats["orders"], "cyan"),
            _stat("truck", "Still to deliver", S.stats["to_ship"], "amber"),
            _stat("boxes", "Active products", S.stats["products"], "green"),
            _stat("triangle-alert", "Low / out of stock", S.stats["low_stock"], "red"),
            columns=rx.breakpoints(initial="1", xs="2", lg="5"),
            spacing="4",
            width="100%",
        ),
        rx.grid(
            _chart_card("Revenue", "Last 14 days", _revenue_chart()),
            _chart_card("Orders per day", "Last 14 days", _orders_chart()),
            _chart_card("Best sellers", "Units sold, all time", _top_chart()),
            _chart_card("Order status", "Where every order is in fulfilment", _status_chart()),
            _chart_card("Stock by category", "Units on hand (active products)", _stock_chart()),
            columns=rx.breakpoints(initial="1", lg="2"),
            spacing="4",
            width="100%",
        ),
        spacing="5",
        width="100%",
    )
    return admin_shell(content, "dashboard", S.tick)
