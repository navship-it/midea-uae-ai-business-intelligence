
from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"
report_folder = project_folder / "reports"

sales = pd.read_csv(raw_folder / "03_Sales_Performance.csv")

sales["month"] = sales["month"].astype("string").str.strip()

nat_rows = sales[sales["month"].str.lower() == "nat"].copy()
monthly_rows = sales[sales["month"].str.lower() != "nat"].copy()

keys = [
    "salesperson_id",
    "sales_territory",
    "sales_channel"
]

# Add up monthly sales for each business combination
monthly_totals = (
    monthly_rows.groupby(keys)
    .agg(
        monthly_actual_sales=("actual_sales_aed", "sum"),
        monthly_target_sales=("target_sales_aed", "sum"),
        number_of_monthly_records=("month", "count")
    )
    .reset_index()
)

# Compare the NaT records with the monthly totals
comparison = nat_rows.merge(
    monthly_totals,
    on=keys,
    how="left"
)

comparison["actual_difference"] = (
    comparison["actual_sales_aed"] -
    comparison["monthly_actual_sales"]
)

comparison["target_difference"] = (
    comparison["target_sales_aed"] -
    comparison["monthly_target_sales"]
)

matched = comparison["monthly_actual_sales"].notna()

report = [
    "NaT VS MONTHLY SALES COMPARISON",
    "=" * 60,
    f"NaT records: {len(nat_rows)}",
    f"NaT records with matching monthly combinations: {matched.sum()}",
    f"NaT records without matching monthly combinations: {(~matched).sum()}",
    "",
    "FIRST 20 MATCHED COMPARISONS",
    comparison[matched][
        keys + [
            "actual_sales_aed",
            "monthly_actual_sales",
            "actual_difference",
            "target_sales_aed",
            "monthly_target_sales",
            "target_difference",
            "number_of_monthly_records"
        ]
    ].head(20).to_string(index=False),
    "",
    "COMPARISON SUMMARY",
    f"Average absolute actual sales difference: "
    f"{comparison.loc[matched, 'actual_difference'].abs().mean():,.2f}",
    f"Average absolute target sales difference: "
    f"{comparison.loc[matched, 'target_difference'].abs().mean():,.2f}"
]

output_file = report_folder / "nat_sales_comparison.txt"
output_file.write_text("\n".join(report), encoding="utf-8")

print("Comparison completed!")
print("Report saved to:", output_file)
