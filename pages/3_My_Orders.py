import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import database
import auth

st.set_page_config(page_title="My orders", page_icon=":material/receipt_long:", layout="wide")
auth.require_role("student")
st.title("My orders", icon=":material/receipt_long:")
st.caption("Track every order placed with your USN.")
usn = st.session_state.get("student_usn", "").strip().upper()

if usn:
    with database.get_connection() as conn:
        orders = conn.execute(
            "SELECT * FROM orders WHERE usn=? ORDER BY order_date DESC", (usn,)
        ).fetchall()
    if not orders:
        st.info("No orders found for this USN.")
    for order in orders:
        with st.expander(f"Order #{order['order_id']} — {order['status']} — ₹{order['total_amount']:.2f}", expanded=False):
            st.write(f"Placed: {order['order_date']}")
            st.write(f"Pickup: {order['pickup_time'] or 'Not scheduled'}")
            st.write(f"Payment: {order['payment_method'] or 'Not recorded'} ({order['payment_status'] or 'Pending'})")
            with database.get_connection() as conn:
                items = conn.execute(
                    """
                    SELECT oi.quantity, oi.item_price, m.item_name
                    FROM order_items oi JOIN menu_items m ON m.item_id=oi.item_id
                    WHERE oi.order_id=?
                    """,
                    (order["order_id"],),
                ).fetchall()
            for item in items:
                st.write(f"{item['item_name']} × {item['quantity']} — ₹{item['item_price'] * item['quantity']:.2f}")
