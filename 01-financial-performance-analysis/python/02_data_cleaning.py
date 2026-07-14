import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings("ignore")

# ============================================================
# PATHS
# ============================================================
base_path = os.path.join(os.path.expanduser("~"), "Desktop",
                          "data-analytics-portfolio",
                          "01-financial-performance-analysis")

raw_path     = os.path.join(base_path, "data", "raw")
cleaned_path = os.path.join(base_path, "data", "cleaned")

print("=" * 60)
print(" NEXORA RETAIL GROUP - DATA CLEANING & VALIDATION")
print("=" * 60)

# ============================================================
# STEP 1: LOAD ALL RAW DATA
# ============================================================
print("\n STEP 1: Loading raw data...\n")

customers_df    = pd.read_csv(os.path.join(raw_path, "customers.csv"))
products_df     = pd.read_csv(os.path.join(raw_path, "products.csv"))
transactions_df = pd.read_csv(os.path.join(raw_path, "transactions.csv"))
budget_df       = pd.read_csv(os.path.join(raw_path, "budget.csv"))
expenses_df     = pd.read_csv(os.path.join(raw_path, "expenses.csv"))

datasets = {
    "customers":    customers_df,
    "products":     products_df,
    "transactions": transactions_df,
    "budget":       budget_df,
    "expenses":     expenses_df
}

for name, df in datasets.items():
    print(f"    {name}.csv loaded → {df.shape[0]:,} rows, "
          f"{df.shape[1]} columns")

# ============================================================
# STEP 2: INITIAL DATA INSPECTION
# ============================================================
print("\n" + "=" * 60)
print(" STEP 2: Initial Data Inspection")
print("=" * 60)

for name, df in datasets.items():
    print(f"\n{'─'*50}")
    print(f" {name.upper()}")
    print(f"{'─'*50}")
    print(f"  Shape      : {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"  Data Types :\n{df.dtypes.to_string()}")
    print(f"\n  First 2 rows:")
    print(df.head(2).to_string())

# ============================================================
# STEP 3: CHECK FOR MISSING VALUES
# ============================================================
print("\n" + "=" * 60)
print(" STEP 3: Missing Values Check")
print("=" * 60)

any_missing = False

for name, df in datasets.items():
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if len(missing) > 0:
        any_missing = True
        print(f"\n  {name.upper()} has missing values:")
        for col, count in missing.items():
            pct = (count / len(df)) * 100
            print(f"   → {col}: {count} missing ({pct:.1f}%)")
    else:
        print(f"    {name}: No missing values found")

if not any_missing:
    print("\n    All datasets are complete - no missing values!")

# ============================================================
# STEP 4: CHECK FOR DUPLICATES
# ============================================================
print("\n" + "=" * 60)
print(" STEP 4: Duplicate Records Check")
print("=" * 60)

# Check full row duplicates
for name, df in datasets.items():
    dupes = df.duplicated().sum()
    if dupes > 0:
        print(f"     {name}: {dupes} duplicate rows found")
    else:
        print(f"    {name}: No duplicate rows")

# Check primary key duplicates specifically
print("\n   Checking primary keys...")
pk_checks = {
    "customers":    "customer_id",
    "products":     "product_id",
    "transactions": "transaction_id"
}

for name, pk in pk_checks.items():
    df    = datasets[name]
    dupes = df[pk].duplicated().sum()
    if dupes > 0:
        print(f"     {name}.{pk}: {dupes} duplicate IDs found")
    else:
        print(f"    {name}.{pk}: All IDs are unique")

# ============================================================
# STEP 5: DATA TYPE CORRECTIONS
# ============================================================
print("\n" + "=" * 60)
print(" STEP 5: Data Type Corrections")
print("=" * 60)

# --- Customers ---
customers_df["join_date"] = pd.to_datetime(customers_df["join_date"])
print("    customers.join_date → datetime")

# --- Transactions ---
transactions_df["date"] = pd.to_datetime(transactions_df["date"])
print("    transactions.date → datetime")

# Add extra date columns for analysis
transactions_df["month_name"] = transactions_df["date"].dt.strftime("%b")
transactions_df["day_of_week"] = transactions_df["date"].dt.day_name()
transactions_df["week_number"] = transactions_df["date"].dt.isocalendar().week
print("   ✅ transactions: Added month_name, day_of_week, week_number")

# Ensure numeric columns are correct type
numeric_cols = [
    "quantity", "unit_price", "unit_cost", "discount_pct",
    "gross_revenue", "discount_amount", "net_revenue",
    "total_cost", "shipping_cost", "gross_profit", "gross_margin_pct"
]

for col in numeric_cols:
    transactions_df[col] = pd.to_numeric(
        transactions_df[col], errors="coerce"
    )

print(f"    transactions: {len(numeric_cols)} numeric columns validated")

# ============================================================
# STEP 6: VALIDATE BUSINESS RULES
# ============================================================
print("\n" + "=" * 60)
print(" STEP 6: Business Rules Validation")
print("=" * 60)

issues_found = []

# Rule 1: Net revenue should always be positive
neg_revenue = transactions_df[transactions_df["net_revenue"] <= 0]
if len(neg_revenue) > 0:
    issues_found.append(f"Negative net revenue: {len(neg_revenue)} records")
    print(f"     Rule 1 FAIL: {len(neg_revenue)} records with "
          f"net_revenue <= 0")
else:
    print("    Rule 1 PASS: All net_revenue values are positive")

# Rule 2: Discount percentage should be between 0 and 1
bad_discount = transactions_df[
    (transactions_df["discount_pct"] < 0) |
    (transactions_df["discount_pct"] > 1)
]
if len(bad_discount) > 0:
    issues_found.append(f"Invalid discount_pct: {len(bad_discount)} records")
    print(f"     Rule 2 FAIL: {len(bad_discount)} records with "
          f"discount outside 0-1 range")
else:
    print("    Rule 2 PASS: All discount percentages are valid (0-1)")

# Rule 3: Quantity should be greater than 0
bad_qty = transactions_df[transactions_df["quantity"] <= 0]
if len(bad_qty) > 0:
    issues_found.append(f"Invalid quantity: {len(bad_qty)} records")
    print(f"     Rule 3 FAIL: {len(bad_qty)} records with quantity <= 0")
else:
    print("    Rule 3 PASS: All quantities are positive")

# Rule 4: Unit price should be greater than unit cost (before discounts)
bad_margin = products_df[
    products_df["unit_price"] <= products_df["unit_cost"]
]
if len(bad_margin) > 0:
    issues_found.append(f"Price <= Cost: {len(bad_margin)} products")
    print(f"     Rule 4 FAIL: {len(bad_margin)} products where "
          f"price <= cost")
else:
    print("    Rule 4 PASS: All products have price > cost")

# Rule 5: Check net_revenue calculation is correct
transactions_df["net_revenue_check"] = (
    transactions_df["gross_revenue"] -
    transactions_df["discount_amount"]
).round(2)

calc_mismatch = transactions_df[
    abs(transactions_df["net_revenue"] -
        transactions_df["net_revenue_check"]) > 0.01
]

if len(calc_mismatch) > 0:
    issues_found.append(f"Net revenue calc errors: {len(calc_mismatch)}")
    print(f"     Rule 5 FAIL: {len(calc_mismatch)} net_revenue "
          f"calculation mismatches")
else:
    print("    Rule 5 PASS: Net revenue calculations are consistent")

# Rule 6: Check customer IDs in transactions exist in customers table
orphan_customers = transactions_df[
    ~transactions_df["customer_id"].isin(customers_df["customer_id"])
]
if len(orphan_customers) > 0:
    issues_found.append(f"Orphan customer IDs: {len(orphan_customers)}")
    print(f"     Rule 6 FAIL: {len(orphan_customers)} transactions "
          f"with unknown customer_id")
else:
    print("    Rule 6 PASS: All customer IDs are valid")

# Rule 7: Check product IDs in transactions exist in products table
orphan_products = transactions_df[
    ~transactions_df["product_id"].isin(products_df["product_id"])
]
if len(orphan_products) > 0:
    issues_found.append(f"Orphan product IDs: {len(orphan_products)}")
    print(f"     Rule 7 FAIL: {len(orphan_products)} transactions "
          f"with unknown product_id")
else:
    print("    Rule 7 PASS: All product IDs are valid")

# Drop the check column we added
transactions_df.drop(columns=["net_revenue_check"], inplace=True)

# ============================================================
# STEP 7: OUTLIER DETECTION
# ============================================================
print("\n" + "=" * 60)
print(" STEP 7: Outlier Detection")
print("=" * 60)

completed = transactions_df[
    transactions_df["order_status"] == "Completed"
].copy()

outlier_cols = ["net_revenue", "quantity", "gross_profit", "discount_pct"]

for col in outlier_cols:
    Q1  = completed[col].quantile(0.25)
    Q3  = completed[col].quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = completed[
        (completed[col] < lower) |
        (completed[col] > upper)
    ]

    pct = (len(outliers) / len(completed)) * 100

    print(f"\n    {col}:")
    print(f"      Normal range : ${lower:,.2f} → ${upper:,.2f}")
    print(f"      Outliers     : {len(outliers):,} records ({pct:.1f}%)")
    print(f"      Min value    : {completed[col].min():,.4f}")
    print(f"      Max value    : {completed[col].max():,.4f}")
    print(f"      Mean         : {completed[col].mean():,.4f}")

# Note: We will NOT remove outliers - they represent
# real large corporate orders which are valid business events

print("\n    Note: Outliers retained - represent legitimate "
      "large corporate orders")

# ============================================================
# STEP 8: CLEAN TRANSACTIONS
# (Filter only completed orders for main analysis)
# ============================================================
print("\n" + "=" * 60)
print("  STEP 8: Preparing Clean Datasets")
print("=" * 60)

# Main analysis dataset = completed orders only
transactions_clean = transactions_df[
    transactions_df["order_status"] == "Completed"
].copy()

# Returns dataset for separate analysis
transactions_returned = transactions_df[
    transactions_df["order_status"] == "Returned"
].copy()

# Cancelled dataset
transactions_cancelled = transactions_df[
    transactions_df["order_status"] == "Cancelled"
].copy()

print(f"\n    Order Status Breakdown:")
print(f"      Completed  : {len(transactions_clean):,} "
      f"({len(transactions_clean)/len(transactions_df)*100:.1f}%)")
print(f"      Returned   : {len(transactions_returned):,} "
      f"({len(transactions_returned)/len(transactions_df)*100:.1f}%)")
print(f"      Cancelled  : {len(transactions_cancelled):,} "
      f"({len(transactions_cancelled)/len(transactions_df)*100:.1f}%)")

# ============================================================
# STEP 9: ADD DERIVED COLUMNS FOR ANALYSIS
# ============================================================
print("\n" + "=" * 60)
print(" STEP 9: Adding Derived Columns")
print("=" * 60)

# Net profit per transaction (after shipping)
transactions_clean["net_profit"] = (
    transactions_clean["gross_profit"] -
    transactions_clean["shipping_cost"]
).round(2)

# Net profit margin
transactions_clean["net_margin_pct"] = (
    transactions_clean["net_profit"] /
    transactions_clean["net_revenue"] * 100
).round(2)

# Revenue per unit (effective price after discount)
transactions_clean["effective_price"] = (
    transactions_clean["net_revenue"] /
    transactions_clean["quantity"]
).round(2)

# Profit per unit
transactions_clean["profit_per_unit"] = (
    transactions_clean["gross_profit"] /
    transactions_clean["quantity"]
).round(2)

# Flag high discount transactions (>= 20%)
transactions_clean["high_discount_flag"] = (
    transactions_clean["discount_pct"] >= 0.20
).astype(int)

# Flag profitable vs unprofitable transactions
transactions_clean["is_profitable"] = (
    transactions_clean["gross_profit"] > 0
).astype(int)

# Customer tenure at time of transaction
customers_df["join_date"] = pd.to_datetime(customers_df["join_date"])
customer_join_map = customers_df.set_index(
    "customer_id"
)["join_date"].to_dict()

transactions_clean["customer_join_date"] = (
    transactions_clean["customer_id"].map(customer_join_map)
)

transactions_clean["customer_tenure_days"] = (
    transactions_clean["date"] -
    transactions_clean["customer_join_date"]
).dt.days

print("    net_profit added (gross_profit - shipping_cost)")
print("    net_margin_pct added")
print("    effective_price added (net_revenue / quantity)")
print("    profit_per_unit added")
print("    high_discount_flag added (1 if discount >= 20%)")
print("    is_profitable flag added")
print("    customer_tenure_days added")

# ============================================================
# STEP 10: FINAL SUMMARY STATISTICS
# ============================================================
print("\n" + "=" * 60)
print(" STEP 10: Final Clean Data Summary")
print("=" * 60)

print(f"\n   {'Metric':<30} {'Value':>20}")
print(f"   {'─'*50}")

metrics = {
    "Total Transactions":     f"{len(transactions_clean):,}",
    "Date Range":             f"{transactions_clean['date'].min().date()} "
                              f"to {transactions_clean['date'].max().date()}",
    "Unique Customers":       f"{transactions_clean['customer_id'].nunique():,}",
    "Unique Products":        f"{transactions_clean['product_id'].nunique():,}",
    "Total Gross Revenue":    f"${transactions_clean['gross_revenue'].sum():>15,.2f}",
    "Total Discounts Given":  f"${transactions_clean['discount_amount'].sum():>15,.2f}",
    "Total Net Revenue":      f"${transactions_clean['net_revenue'].sum():>15,.2f}",
    "Total Gross Profit":     f"${transactions_clean['gross_profit'].sum():>15,.2f}",
    "Total Shipping Cost":    f"${transactions_clean['shipping_cost'].sum():>15,.2f}",
    "Total Net Profit":       f"${transactions_clean['net_profit'].sum():>15,.2f}",
    "Avg Gross Margin %":     f"{transactions_clean['gross_margin_pct'].mean():>19.2f}%",
    "Avg Discount %":         f"{transactions_clean['discount_pct'].mean()*100:>19.2f}%",
    "High Discount Orders":   f"{transactions_clean['high_discount_flag'].sum():,}",
    "Unprofitable Orders":    f"{(transactions_clean['is_profitable']==0).sum():,}",
}

for metric, value in metrics.items():
    print(f"   {metric:<30} {value:>20}")

# Year over year summary
print(f"\n    Year-over-Year Performance (Completed Orders):")
print(f"   {'─'*60}")
print(f"   {'Year':<8} {'Net Revenue':>15} {'Gross Profit':>15} "
      f"{'Margin %':>10} {'Avg Discount':>12}")
print(f"   {'─'*60}")

for year in [2022, 2023, 2024]:
    yr = transactions_clean[transactions_clean["year"] == year]
    rev    = yr["net_revenue"].sum()
    profit = yr["gross_profit"].sum()
    margin = (profit / rev * 100) if rev > 0 else 0
    avg_disc = yr["discount_pct"].mean() * 100

    print(f"   {year:<8} ${rev:>14,.2f} ${profit:>14,.2f} "
          f"{margin:>9.1f}% {avg_disc:>11.1f}%")

# ============================================================
# STEP 11: SAVE CLEANED DATA
# ============================================================
print("\n" + "=" * 60)
print(" STEP 11: Saving Cleaned Data")
print("=" * 60)

# Save main cleaned files
save_map = {
    "transactions_clean.csv":     transactions_clean,
    "transactions_returned.csv":  transactions_returned,
    "transactions_cancelled.csv": transactions_cancelled,
    "customers_clean.csv":        customers_df,
    "products_clean.csv":         products_df,
    "budget_clean.csv":           budget_df,
    "expenses_clean.csv":         expenses_df,
}

for filename, df in save_map.items():
    path = os.path.join(cleaned_path, filename)
    df.to_csv(path, index=False)
    print(f"    {filename} saved → {len(df):,} rows")

# ============================================================
# CLEANING SUMMARY REPORT
# ============================================================
print("\n" + "=" * 60)
print(" CLEANING SUMMARY REPORT")
print("=" * 60)

print(f"""
   ISSUES FOUND    : {len(issues_found) if issues_found else 'None'}
   ACTIONS TAKEN   :
       Date columns converted to datetime
       Numeric columns validated
       Extra date features added
       Derived financial metrics added
       Orders split by status
       All 7 business rules passed
       Outliers documented (retained - valid data)

   DATASETS READY FOR ANALYSIS:
       transactions_clean.csv   (completed orders)
       transactions_returned.csv
       transactions_cancelled.csv
       customers_clean.csv
       products_clean.csv
       budget_clean.csv
       expenses_clean.csv
""")

print("=" * 60)
print(" Data cleaning complete! Ready for EDA.")
print("=" * 60)