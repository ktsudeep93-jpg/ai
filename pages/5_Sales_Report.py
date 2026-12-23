import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import database
import auth

st.set_page_config(page_title="Sales report", page_icon=":material/analytics:", layout="wide")
auth.require_role("admin")
st.title("Daily sales report", icon=":material/analytics:")
st.caption("Track today's performance and order history.")

with database.get_connection() as conn:
    today = conn.execute(
        """
        SELECT COUNT(*) AS orders,
               COALESCE(SUM(CASE WHEN status != 'Cancelled' THEN total_amount ELSE 0 END),0) AS sales,
               SUM(CASE WHEN status='Pending' OR status='Preparing' THEN 1 ELSE 0 END) AS pending,
               SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) AS completed
        FROM orders WHERE date(order_date)=date('now','localtime')
        """
    ).fetchone()
    history = conn.execute(
        """
        SELECT order_id, customer_name, usn, order_date, total_amount, status, pickup_time,
               payment_method, payment_status
        FROM orders ORDER BY order_date DESC
        """
    ).fetchall()
    daily = conn.execute(
        """
        SELECT date(order_date) AS day,
               COUNT(*) AS orders,
               SUM(CASE WHEN status != 'Cancelled' THEN total_amount ELSE 0 END) AS sales
        FROM orders GROUP BY date(order_date) ORDER BY day DESC LIMIT 30
        """
    ).fetchall()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Today's Orders", today["orders"])
c2.metric("Today's Sales", f"₹{today['sales']:,.2f}")
c3.metric("Pending", today["pending"] or 0)
c4.metric("Completed", today["completed"] or 0)

st.divider()
st.subheader("Sales trend")
if daily:
    chart_df = pd.DataFrame([dict(row) for row in daily]).sort_values("day")
    st.bar_chart(chart_df.set_index("day")["sales"])
else:
    st.info("No sales data yet.")

st.subheader("Order history")
if history:
    st.dataframe(pd.DataFrame([dict(row) for row in history]), use_container_width=True, hide_index=True)
else:
    st.info("No order history.")
