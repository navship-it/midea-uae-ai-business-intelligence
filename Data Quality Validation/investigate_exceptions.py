
from pathlib import Path
import pandas as pd

# Project folders
project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"
report_folder = project_folder / "reports"

# Load datasets
orders = pd.read_csv(raw_folder / "01_Sales_Orders.csv")
tickets = pd.read_csv(raw_folder / "04_After_Sales_Tickets.csv")
sales = pd.read_csv(raw_folder / "03_Sales_Performance.csv")

report = []

def add_section(title):
    report.append("\n" + "=" * 70)
    report.append(title)
    report.append("=" * 70)

# 1. Duplicate order line IDs
add_section("1. DUPLICATE ORDER LINE IDs")

duplicates = orders[
    orders.duplicated("order_line_id", keep=False)
].sort_values("order_line_id")

report.append(f"Records involved: {len(duplicates)}")
report.append(duplicates.to_string(index=False))

# 2. Delivered orders with missing delivery dates
add_section("2. DELIVERED ORDERS WITH MISSING DELIVERY DATES")

orders["actual_delivery_date"] = pd.to_datetime(
    orders["actual_delivery_date"],
    errors="coerce",
    format="mixed"
)

delivered_missing = orders[
    (orders["order_status"] == "Delivered")
    & (orders["actual_delivery_date"].isna())
]

report.append(f"Records found: {len(delivered_missing)}")
report.append(delivered_missing.to_string(index=False))

# 3. Closed tickets with missing closing dates
add_section("3. CLOSED TICKETS WITH MISSING CLOSING DATES")

tickets["closed_at"] = pd.to_datetime(
    tickets["closed_at"],
    errors="coerce",
    format="mixed"
)

closed_missing = tickets[
    (tickets["ticket_status"] == "Closed")
    & (tickets["closed_at"].isna())
]

report.append(f"Records found: {len(closed_missing)}")
report.append(closed_missing.to_string(index=False))

# 4. Sales performance invalid month values
add_section("4. SALES PERFORMANCE INVALID MONTH VALUES")

invalid_months = sales[
    sales["month"].astype("string").str.strip().str.lower() == "nat"
]

report.append(f"Invalid records: {len(invalid_months)}")
report.append("First 15 affected records:")
report.append(invalid_months.head(15).to_string(index=False))

# Check other month formats
add_section("5. SALES PERFORMANCE MONTH SAMPLES")

report.append("First 15 distinct month values:")
report.append(
    sales["month"].drop_duplicates().head(15).to_string(index=False)
)

# Save report
output_file = report_folder / "exception_investigation.txt"

output_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("Exception investigation completed!")
print("Report saved to:", output_file)
