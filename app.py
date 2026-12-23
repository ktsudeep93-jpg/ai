import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auth
import database

st.set_page_config(
    page_title="Canteen pre-orders",
    page_icon=":material/restaurant:",
    layout="wide",
)
database.init_db()

if "role" not in st.session_state:
    st.session_state.role = None

if st.session_state.role is None:
    st.title("Canteen pre-orders", icon=":material/restaurant:")
    st.caption("Fresh food, less waiting.")

    intro, login = st.columns([1.15, 0.85], gap="large")
    with intro:
        with st.container(border=True):
            st.subheader("Order ahead. Pick up on time.", divider="orange")
            st.write(
                "Browse the daily menu, build a multi-item order, choose a pickup "
                "time, and track its progress from one place."
            )
            st.write(":material/check_circle: View available food")
            st.write(":material/check_circle: Pre-order multiple items")
            st.write(":material/check_circle: Follow order status")

    with login:
        with st.container(border=True):
            st.subheader("Welcome")
            login_type = st.segmented_control(
                "Choose account",
                ["Student", "Administrator"],
                default="Student",
                width="stretch",
            )
            if login_type == "Student":
                auth.student_login()
            else:
                auth.admin_login()
                st.caption("Development administrator: admin / admin123")
    st.stop()

role = st.session_state.role
sidebar_label = "Student" if role == "student" else "Administrator"
st.sidebar.title("Canteen")
st.sidebar.caption(sidebar_label)
if role == "student":
    st.sidebar.write(st.session_state.get("student_name", ""))
    st.sidebar.write(st.session_state.get("student_usn", ""))
if st.sidebar.button("Log out", icon=":material/logout:", width="stretch"):
    for key in ("role", "student_name", "student_usn"):
        st.session_state.pop(key, None)
    st.session_state.role = None
    st.rerun()

st.title("Today at the canteen", icon=":material/dashboard:")
st.caption("A quick overview of orders and availability.")

with database.get_connection() as conn:
    today_orders = conn.execute(
        "SELECT COUNT(*) AS n FROM orders WHERE date(order_date)=date('now','localtime')"
    ).fetchone()["n"]
    today_sales = conn.execute(
        """
        SELECT COALESCE(SUM(total_amount),0) AS total FROM orders
        WHERE date(order_date)=date('now','localtime') AND status != 'Cancelled'
        """
    ).fetchone()["total"]
    pending = conn.execute(
        "SELECT COUNT(*) AS n FROM orders WHERE status='Pending' OR status='Preparing'"
    ).fetchone()["n"]
    available = conn.execute(
        "SELECT COUNT(*) AS n FROM menu_items WHERE availability=1"
    ).fetchone()["n"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Today's orders", today_orders, border=True)
c2.metric("Today's sales", f"₹{today_sales:,.2f}", border=True)
c3.metric("Active orders", pending, border=True)
c4.metric("Available items", available, border=True)

st.subheader("Quick actions")
if role == "student":
    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("### :material/shopping_cart: Place an order")
            st.write("Browse available items and choose a pickup time.")
            st.page_link("pages/2_Place_Order.py", label="Start an order", icon=":material/arrow_forward:", width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("### :material/receipt_long: My orders")
            st.write("Review status, items, payment, and pickup details.")
            st.page_link("pages/3_My_Orders.py", label="View my orders", icon=":material/arrow_forward:", width="stretch")
else:
    a, b, c = st.columns(3)
    actions = [
        ("pages/1_Food_Menu.py", "restaurant_menu", "Menu", "Add, edit, and manage availability."),
        ("pages/4_Admin_Orders.py", "fact_check", "Orders", "Review and update customer orders."),
        ("pages/5_Sales_Report.py", "analytics", "Sales", "Monitor daily sales and order history."),
    ]
    for column, (page, icon, title, description) in zip((a, b, c), actions):
        with column:
            with st.container(border=True):
                st.markdown(f"### :material/{icon}: {title}")
                st.write(description)
                st.page_link(page, label=f"Open {title.lower()}", icon=":material/arrow_forward:", width="stretch")
