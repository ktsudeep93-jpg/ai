# Canteen Pre-Order Management System

A complete Streamlit and SQLite application for college canteen pre-orders.

## Problem statement
Canteen queues waste student time and make demand difficult for administrators to manage. This system lets students browse a menu, place and track pre-orders, and choose pickup times. Administrators manage menu items and order statuses and review sales.

## Objectives
- Reduce canteen waiting time.
- Support multi-item orders and accurate totals.
- Maintain reliable SQLite records and relationships.
- Provide administrator workflow and daily sales reporting.

## Technology stack
- Python
- Streamlit
- SQLite
- Python virtual environment
- VS Code
- Git and GitHub

## Features
Home dashboard, food menu management, shopping cart checkout, order tracking, admin status management, daily sales reporting, and an order pickup-time scheduler. Student-facing and admin-facing pages are provided.

### Login and payment
The application has separate Student and Administrator login options. The default development administrator credentials are `admin` / `admin123`; override them with `CANTEEN_ADMIN_USERNAME` and `CANTEEN_ADMIN_PASSWORD`. Checkout offers Cash at counter, UPI, and Debit/Credit Card. This implementation records the selected method but does not connect to a live payment gateway, so UPI/card transactions are not automatically charged.

## Database design
`canteen.db` contains:
- `menu_items(item_id, item_name, category, price, availability)`
- `orders(order_id, customer_name, usn, order_date, total_amount, status, pickup_time, payment_method, payment_status)`
- `order_items(order_item_id, order_id, item_id, quantity, item_price)`

`orders.order_id` is referenced by `order_items.order_id`, and `menu_items.item_id` is referenced by `order_items.item_id`. Foreign-key enforcement is enabled for connections. `pickup_time` is an additive enhancement field in `orders`, stored as `YYYY-MM-DD HH:MM` text, and does not alter the three required tables or relationships.

## Folder structure
```text
canteen-preorder-system/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── TESTING.md
├── .gitignore
├── canteen.db
├── pages/
│   ├── 1_Food_Menu.py
│   ├── 2_Place_Order.py
│   ├── 3_My_Orders.py
│   ├── 4_Admin_Orders.py
│   └── 5_Sales_Report.py
└── assets/
```

## Windows installation
Open VS Code in the project folder.

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass`, then activate again.

## Run
```powershell
streamlit run app.py
```

The app normally opens at `http://localhost:8501`. Streamlit's sidebar provides navigation.

## Database reset
Stop the app and delete `canteen.db`; the next application start recreates and seeds the database.

## Screenshots
- [Role login](assets/login.png)
- [Home Dashboard](assets/home.png)
- [Food Menu](assets/food_menu.png)
- [Place Order](assets/place_order.png)
- [My Orders](assets/my_orders.png)
- [Admin Order Management](assets/admin_orders.png)
- [Daily Sales Report](assets/sales_report.png)

## Git and GitHub
Repository: https://github.com/ktsudeep93-jpg/ai

Create an empty repository on GitHub (do not add a README if this project README is being pushed).

```powershell
git init
git add .
git commit -m "Initial project setup"
git branch feature/pickup-time-scheduler
git checkout feature/pickup-time-scheduler
git add .
git commit -m "Add pickup time scheduler"
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin feature/pickup-time-scheduler
```

Command explanations:
- `git init`: initializes repository metadata.
- `git add .`: stages project files.
- `git commit`: records staged changes.
- `git branch`: creates a feature branch.
- `git checkout`: switches to that branch.
- `git remote add origin`: associates GitHub as `origin`.
- `git push -u`: publishes the branch and upstream tracking.

Use `git remote set-url origin ...` if the URL changes. This project cannot truthfully claim a push until credentials and a real GitHub URL are supplied and the push succeeds.

## Future enhancements
Authentication and role-based access, payments, notifications, menu photos, inventory control, refunds, and push/email pickup reminders.

## AI tools used
This project was generated and validated with an AI-assisted software engineering assistant; final code, database behavior, and GitHub actions should be reviewed by the developer.
