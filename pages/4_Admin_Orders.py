import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import database
import auth

st.set_page_config(page_title="Order management", page_icon=":material/fact_check:", layout="wide")
auth.require_role("admin")
st.title("Order management", icon=":material/fact_check:")
st.caption("Review customer details and move orders through pickup.")
statuses = ["Pending", "Preparing", "Ready for Pickup", "Completed", "Cancelled"]

with database.get_connection() as conn:
    orders = conn.execute("SELECT * FROM orders ORDER BY order_date DESC").fetchall()

if not orders:
    st.info("No orders have been placed.")

for order in orders:
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
        c1.markdown(f"**Order #{order['order_id']}**")
        c2.write(order["customer_name"])
        c3.write(order["usn"])
        c4.write(f"₹{order['total_amount']:.2f}")
        c1, c2, c3 = st.columns([2, 2, 2])
        c1.write(str(order["order_date"]))
        c2.write(f"Pickup: {order['pickup_time'] or 'Not scheduled'}")
        c2.write(f"Payment: {order['payment_method'] or 'Not recorded'}")
        status_index = statuses.index(order["status"]) if order["status"] in statuses else 0
        new_status = c3.selectbox("Status", statuses, index=status_index, key=f"status_{order['order_id']}")
        with database.get_connection() as conn:
            items = conn.execute(
                """
                SELECT m.item_name, oi.quantity, oi.item_price
                FROM order_items oi JOIN menu_items m ON m.item_id=oi.item_id
                WHERE oi.order_id=?
                """,
                (order["order_id"],),
            ).fetchall()
        st.write(" • ".join(f"{i['item_name']} × {i['quantity']}" for i in items))
        if st.button("Update status", key=f"update_{order['order_id']}"):
            with database.get_connection() as conn:
                conn.execute("UPDATE orders SET status=? WHERE order_id=?", (new_status, order["order_id"]))
            st.success(f"Order #{order['order_id']} updated to {new_status}.")
            st.rerun()
