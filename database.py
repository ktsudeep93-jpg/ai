import sqlite3
from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).resolve().parent / "canteen.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS menu_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                availability INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                usn TEXT NOT NULL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'Pending'
            );

            CREATE TABLE IF NOT EXISTS order_items (
                order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                item_id INTEGER,
                quantity INTEGER NOT NULL,
                item_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
            );
            """
        )
        # Safe additive enhancement; existing databases are migrated automatically.
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(orders)").fetchall()}
        if "pickup_time" not in columns:
            conn.execute("ALTER TABLE orders ADD COLUMN pickup_time TEXT")
        if "payment_method" not in columns:
            conn.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT")
        if "payment_status" not in columns:
            conn.execute("ALTER TABLE orders ADD COLUMN payment_status TEXT DEFAULT 'Pending'")


def seed_menu():
    items = [
        ("Masala Dosa", "Breakfast", 45.0),
        ("Veg Meals", "Lunch", 70.0),
        ("Veg Fried Rice", "Rice", 65.0),
        ("Cold Coffee", "Beverages", 50.0),
    ]
    with get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO menu_items (item_name, category, price, availability) VALUES (?, ?, ?, 1)",
                items,
            )


init_db()
seed_menu()
