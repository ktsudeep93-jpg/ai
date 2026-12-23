import sys
from pathlib import Path
from datetime import datetime, time

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import database
import auth

st.set_page_config(page_title="Place order", page_icon=":material/shopping_cart:", layout="wide")
auth.require_role("student")
st.title("Place a pre-order", icon=":material/shopping_cart:")
st.caption("Find a dish, add quantities, and schedule your pickup.")

if "cart" not in st.session_state:
    st.session_state.cart = {}

with database.get_connection() as conn:
    menu = conn.execute(
        "SELECT * FROM menu_items WHERE availability=1 ORDER BY category, item_name"
    ).fetchall()

left, right = st.columns([2, 1], gap="large")
with left:
    st.subheader("Available menu", divider="orange")
    search = st.text_input("Search menu", placeholder="Item name")
    categories = sorted({item["category"] for item in menu})
    category = st.selectbox("Category", ["All"] + categories)
    if not menu:
        st.info("No items are currently available.")
    for item in menu:
        if search.strip().lower() not in item["item_name"].lower():
            continue
        if category != "All" and item["category"] != category:
            continue
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.markdown(f"**{item['item_name']}**  \n{item['category']}")
            c2.markdown(f"### ₹{item['price']:.2f}")
            qty = c3.number_input("Qty", 1, 20, 1, key=f"qty_{item['item_id']}")
            if c3.button("Add", key=f"add_{item['item_id']}"):
                if qty <= 0:
                    st.error("Quantity must be positive.")
                else:
                    item_id = str(item["item_id"])
                    st.session_state.cart[item_id] = st.session_state.cart.get(item_id, 0) + int(qty)
                    st.success(f"Added {item['item_name']}.")

with right:
    st.subheader("Shopping cart", divider="orange")
    if not st.session_state.cart:
        st.caption("Your cart is empty.")
    else:
        cart_total = 0.0
        for item_id, qty in list(st.session_state.cart.items()):
            with database.get_connection() as conn:
                item = conn.execute(
                    "SELECT * FROM menu_items WHERE item_id=? AND availability=1", (item_id,)
                ).fetchone()
            if not item:
                del st.session_state.cart[item_id]
                continue
            line = item["price"] * qty
            cart_total += line
            c1, c2 = st.columns([3, 1])
            c1.write(f"{item['item_name']} × {qty}")
            c2.write(f"₹{line:.2f}")
            if c1.button("Remove", key=f"remove_{item_id}"):
                del st.session_state.cart[item_id]
                st.rerun()
        st.markdown(f"### Total: ₹{cart_total:.2f}")

        with st.form("checkout"):
            customer_name = st.text_input(
                "Student name", value=st.session_state.get("student_name", "")
            )
            usn = st.text_input("USN", value=st.session_state.get("student_usn", "")).upper()
            pickup_date = st.date_input("Pickup date", datetime.now().date())
            pickup_time = st.time_input("Preferred pickup time", time(12, 30), step=900)
            payment_method = st.selectbox(
                "Payment method",
                ["Cash at counter", "UPI", "Debit/Credit Card"],
            )
            st.caption(
                "Payment method is recorded. This app does not process live card or UPI payments."
            )
            confirmed = st.form_submit_button("Confirm & place order", type="primary")

        if confirmed:
            if not customer_name.strip() or len(customer_name.strip()) < 2:
                st.error("Enter a valid student name.")
            elif not usn.strip():
                st.error("USN is required.")
            elif not st.session_state.cart:
                st.error("Cart is empty.")
            else:
                pickup = f"{pickup_date.isoformat()} {pickup_time.strftime('%H:%M')}"
                pickup_datetime = datetime.combine(pickup_date, pickup_time)
                if pickup_datetime <= datetime.now():
                    st.error("Pickup date and time must be in the future.")
                    st.stop()
                try:
                    with database.get_connection() as conn:
                        conn.execute("BEGIN")
                        total = 0.0
                        lines = []
                        for item_id, qty in st.session_state.cart.items():
                            item = conn.execute(
                                "SELECT * FROM menu_items WHERE item_id=? AND availability=1",
                                (item_id,),
                            ).fetchone()
                            if not item:
                                raise ValueError("A cart item is unavailable.")
                            if int(qty) <= 0:
                                raise ValueError("Quantities must be positive.")
                            total += item["price"] * int(qty)
                            lines.append((item["item_id"], int(qty), item["price"]))
                        cursor = conn.execute(
                            """
                            INSERT INTO orders (
                                customer_name, usn, total_amount, status, pickup_time,
                                payment_method, payment_status
                            )
                            VALUES (?, ?, ?, 'Pending', ?, ?, 'Pending')
                            """,
                            (
                                customer_name.strip(),
                                usn.strip().upper(),
                                total,
                                pickup,
                                payment_method,
                            ),
                        )
                        order_id = cursor.lastrowid
                        conn.executemany(
                            """
                            INSERT INTO order_items (order_id, item_id, quantity, item_price)
                            VALUES (?, ?, ?, ?)
                            """,
                            [(order_id, item_id, qty, price) for item_id, qty, price in lines],
                        )
                    st.session_state.cart = {}
                    st.success(
                        f"Order #{order_id} placed successfully! "
                        f"Pickup: {pickup}. Payment: {payment_method}."
                    )
                    st.balloons()
                except Exception as exc:
                    st.error(f"Order could not be placed: {exc}")
