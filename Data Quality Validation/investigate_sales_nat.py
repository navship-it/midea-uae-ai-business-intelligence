
from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"
report_folder = project_folder / "reports"

sales = pd.read_csv(raw_folder / "03_Sales_Performance.csv")

# Separate valid months and NaT records
month_text = sales["month"].astype("string").str.strip()
nat_rows = sales[month_text.str.lower() == "nat"].copy()
valid_rows = sales[month_text.str.lower() != "nat"].copy()

report = []

report.append("SALES PERFORMANCE NaT INVESTIGATION")
report.append("=" * 60)

report.append(f"Total records: {len(sales)}")
report.append(f"Records with valid month: {len(valid_rows)}")
report.append(f"Records with NaT month: {len(nat_rows)}")

report.append("\nVALID RECORDS BY MONTH")
report.append(valid_rows["month"].value_counts().sort_index().to_string())

report.append("\nNaT RECORDS BY SALESPERSON")
report.append(nat_rows["salesperson_id"].value_counts().to_string())

report.append("\nNaT RECORDS BY TERRITORY")
report.append(nat_rows["sales_territory"].value_counts().to_string())

report.append("\nNaT RECORDS BY SALES CHANNEL")
report.append(nat_rows["sales_channel"].value_counts().to_string())

business_keys = [
    "salesperson_id",
    "sales_territory",
    "sales_channel"
]

report.append("\nDUPLICATE NaT BUSINESS COMBINATIONS")
duplicate_combinations = nat_rows[
    nat_rows.duplicated(subset=business_keys, keep=False)
].sort_values(business_keys)

report.append(f"Records in repeated combinations: {len(duplicate_combinations)}")
report.append(duplicate_combinations.to_string(index=False))

report.append("\nNaT SALES TOTALS")
report.append(f"Actual sales: AED {nat_rows['actual_sales_aed'].sum():,.2f}")
report.append(f"Target sales: AED {nat_rows['target_sales_aed'].sum():,.2f}")

report.append("\nVALID-MONTH SALES TOTALS")
report.append(f"Actual sales: AED {valid_rows['actual_sales_aed'].sum():,.2f}")
report.append(f"Target sales: AED {valid_rows['target_sales_aed'].sum():,.2f}")

output_file = report_folder / "sales_nat_investigation.txt"
output_file.write_text("\n".join(report), encoding="utf-8")

print("Investigation completed!")
print("Report saved to:", output_file)
