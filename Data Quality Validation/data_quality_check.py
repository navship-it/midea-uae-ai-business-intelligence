
from pathlib import Path
import pandas as pd

# Locate project folders
project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"
report_folder = project_folder / "reports"

report_folder.mkdir(exist_ok=True)

files = [
    "01_Sales_Orders.csv",
    "02_Inventory_Snapshot.csv",
    "03_Sales_Performance.csv",
    "04_After_Sales_Tickets.csv",
    "05_Product_Master.csv"
]

report = []

report.append("=" * 70)
report.append("MIDEA UAE - DETAILED DATA QUALITY REPORT")
report.append("=" * 70)

for filename in files:

    file_path = raw_folder / filename

    report.append("\n" + "=" * 70)
    report.append("DATASET: " + filename)
    report.append("=" * 70)

    if not file_path.exists():
        report.append("ERROR: File not found")
        continue

    df = pd.read_csv(file_path)

    report.append(f"Total rows: {len(df)}")
    report.append(f"Total columns: {len(df.columns)}")

    # Missing values
    report.append("\nMISSING VALUES BY COLUMN:")

    for column in df.columns:
        missing = df[column].isna().sum()
        blanks = (
            df[column]
            .astype("string")
            .str.strip()
            .eq("")
            .sum()
        )

        report.append(
            f"{column}: missing={missing}, blank={blanks}"
        )

    # Exact duplicate records
    duplicates = df.duplicated().sum()

    report.append("\nEXACT DUPLICATE ROWS:")
    report.append(str(duplicates))

    # Literal NaT values
    nat_count = (
        df.astype("string")
        .apply(
            lambda column:
            column.str.strip().str.lower().eq("nat")
        )
        .sum()
        .sum()
    )

    report.append("\nLITERAL NaT VALUES:")
    report.append(str(nat_count))

    # Column data types
    report.append("\nCOLUMN DATA TYPES:")

    for column, dtype in df.dtypes.items():
        report.append(f"{column}: {dtype}")

# Save report
output_file = report_folder / "data_quality_summary.txt"

output_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nData quality inspection completed!")
print("Report saved to:", output_file)
