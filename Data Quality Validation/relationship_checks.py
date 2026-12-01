
from pathlib import Path
import pandas as pd

# Project locations
project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"
report_folder = project_folder / "reports"

# Load datasets
orders = pd.read_csv(raw_folder / "01_Sales_Orders.csv")
inventory = pd.read_csv(raw_folder / "02_Inventory_Snapshot.csv")
sales = pd.read_csv(raw_folder / "03_Sales_Performance.csv")
tickets = pd.read_csv(raw_folder / "04_After_Sales_Tickets.csv")
products = pd.read_csv(raw_folder / "05_Product_Master.csv")

results = []

def section(title):
    results.append("\n" + "=" * 65)
    results.append(title)
    results.append("=" * 65)

def check_duplicates(df, column):
    return int(df[column].duplicated().sum())

# 1. Check unique identifiers
section("1. UNIQUE IDENTIFIER CHECKS")

for df, name, column in [
    (orders, "Sales Orders", "order_line_id"),
    (tickets, "After-Sales Tickets", "ticket_id"),
    (products, "Product Master", "product_id")
]:
    results.append(
        f"{name} - duplicate {column}: "
        f"{check_duplicates(df, column)}"
    )

# 2. Check product relationships
section("2. PRODUCT RELATIONSHIP CHECKS")

product_ids = set(products["product_id"].dropna())

for df, name in [
    (orders, "Sales Orders"),
    (inventory, "Inventory"),
    (tickets, "After-Sales Tickets")
]:
    missing_products = set(df["product_id"].dropna()) - product_ids

    results.append(
        f"{name} - product IDs not in Product Master: "
        f"{len(missing_products)}"
    )

    if missing_products:
        results.append(str(sorted(missing_products)[:20]))

# 3. Check order line relationships
section("3. ORDER LINE RELATIONSHIP CHECKS")

order_line_ids = set(orders["order_line_id"].dropna())

orphan_order_lines = (
    set(tickets["order_line_id"].dropna())
    - order_line_ids
)

results.append(
    "Ticket order lines not found in Sales Orders: "
    + str(len(orphan_order_lines))
)

# 4. Check missing dates against statuses
section("4. ORDER DELIVERY DATE CHECKS")

orders["actual_delivery_date"] = pd.to_datetime(
    orders["actual_delivery_date"], errors="coerce"
)

results.append(
    "Missing delivery date by order status:"
)

results.append(
    orders.groupby("order_status")["actual_delivery_date"]
    .apply(lambda x: x.isna().sum())
    .to_string()
)

# 5. Check ticket closing dates
section("5. TICKET CLOSING DATE CHECKS")

tickets["closed_at"] = pd.to_datetime(
    tickets["closed_at"], errors="coerce"
)

results.append(
    "Missing closing date by ticket status:"
)

results.append(
    tickets.groupby("ticket_status")["closed_at"]
    .apply(lambda x: x.isna().sum())
    .to_string()
)

# 6. Check invalid sales performance months
section("6. SALES PERFORMANCE MONTH CHECKS")

invalid_months = (
    sales["month"].astype("string").str.strip().str.lower() == "nat"
).sum()

results.append(f"Literal NaT month values: {invalid_months}")

# 7. Check unusual numeric values
section("7. NUMERIC BUSINESS RULE CHECKS")

results.append(
    "Orders with zero or negative quantities: "
    + str((orders["quantity"] <= 0).sum())
)

results.append(
    "Orders with discounts below 0% or above 100%: "
    + str(
        (
            (orders["discount_pct"] < 0)
            | (orders["discount_pct"] > 100)
        ).sum()
    )
)

results.append(
    "Products where list price is below unit cost: "
    + str(
        (products["list_price_aed"] < products["unit_cost_aed"]).sum()
    )
)

results.append(
    "Inventory records with negative quantities: "
    + str(
        (
            (inventory["on_hand_qty"] < 0)
            | (inventory["available_qty"] < 0)
            | (inventory["reserved_qty"] < 0)
        ).sum()
    )
)

# 8. Check inventory arithmetic
section("8. INVENTORY ARITHMETIC CHECK")

calculated_available = (
    inventory["on_hand_qty"] - inventory["reserved_qty"]
)

results.append(
    "Records where available quantity differs from "
    "on-hand minus reserved: "
    + str(
        (inventory["available_qty"] != calculated_available).sum()
    )
)

# Save report
output_file = report_folder / "relationship_checks.txt"

output_file.write_text(
    "\n".join(results),
    encoding="utf-8"
)

print("Relationship and business rule checks completed!")
print("Report saved to:", output_file)
