import tempfile
import unittest
from pathlib import Path

import database


class CanteenDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        database.DB_PATH = Path(self.temp_dir.name) / "test.db"
        database.init_db()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_read_menu_item(self):
        with database.get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 1)",
                ("Tea", "Beverages", 15.0),
            )
            item = conn.execute(
                "SELECT * FROM menu_items WHERE item_id=?", (cursor.lastrowid,)
            ).fetchone()
        self.assertEqual(item["item_name"], "Tea")
        self.assertEqual(item["availability"], 1)

    def test_transactional_multi_item_order_and_total(self):
        with database.get_connection() as conn:
            first = conn.execute(
                "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 1)",
                ("Dosa", "Breakfast", 45.0),
            ).lastrowid
            second = conn.execute(
                "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 1)",
                ("Coffee", "Beverages", 30.0),
            ).lastrowid
        with database.get_connection() as conn:
            conn.execute("BEGIN")
            order = conn.execute(
                "INSERT INTO orders (customer_name, usn, total_amount, pickup_time) VALUES (?, ?, ?, ?)",
                ("Test Student", "1AB23CS001", 120.0, "2027-01-01 12:30"),
            )
            order_id = order.lastrowid
            conn.executemany(
                "INSERT INTO order_items (order_id, item_id, quantity, item_price) VALUES (?, ?, ?, ?)",
                [(order_id, first, 2, 45.0), (order_id, second, 1, 30.0)],
            )

        with database.get_connection() as conn:
            stored = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
            lines = conn.execute(
                "SELECT quantity, item_price FROM order_items WHERE order_id=?", (order_id,)
            ).fetchall()
        self.assertEqual(stored["total_amount"], 120.0)
        self.assertEqual(len(lines), 2)
        self.assertEqual(sum(row["quantity"] * row["item_price"] for row in lines), 120.0)

    def test_unavailable_item_is_not_read_by_student_menu_query(self):
        with database.get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 0)",
                ("Sold Out", "Lunch", 50.0),
            )
            available = conn.execute(
                "SELECT * FROM menu_items WHERE item_id=? AND availability=1",
                (cursor.lastrowid,),
            ).fetchone()
        self.assertIsNone(available)

    def test_status_update_and_pickup_time_are_persisted(self):
        with database.get_connection() as conn:
            order_id = conn.execute(
                "INSERT INTO orders (customer_name, usn, total_amount, pickup_time) VALUES (?, ?, ?, ?)",
                ("Test Student", "1AB23CS001", 50.0, "2027-01-01 12:30"),
            ).lastrowid
            conn.execute("UPDATE orders SET status='Ready for Pickup' WHERE order_id=?", (order_id,))
            stored = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
        self.assertEqual(stored["status"], "Ready for Pickup")
        self.assertEqual(stored["pickup_time"], "2027-01-01 12:30")


if __name__ == "__main__":
    unittest.main()
