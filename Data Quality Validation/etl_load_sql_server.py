
from pathlib import Path
import pandas as pd
import pyodbc
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
RAW_FOLDER = PROJECT_FOLDER / "data" / "raw"
CLEANED_FOLDER = PROJECT_FOLDER / "data" / "cleaned"
REPORT_FOLDER = PROJECT_FOLDER / "reports"

CLEANED_FOLDER.mkdir(exist_ok=True)
REPORT_FOLDER.mkdir(exist_ok=True)

# --------------------------------------------------
# 2. SQL SERVER CONNECTION
# --------------------------------------------------

SERVER = "localhost"
DATABASE = "Midea_UAE_BI"
DRIVER = "ODBC Driver 18 for SQL Server"

connection_string = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)

engine = create_engine(
    connection_url,
    fast_executemany=True
)

# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def convert_dates(df, columns):
    for column in columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce",
                format="mixed"
            )


def save_and_load(df, table_name):
    # Save cleaned CSV
    csv_path = CLEANED_FOLDER / f"{table_name}.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    # Load into SQL Server
    df.to_sql(
        name=table_name,
        con=engine,
        schema="dbo",
        if_exists="replace",
        index=False,
        chunksize=500
    )

    print(f"{table_name}: {len(df)} records loaded")

# --------------------------------------------------
# 4. SALES ORDERS
# --------------------------------------------------

print("\nProcessing Sales Orders...")

orders = pd.read_csv(RAW_FOLDER / "01_Sales_Orders.csv")

original_orders_count = len(orders)

# Remove only completely identical duplicate rows
orders = orders.drop_duplicates().copy()

orders["customer_id_missing_flag"] = (
    orders["customer_id"].isna()
)

orders["delivered_missing_date_flag"] = (
    (orders["order_status"] == "Delivered") &
    (orders["actual_delivery_date"].isna())
)

convert_dates(
    orders,
    [
        "order_date",
        "promised_delivery_date",
        "actual_delivery_date"
    ]
)

save_and_load(orders, "Sales_Orders")

# --------------------------------------------------
# 5. INVENTORY
# --------------------------------------------------

print("\nProcessing Inventory...")

inventory = pd.read_csv(
    RAW_FOLDER / "02_Inventory_Snapshot.csv"
)

convert_dates(inventory, ["snapshot_date"])

inventory["inventory_arithmetic_valid"] = (
    inventory["available_qty"] ==
    inventory["on_hand_qty"] - inventory["reserved_qty"]
)

save_and_load(inventory, "Inventory_Snapshot")

# --------------------------------------------------
# 6. SALES PERFORMANCE
# --------------------------------------------------

print("\nProcessing Sales Performance...")

sales = pd.read_csv(
    RAW_FOLDER / "03_Sales_Performance.csv"
)

sales["month"] = pd.to_datetime(
    sales["month"].astype("string").str.strip(),
    format="%b-%y",
    errors="coerce"
)

sales["reporting_period_status"] = (
    sales["month"].notna()
    .map({
        True: "Valid Month",
        False: "Undated"
    })
)

save_and_load(sales, "Sales_Performance")

# --------------------------------------------------
# 7. AFTER-SALES TICKETS
# --------------------------------------------------

print("\nProcessing After-Sales Tickets...")

tickets = pd.read_csv(
    RAW_FOLDER / "04_After_Sales_Tickets.csv"
)

tickets["closed_ticket_missing_date_flag"] = (
    (tickets["ticket_status"] == "Closed") &
    (tickets["closed_at"].isna())
)

convert_dates(
    tickets,
    ["opened_at", "closed_at"]
)

save_and_load(tickets, "After_Sales_Tickets")

# --------------------------------------------------
# 8. PRODUCT MASTER
# --------------------------------------------------

print("\nProcessing Product Master...")

products = pd.read_csv(
    RAW_FOLDER / "05_Product_Master.csv"
)

save_and_load(products, "Product_Master")

# --------------------------------------------------
# 9. GENERATE ETL REPORT
# --------------------------------------------------

report = []

report.append("MIDEA UAE - ETL LOAD SUMMARY")
report.append("=" * 50)

report.append(
    f"Sales Orders - Original rows: {original_orders_count}"
)
report.append(
    f"Sales Orders - Cleaned rows: {len(orders)}"
)
report.append(
    f"Duplicate rows removed: {original_orders_count - len(orders)}"
)

report.append(
    f"Inventory records: {len(inventory)}"
)

report.append(
    f"Sales Performance records: {len(sales)}"
)
report.append(
    f"Undated sales records: "
    f"{(sales['reporting_period_status'] == 'Undated').sum()}"
)

report.append(
    f"After-Sales Tickets records: {len(tickets)}"
)
report.append(
    f"Closed tickets missing closing date: "
    f"{tickets['closed_ticket_missing_date_flag'].sum()}"
)

report.append(
    f"Product Master records: {len(products)}"
)

report.append("\nAll five datasets processed.")

output_file = REPORT_FOLDER / "etl_load_summary.txt"

output_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

engine.dispose()

print("\nETL PROCESS COMPLETED!")
print("Cleaned CSVs saved in:", CLEANED_FOLDER)
print("SQL Server database:", DATABASE)
print("ETL report saved in:", output_file)
