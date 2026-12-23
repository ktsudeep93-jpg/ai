# Testing Report

Run the app and exercise the cases below. “Pass” requires the stated observable behavior.

| Test case ID | Test scenario | Expected result | Actual result |
|---|---|---|---|
| TC-01 | Add a new food item | Valid item appears and is stored with availability 1 | To be confirmed in live Streamlit run |
| TC-02 | Display all menu items | Added and seeded items appear in categorized menu | Seeded items verified in SQLite; UI to confirm |
| TC-03 | Place one-item order | One order and one order-item record are created; total matches price × quantity | Verify in live UI |
| TC-04 | Place multi-item order | One order plus separate order_items rows and correct total | Verify in live UI |
| TC-05 | Verify total calculation | Cart and stored total equal sum of item price × quantity | Implemented and verify live |
| TC-06 | Update order status | Admin status update persists | Implemented and verify live |
| TC-07 | View daily orders | Today's orders appear in dashboard/report | Implemented and verify live |
| TC-08 | Verify daily sales | Today's non-cancelled total appears in report/dashboard | Implemented and verify live |
| TC-09 | Order unavailable item | Item cannot be selected or is rejected transactionally | Menu hides unavailable items; verify |
| TC-10 | Invalid customer information | Empty/short name or empty USN shows error | Implemented |
| TC-11 | Zero or negative quantity | Quantity rejected or constrained to minimum 1 | UI min 1; direct cart add guards |
| TC-12 | Pickup scheduler | Date/time saved to order and shown in order views | Implemented |

Authentication checks:
- Student login accepts valid name and USN and exposes student pages.
- Administrator login accepts configured/default credentials and exposes administrator pages.
- Unauthorized direct page access is stopped with a login link.
- Logout clears the active role.

Payment checks:
- Checkout records Cash at counter, UPI, or Debit/Credit Card.
- Selected method and pending payment status are stored and shown.
- No live payment gateway is claimed or integrated.

Pickup scheduler implementation: the checkout page collects a date and 15-minute-step time, combines them as `YYYY-MM-DD HH:MM`, stores the value in `orders.pickup_time`, and displays it in student and administrator views.

## Automated checks performed
- Python compilation: passed.
- Database initialization: passed.
- Required menu and order columns: passed.
- Pickup-time migration: passed.

## Live run checklist
1. Start `streamlit run app.py`.
2. Open each sidebar page.
3. Add/edit/delete and availability-toggle an item.
4. Place one-item and multi-item orders.
5. Use My Orders with the order USN.
6. Update an order status.
7. Review today's metrics, chart and history.
8. Capture screenshots for `assets/`.
