
from pathlib import Path
import pandas as pd

# Find the main project folder
project_folder = Path(__file__).resolve().parent.parent

# Find the folder containing original CSV files
raw_folder = project_folder / "data" / "raw"

# List of our five assignment datasets
files = [
    "01_Sales_Orders.csv",
    "02_Inventory_Snapshot.csv",
    "03_Sales_Performance.csv",
    "04_After_Sales_Tickets.csv",
    "05_Product_Master.csv"
]

print("=" * 60)
print("MIDEA UAE - DATASET INSPECTION")
print("=" * 60)

for filename in files:
    file_path = raw_folder / filename

    print("\n" + "=" * 60)
    print("DATASET:", filename)
    print("=" * 60)

    if not file_path.exists():
        print("ERROR: File not found:", file_path)
        continue

    # Read the CSV file
    df = pd.read_csv(file_path)

    # Show dataset size
    print("\nRows:", df.shape[0])
    print("Columns:", df.shape[1])

    # Show column names and data types
    print("\nCOLUMN NAMES AND DATA TYPES:")
    print(df.dtypes.to_string())

    # Count missing values
    print("\nMISSING VALUES:")
    print(df.isnull().sum().to_string())

    # Count exact duplicate rows
    print("\nEXACT DUPLICATE ROWS:")
    print(df.duplicated().sum())

    # Display first three records
    print("\nFIRST THREE RECORDS:")
    print(df.head(3).to_string(index=False))

print("\n" + "=" * 60)
print("INSPECTION COMPLETED")
print("=" * 60)
