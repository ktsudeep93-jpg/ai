import sys
from pathlib import Path
import sqlite3

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import database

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

today = sqlite3.connect(database.DB_PATH)
today.row_factory = sqlite3.Row
today.execute("PRAGMA foreign_keys = ON")

today_orders = today.execute(
    "SELECT COUNT(*) AS n FROM orders WHERE date(order_date)=date('now','localtime')"
).fetchone()["n"]
today_sales = today.execute(
    """
    SELECT COALESCE(SUM(total_amount),0) AS total FROM orders
    WHERE date(order_date)=date('now','localtime') AND status != 'Cancelled'
    """
).fetchone()["total"]
pending = today.execute(
    "SELECT COUNT(*) AS n FROM orders WHERE status='Pending' OR status='Preparing'"
).fetchone()["n"]
available = today.execute("SELECT COUNT(*) AS n FROM menu_items WHERE availability=1").fetchone()["n"]
today.close()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Today's Orders", today_orders)
c2.metric("Today's Sales", f"₹{today_sales:,.2f}")
c3.metric("Active Pending", pending)
c4.metric("Available Items", available)

st.divider()
st.subheader("Quick actions")
a, b, c = st.columns(3)
a.page_link("pages/1_Food_Menu.py", label="Browse & manage menu", icon="🍛", use_container_width=True)
b.page_link("pages/2_Place_Order.py", label="Place a pre-order", icon="🛒", use_container_width=True)
c.page_link("pages/4_Admin_Orders.py", label="Manage orders", icon="✅", use_container_width=True)

st.info("Use the sidebar to navigate all system pages.")
