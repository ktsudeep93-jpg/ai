import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import database
import auth

st.set_page_config(page_title="Food menu", page_icon=":material/restaurant_menu:", layout="wide")
auth.require_role("admin")
st.title("Food menu", icon=":material/restaurant_menu:")
st.caption("Maintain the dishes students can discover and pre-order.")

with st.form("add_item", clear_on_submit=True):
    c1, c2, c3 = st.columns([2, 2, 1])
    name = c1.text_input("Item name")
    category = c2.text_input("Category")
    price = c3.number_input("Price (₹)", min_value=0.01, step=1.0)
    if st.form_submit_button("Add item", type="primary"):
        if not name.strip() or not category.strip():
            st.error("Item name and category are required.")
        else:
            with database.get_connection() as conn:
                conn.execute(
                    "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 1)",
                    (name.strip(), category.strip(), float(price)),
                )
            st.success(f"{name.strip()} added.")
            st.rerun()

st.divider()
with database.get_connection() as conn:
    rows = conn.execute("SELECT * FROM menu_items ORDER BY category, item_name").fetchall()

if not rows:
    st.info("No menu items yet.")

for row in rows:
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2, 2, 1, 2])
        c1.subheader(row["item_name"])
        c2.write(row["category"])
        c3.write(f"₹{row['price']:.2f}")
        c4.write("✅ Available" if row["availability"] else "⛔ Unavailable")
        e1, e2, e3, e4 = st.columns([2, 2, 1, 2])
        new_name = e1.text_input("Name", row["item_name"], key=f"name_{row['item_id']}")
        new_category = e2.text_input("Category", row["category"], key=f"cat_{row['item_id']}")
        new_price = e3.number_input("Price", min_value=0.01, value=float(row["price"]), key=f"price_{row['item_id']}")
        avail = e4.toggle("Available", bool(row["availability"]), key=f"avail_{row['item_id']}")
        b1, b2 = st.columns(2)
        if b1.button("Save", key=f"save_{row['item_id']}"):
            if not new_name.strip() or not new_category.strip():
                st.error("Name and category cannot be empty.")
            else:
                with database.get_connection() as conn:
                    conn.execute(
                        "UPDATE menu_items SET item_name=?, category=?, price=?, availability=? WHERE item_id=?",
                        (new_name.strip(), new_category.strip(), float(new_price), int(avail), row["item_id"]),
                    )
                st.success("Item updated.")
                st.rerun()
        if b2.button("Delete", key=f"delete_{row['item_id']}"):
            try:
                with database.get_connection() as conn:
                    conn.execute("DELETE FROM menu_items WHERE item_id=?", (row["item_id"],))
                st.success("Item deleted.")
                st.rerun()
            except Exception as exc:
                st.error(f"Cannot delete: item appears in existing orders. ({exc})")
