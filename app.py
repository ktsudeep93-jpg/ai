import sys
from pathlib import Path
import sqlite3

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import database
import auth

st.set_page_config(page_title="Canteen Pre-Order", page_icon="🍽️", layout="wide")
database.init_db()

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem;}
    [data-testid="stMetric"] {background:#fff7ed; border:1px solid #fed7aa; border-radius:14px; padding:16px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🍽️ Canteen Pre-Order Management")
st.caption("Skip the queue. Order ahead. Pick up fresh.")

if "role" not in st.session_state:
    st.session_state.role = None

if st.session_state.role is None:
    st.subheader("Login")
    login_type = st.radio("Login as", ["Student", "Administrator"], horizontal=True)
    if login_type == "Student":
        auth.student_login()
    else:
        auth.admin_login()
        st.caption("Default development administrator: admin / admin123")
    st.stop()

role = st.session_state.role
sidebar_label = "Student" if role == "student" else "Administrator"
st.sidebar.success(f"Logged in as {sidebar_label}")
if role == "student":
    st.sidebar.write(st.session_state.get("student_name", ""))
    st.sidebar.write(st.session_state.get("student_usn", ""))
if st.sidebar.button("Logout"):
    for key in ("role", "student_name", "student_usn"):
        st.session_state.pop(key, None)
    st.session_state.role = None
    st.rerun()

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
    available = conn.execute("SELECT COUNT(*) AS n FROM menu_items WHERE availability=1").fetchone()["n"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Today's Orders", today_orders)
c2.metric("Today's Sales", f"₹{today_sales:,.2f}")
c3.metric("Active Pending", pending)
c4.metric("Available Items", available)

st.divider()
st.subheader("Quick actions")
if role == "student":
    a, b = st.columns(2)
    a.page_link("pages/2_Place_Order.py", label="Place a pre-order", icon="🛒", use_container_width=True)
    b.page_link("pages/3_My_Orders.py", label="View my orders", icon="🧾", use_container_width=True)
else:
    a, b, c = st.columns(3)
    a.page_link("pages/1_Food_Menu.py", label="Manage menu", icon="🍛", use_container_width=True)
    b.page_link("pages/4_Admin_Orders.py", label="Manage orders", icon="✅", use_container_width=True)
    c.page_link("pages/5_Sales_Report.py", label="Sales report", icon="📊", use_container_width=True)
