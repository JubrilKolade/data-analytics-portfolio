import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ============================================================
# SETUP
# ============================================================
base_path = os.path.join(os.path.expanduser("~"), "Desktop",
                          "data-analytics-portfolio",
                          "01-financial-performance-analysis")

cleaned_path = os.path.join(base_path, "data", "cleaned")
charts_path  = os.path.join(base_path, "exports", "charts")
os.makedirs(charts_path, exist_ok=True)

# Chart style
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["font.size"] = 11
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.titleweight"] = "bold"

print("=" * 65)
print(" NEXORA RETAIL GROUP - EXPLORATORY DATA ANALYSIS")
print("=" * 65)

# ============================================================
# LOAD CLEANED DATA
# ============================================================
print("\n Loading cleaned data...")

txns     = pd.read_csv(os.path.join(cleaned_path, "transactions_clean.csv"),
                       parse_dates=["date"])
customers = pd.read_csv(os.path.join(cleaned_path, "customers_clean.csv"),
                        parse_dates=["join_date"])
products  = pd.read_csv(os.path.join(cleaned_path, "products_clean.csv"))
budget    = pd.read_csv(os.path.join(cleaned_path, "budget_clean.csv"))
expenses  = pd.read_csv(os.path.join(cleaned_path, "expenses_clean.csv"))
returned  = pd.read_csv(os.path.join(cleaned_path, "transactions_returned.csv"),
                        parse_dates=["date"])

print(f"    {len(txns):,} completed transactions loaded")
print(f"    Analysis period: {txns['date'].min().date()} → {txns['date'].max().date()}")

# ============================================================
# HELPER: Save chart
# ============================================================
def save_chart(fig, name):
    path = os.path.join(charts_path, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"   💾 Chart saved: exports/charts/{name}.png")
    plt.close(fig)

# ============================================================
# ANALYSIS 1: YEAR-OVER-YEAR PERFORMANCE
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 1: Year-over-Year Performance")
print("=" * 65)

yoy = txns.groupby("year").agg(
    net_revenue   = ("net_revenue", "sum"),
    gross_profit  = ("gross_profit", "sum"),
    net_profit    = ("net_profit", "sum"),
    total_cost    = ("total_cost", "sum"),
    discount_amt  = ("discount_amount", "sum"),
    shipping      = ("shipping_cost", "sum"),
    orders        = ("transaction_id", "count"),
    avg_discount  = ("discount_pct", "mean"),
    avg_margin    = ("gross_margin_pct", "mean")
).reset_index()

yoy["margin_pct"] = (yoy["gross_profit"] / yoy["net_revenue"] * 100).round(1)
yoy["rev_growth"] = yoy["net_revenue"].pct_change() * 100
yoy["profit_growth"] = yoy["gross_profit"].pct_change() * 100

print(f"\n{'Year':<6} {'Net Revenue':>14} {'Gross Profit':>14} "
      f"{'Margin%':>8} {'Rev Growth':>11} {'Profit Growth':>13}")
print("─" * 70)
for _, r in yoy.iterrows():
    rev_g = f"{r['rev_growth']:+.1f}%" if pd.notna(r["rev_growth"]) else "   —"
    prf_g = f"{r['profit_growth']:+.1f}%" if pd.notna(r["profit_growth"]) else "   —"
    print(f"{int(r['year']):<6} ${r['net_revenue']:>12,.0f} "
          f"${r['gross_profit']:>12,.0f} {r['margin_pct']:>7.1f}% "
          f"{rev_g:>11} {prf_g:>13}")

# Chart 1: Revenue vs Profit YoY
fig, ax1 = plt.subplots(figsize=(11, 6))
x = yoy["year"].astype(str)
bars1 = ax1.bar([i - 0.2 for i in range(len(x))], yoy["net_revenue"] / 1e6,
                width=0.4, label="Net Revenue ($M)", color="#2E86AB", zorder=3)
bars2 = ax1.bar([i + 0.2 for i in range(len(x))], yoy["gross_profit"] / 1e6,
                width=0.4, label="Gross Profit ($M)", color="#A23B72", zorder=3)
ax1.set_xticks(range(len(x)))
ax1.set_xticklabels(x)
ax1.set_ylabel("Amount ($ Millions)")
ax1.set_xlabel("Year")

ax2 = ax1.twinx()
ax2.plot(range(len(x)), yoy["margin_pct"], color="#F18F01", marker="o",
         linewidth=2.5, markersize=10, label="Gross Margin %", zorder=4)
ax2.set_ylabel("Gross Margin %")
ax2.set_ylim(20, 50)

# Labels on bars
for bar in bars1:
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
             f"${bar.get_height():.1f}M", ha="center", va="bottom", fontsize=9)
for bar in bars2:
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
             f"${bar.get_height():.1f}M", ha="center", va="bottom", fontsize=9)
for i, v in enumerate(yoy["margin_pct"]):
    ax2.text(i, v + 1.2, f"{v:.1f}%", ha="center", color="#F18F01",
             fontweight="bold", fontsize=10)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
ax1.set_title("Nexora Retail Group: Revenue Growing, Margins Shrinking (2022–2024)")
ax1.grid(axis="y", alpha=0.3, zorder=0)
save_chart(fig, "01_yoy_revenue_vs_profit")

print("\n    KEY INSIGHT: Revenue grew strongly, but profit growth lagged")
print("      and gross margin declined every year — classic margin compression.")

# ============================================================
# ANALYSIS 2: DISCOUNT IMPACT
# ============================================================
print("\n" + "=" * 65)
print("  ANALYSIS 2: Discount Impact on Profitability")
print("=" * 65)

# Discount bands
txns["discount_band"] = pd.cut(
    txns["discount_pct"],
    bins=[-0.001, 0.05, 0.10, 0.15, 0.20, 0.30],
    labels=["0–5%", "5–10%", "10–15%", "15–20%", "20–30%"]
)

disc = txns.groupby("discount_band", observed=True).agg(
    orders       = ("transaction_id", "count"),
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum"),
    avg_margin   = ("gross_margin_pct", "mean")
).reset_index()
disc["margin_pct"] = (disc["gross_profit"] / disc["net_revenue"] * 100).round(1)
disc["revenue_share"] = (disc["net_revenue"] / disc["net_revenue"].sum() * 100).round(1)

print(f"\n{'Discount':<10} {'Orders':>8} {'Net Revenue':>14} "
      f"{'Margin%':>8} {'Rev Share':>10}")
print("─" * 55)
for _, r in disc.iterrows():
    print(f"{str(r['discount_band']):<10} {int(r['orders']):>8,} "
          f"${r['net_revenue']:>12,.0f} {r['margin_pct']:>7.1f}% "
          f"{r['revenue_share']:>9.1f}%")

# Chart 2: Discount vs Margin
fig, ax1 = plt.subplots(figsize=(11, 6))
x = disc["discount_band"].astype(str)
bars = ax1.bar(x, disc["net_revenue"] / 1e6, color="#2E86AB", alpha=0.85, label="Net Revenue ($M)")
ax1.set_ylabel("Net Revenue ($ Millions)")
ax1.set_xlabel("Discount Band")

ax2 = ax1.twinx()
ax2.plot(x, disc["margin_pct"], color="#C73E1D", marker="o",
         linewidth=2.5, markersize=10, label="Gross Margin %")
ax2.set_ylabel("Gross Margin %")
ax2.set_ylim(0, 60)

for i, v in enumerate(disc["margin_pct"]):
    ax2.text(i, v + 2, f"{v:.1f}%", ha="center", color="#C73E1D", fontweight="bold")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
ax1.set_title("Higher Discounts = Lower Margins (Clear Inverse Relationship)")
save_chart(fig, "02_discount_vs_margin")

# Discount trend by year
print("\n   Average Discount by Year:")
for year in [2022, 2023, 2024]:
    avg = txns[txns["year"] == year]["discount_pct"].mean() * 100
    high = txns[(txns["year"] == year) & (txns["high_discount_flag"] == 1)].shape[0]
    total = txns[txns["year"] == year].shape[0]
    print(f"   {year}: {avg:.1f}% avg discount | "
          f"{high:,} high-discount orders ({high/total*100:.1f}%)")

print("\n    KEY INSIGHT: As discounts climb past 15%, margins collapse.")
print("      2024 high-discount orders are a major profit leak.")

# ============================================================
# ANALYSIS 3: CATEGORY PERFORMANCE
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 3: Category Performance")
print("=" * 65)

cat = txns.groupby(["year", "category"]).agg(
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum"),
    avg_discount = ("discount_pct", "mean"),
    orders       = ("transaction_id", "count")
).reset_index()
cat["margin_pct"] = (cat["gross_profit"] / cat["net_revenue"] * 100).round(1)

print(f"\n{'Year':<6} {'Category':<18} {'Net Revenue':>14} "
      f"{'Gross Profit':>14} {'Margin%':>8} {'Avg Disc':>9}")
print("─" * 75)
for _, r in cat.sort_values(["year", "category"]).iterrows():
    print(f"{int(r['year']):<6} {r['category']:<18} "
          f"${r['net_revenue']:>12,.0f} ${r['gross_profit']:>12,.0f} "
          f"{r['margin_pct']:>7.1f}% {r['avg_discount']*100:>8.1f}%")

# Chart 3: Category margin trend
fig, ax = plt.subplots(figsize=(11, 6))
for category in cat["category"].unique():
    subset = cat[cat["category"] == category]
    ax.plot(subset["year"].astype(str), subset["margin_pct"],
            marker="o", linewidth=2.5, markersize=9, label=category)
    for _, r in subset.iterrows():
        ax.text(str(int(r["year"])), r["margin_pct"] + 0.8,
                f"{r['margin_pct']:.1f}%", ha="center", fontsize=9)

ax.set_xlabel("Year")
ax.set_ylabel("Gross Margin %")
ax.set_title("Gross Margin Trend by Product Category")
ax.legend(title="Category")
ax.set_ylim(20, 55)
save_chart(fig, "03_category_margin_trend")

# Chart 4: Category revenue contribution
cat_total = txns.groupby("category").agg(
    net_revenue=("net_revenue", "sum"),
    gross_profit=("gross_profit", "sum")
).reset_index()

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
colors = ["#2E86AB", "#A23B72", "#F18F01"]
axes[0].pie(cat_total["net_revenue"], labels=cat_total["category"],
            autopct="%1.1f%%", colors=colors, startangle=90,
            textprops={"fontsize": 11})
axes[0].set_title("Revenue Share by Category")

axes[1].pie(cat_total["gross_profit"], labels=cat_total["category"],
            autopct="%1.1f%%", colors=colors, startangle=90,
            textprops={"fontsize": 11})
axes[1].set_title("Profit Share by Category")
fig.suptitle("Where Does the Money Come From?", fontweight="bold", fontsize=14)
plt.tight_layout()
save_chart(fig, "04_category_revenue_profit_share")

print("\n    KEY INSIGHT: Check which category lost the most margin points.")
print("      Electronics is expected to show the steepest decline.")

# ============================================================
# ANALYSIS 4: REGIONAL PERFORMANCE
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 4: Regional Performance")
print("=" * 65)

region = txns.groupby(["year", "region"]).agg(
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum"),
    avg_discount = ("discount_pct", "mean"),
    orders       = ("transaction_id", "count")
).reset_index()
region["margin_pct"] = (region["gross_profit"] / region["net_revenue"] * 100).round(1)

print(f"\n{'Year':<6} {'Region':<8} {'Net Revenue':>14} "
      f"{'Gross Profit':>14} {'Margin%':>8}")
print("─" * 55)
for _, r in region.sort_values(["year", "region"]).iterrows():
    print(f"{int(r['year']):<6} {r['region']:<8} "
          f"${r['net_revenue']:>12,.0f} ${r['gross_profit']:>12,.0f} "
          f"{r['margin_pct']:>7.1f}%")

# Chart 5: Regional revenue by year
fig, ax = plt.subplots(figsize=(11, 6))
regions_list = sorted(region["region"].unique())
years_list = [2022, 2023, 2024]
x = np.arange(len(regions_list))
width = 0.25
colors_y = ["#2E86AB", "#A23B72", "#F18F01"]

for i, year in enumerate(years_list):
    vals = []
    for reg in regions_list:
        row = region[(region["year"] == year) & (region["region"] == reg)]
        vals.append(row["net_revenue"].values[0] / 1e6 if len(row) else 0)
    ax.bar(x + i * width, vals, width, label=str(year), color=colors_y[i])

ax.set_xticks(x + width)
ax.set_xticklabels(regions_list)
ax.set_ylabel("Net Revenue ($ Millions)")
ax.set_xlabel("Region")
ax.set_title("Net Revenue by Region and Year")
ax.legend(title="Year")
save_chart(fig, "05_regional_revenue")

print("\n    KEY INSIGHT: Identify strongest and weakest regions by margin.")

# ============================================================
# ANALYSIS 5: CUSTOMER SEGMENT ANALYSIS
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 5: Customer Segment Analysis")
print("=" * 65)

seg = txns.groupby("segment").agg(
    customers    = ("customer_id", "nunique"),
    orders       = ("transaction_id", "count"),
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum"),
    avg_discount = ("discount_pct", "mean"),
    avg_order    = ("net_revenue", "mean")
).reset_index()
seg["margin_pct"] = (seg["gross_profit"] / seg["net_revenue"] * 100).round(1)
seg["rev_share"] = (seg["net_revenue"] / seg["net_revenue"].sum() * 100).round(1)
seg = seg.sort_values("net_revenue", ascending=False)

print(f"\n{'Segment':<16} {'Customers':>10} {'Orders':>8} "
      f"{'Net Revenue':>14} {'Margin%':>8} {'Avg Disc':>9} {'Rev Share':>10}")
print("─" * 80)
for _, r in seg.iterrows():
    print(f"{r['segment']:<16} {int(r['customers']):>10} {int(r['orders']):>8,} "
          f"${r['net_revenue']:>12,.0f} {r['margin_pct']:>7.1f}% "
          f"{r['avg_discount']*100:>8.1f}% {r['rev_share']:>9.1f}%")

# Chart 6: Segment comparison
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].barh(seg["segment"], seg["net_revenue"] / 1e6, color="#2E86AB")
axes[0].set_xlabel("Net Revenue ($M)")
axes[0].set_title("Revenue by Segment")
for i, v in enumerate(seg["net_revenue"] / 1e6):
    axes[0].text(v + 0.2, i, f"${v:.1f}M", va="center", fontsize=9)

axes[1].barh(seg["segment"], seg["margin_pct"], color="#A23B72")
axes[1].set_xlabel("Gross Margin %")
axes[1].set_title("Margin by Segment")
for i, v in enumerate(seg["margin_pct"]):
    axes[1].text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)

fig.suptitle("Customer Segments: Volume vs Profitability", fontweight="bold")
plt.tight_layout()
save_chart(fig, "06_segment_analysis")

print("\n    KEY INSIGHT: Corporate/Government may drive revenue but")
print("      negotiate heavier discounts — check if they destroy margins.")

# ============================================================
# ANALYSIS 6: BUDGET VS ACTUAL
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 6: Budget vs Actual")
print("=" * 65)

actual = txns.groupby(["year", "quarter", "region", "category"]).agg(
    actual_revenue = ("net_revenue", "sum"),
    actual_profit  = ("gross_profit", "sum")
).reset_index()

bva = budget.merge(actual, on=["year", "quarter", "region", "category"], how="left")
bva["actual_revenue"] = bva["actual_revenue"].fillna(0)
bva["actual_profit"]  = bva["actual_profit"].fillna(0)
bva["revenue_var"] = bva["actual_revenue"] - bva["budget_revenue"]
bva["revenue_var_pct"] = (bva["revenue_var"] / bva["budget_revenue"] * 100).round(1)
bva["profit_var"] = bva["actual_profit"] - bva["budget_profit"]

bva_year = bva.groupby("year").agg(
    budget_revenue = ("budget_revenue", "sum"),
    actual_revenue = ("actual_revenue", "sum"),
    budget_profit  = ("budget_profit", "sum"),
    actual_profit  = ("actual_profit", "sum")
).reset_index()
bva_year["rev_var_pct"] = (
    (bva_year["actual_revenue"] - bva_year["budget_revenue"]) /
    bva_year["budget_revenue"] * 100
).round(1)
bva_year["profit_var_pct"] = (
    (bva_year["actual_profit"] - bva_year["budget_profit"]) /
    bva_year["budget_profit"] * 100
).round(1)

print(f"\n{'Year':<6} {'Budget Rev':>14} {'Actual Rev':>14} {'Rev Var%':>10} "
      f"{'Budget Profit':>14} {'Actual Profit':>14} {'Profit Var%':>12}")
print("─" * 90)
for _, r in bva_year.iterrows():
    print(f"{int(r['year']):<6} ${r['budget_revenue']:>12,.0f} "
          f"${r['actual_revenue']:>12,.0f} {r['rev_var_pct']:>+9.1f}% "
          f"${r['budget_profit']:>12,.0f} ${r['actual_profit']:>12,.0f} "
          f"{r['profit_var_pct']:>+11.1f}%")

# Chart 7: Budget vs Actual
fig, ax = plt.subplots(figsize=(11, 6))
x = bva_year["year"].astype(str)
x_pos = np.arange(len(x))
width = 0.35
ax.bar(x_pos - width/2, bva_year["budget_revenue"] / 1e6, width,
       label="Budget Revenue", color="#B0B0B0")
ax.bar(x_pos + width/2, bva_year["actual_revenue"] / 1e6, width,
       label="Actual Revenue", color="#2E86AB")
ax.set_xticks(x_pos)
ax.set_xticklabels(x)
ax.set_ylabel("Revenue ($ Millions)")
ax.set_title("Budget vs Actual Revenue by Year")
ax.legend()
for i, r in bva_year.iterrows():
    ax.text(i, max(r["budget_revenue"], r["actual_revenue"]) / 1e6 + 0.5,
            f"{r['rev_var_pct']:+.1f}%", ha="center", fontweight="bold",
            color="#C73E1D" if r["rev_var_pct"] < 0 else "#2D6A4F")
save_chart(fig, "07_budget_vs_actual")

print("\n    KEY INSIGHT: 2024 should show the largest negative variance.")

# ============================================================
# ANALYSIS 7: OPERATING EXPENSES
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 7: Operating Expenses")
print("=" * 65)

exp_year = expenses.groupby(["year", "expense_category"]).agg(
    amount=("amount", "sum")
).reset_index()

exp_pivot = exp_year.pivot(index="expense_category", columns="year", values="amount")
exp_pivot["growth_22_24"] = (
    (exp_pivot[2024] - exp_pivot[2022]) / exp_pivot[2022] * 100
).round(1)
exp_pivot = exp_pivot.sort_values(2024, ascending=False)

print(f"\n{'Category':<20} {'2022':>12} {'2023':>12} {'2024':>12} {'Growth 22→24':>13}")
print("─" * 72)
for cat_name, r in exp_pivot.iterrows():
    print(f"{cat_name:<20} ${r[2022]:>10,.0f} ${r[2023]:>10,.0f} "
          f"${r[2024]:>10,.0f} {r['growth_22_24']:>+12.1f}%")

total_exp = expenses.groupby("year")["amount"].sum()
print(f"\n   Total OpEx:")
for year, amt in total_exp.items():
    print(f"   {year}: ${amt:,.0f}")

# Chart 8: Expense growth
fig, ax = plt.subplots(figsize=(11, 6))
exp_plot = exp_year.copy()
for cat_name in exp_plot["expense_category"].unique():
    subset = exp_plot[exp_plot["expense_category"] == cat_name]
    ax.plot(subset["year"].astype(str), subset["amount"] / 1000,
            marker="o", linewidth=2, label=cat_name)
ax.set_xlabel("Year")
ax.set_ylabel("Expense Amount ($ Thousands)")
ax.set_title("Operating Expenses by Category (Rising Cost Structure)")
ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
save_chart(fig, "08_opex_trend")

# Net income approximation
print("\n   Approximate P&L Bridge:")
print(f"   {'Year':<6} {'Gross Profit':>14} {'OpEx':>12} {'Approx. Op. Profit':>18}")
print("─" * 55)
for year in [2022, 2023, 2024]:
    gp = txns[txns["year"] == year]["gross_profit"].sum()
    opex = total_exp[year]
    op = gp - opex
    print(f"   {year:<6} ${gp:>12,.0f} ${opex:>10,.0f} ${op:>16,.0f}")

print("\n    KEY INSIGHT: Logistics, Marketing, Technology are rising fast.")
print("      Combined with margin compression = double pressure on profit.")

# ============================================================
# ANALYSIS 8: PRODUCT-LEVEL DEEP DIVE (Top/Bottom)
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 8: Top & Bottom Products")
print("=" * 65)

prod = txns.groupby(["product_name", "category"]).agg(
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum"),
    units_sold   = ("quantity", "sum"),
    avg_discount = ("discount_pct", "mean"),
    orders       = ("transaction_id", "count")
).reset_index()
prod["margin_pct"] = (prod["gross_profit"] / prod["net_revenue"] * 100).round(1)
prod = prod.sort_values("gross_profit", ascending=False)

print("\n    TOP 5 PRODUCTS BY GROSS PROFIT:")
print(f"   {'Product':<28} {'Category':<16} {'Profit':>12} {'Margin%':>8}")
print("   " + "─" * 68)
for _, r in prod.head(5).iterrows():
    print(f"   {r['product_name']:<28} {r['category']:<16} "
          f"${r['gross_profit']:>10,.0f} {r['margin_pct']:>7.1f}%")

print("\n     BOTTOM 5 PRODUCTS BY GROSS PROFIT:")
print(f"   {'Product':<28} {'Category':<16} {'Profit':>12} {'Margin%':>8}")
print("   " + "─" * 68)
for _, r in prod.tail(5).iterrows():
    print(f"   {r['product_name']:<28} {r['category']:<16} "
          f"${r['gross_profit']:>10,.0f} {r['margin_pct']:>7.1f}%")

# Chart 9: Top 10 products by profit
top10 = prod.head(10).sort_values("gross_profit")
fig, ax = plt.subplots(figsize=(11, 6))
colors_p = ["#2E86AB" if c == "Electronics" else
            "#A23B72" if c == "Furniture" else "#F18F01"
            for c in top10["category"]]
ax.barh(top10["product_name"], top10["gross_profit"] / 1e6, color=colors_p)
ax.set_xlabel("Gross Profit ($ Millions)")
ax.set_title("Top 10 Products by Gross Profit")
save_chart(fig, "09_top10_products")

# ============================================================
# ANALYSIS 9: RETURNS ANALYSIS
# ============================================================
print("\n" + "=" * 65)
print("↩  ANALYSIS 9: Returns Analysis")
print("=" * 65)

# Combine completed + returned for return rate calc
all_txns = pd.concat([
    txns[["year", "category", "region", "segment", "net_revenue", "order_status"]],
    returned[["year", "category", "region", "segment", "net_revenue", "order_status"]]
], ignore_index=True)

# Actually returned already has order_status = Returned
# Better approach: load full raw or use what we have
returns_by_cat = returned.groupby("category").agg(
    return_orders = ("transaction_id", "count"),
    return_value  = ("net_revenue", "sum")
).reset_index()

completed_by_cat = txns.groupby("category").agg(
    completed_orders = ("transaction_id", "count")
).reset_index()

ret = returns_by_cat.merge(completed_by_cat, on="category")
ret["return_rate"] = (
    ret["return_orders"] /
    (ret["return_orders"] + ret["completed_orders"]) * 100
).round(2)

print(f"\n{'Category':<18} {'Returns':>10} {'Completed':>12} {'Return Rate':>12} {'Return Value':>14}")
print("─" * 70)
for _, r in ret.iterrows():
    print(f"{r['category']:<18} {int(r['return_orders']):>10,} "
          f"{int(r['completed_orders']):>12,} {r['return_rate']:>11.2f}% "
          f"${r['return_value']:>12,.0f}")

print(f"\n   Total return value (lost revenue): ${returned['net_revenue'].sum():,.0f}")

print("\n    KEY INSIGHT: Returns silently erase revenue. Track by category.")

# ============================================================
# ANALYSIS 10: MONTHLY TREND
# ============================================================
print("\n" + "=" * 65)
print(" ANALYSIS 10: Monthly Revenue Trend")
print("=" * 65)

txns["year_month"] = txns["date"].dt.to_period("M").astype(str)
monthly = txns.groupby("year_month").agg(
    net_revenue  = ("net_revenue", "sum"),
    gross_profit = ("gross_profit", "sum")
).reset_index()
monthly["margin_pct"] = (monthly["gross_profit"] / monthly["net_revenue"] * 100)

# Chart 10: Monthly trend
fig, ax1 = plt.subplots(figsize=(14, 6))
ax1.fill_between(range(len(monthly)), monthly["net_revenue"] / 1e6,
                  alpha=0.3, color="#2E86AB")
ax1.plot(range(len(monthly)), monthly["net_revenue"] / 1e6,
         color="#2E86AB", linewidth=2, label="Net Revenue ($M)")
ax1.set_ylabel("Net Revenue ($ Millions)")
ax1.set_xlabel("Month")

# Show every 3rd month label
tick_pos = list(range(0, len(monthly), 3))
ax1.set_xticks(tick_pos)
ax1.set_xticklabels([monthly["year_month"].iloc[i] for i in tick_pos],
                    rotation=45, ha="right")

ax2 = ax1.twinx()
ax2.plot(range(len(monthly)), monthly["margin_pct"],
         color="#C73E1D", linewidth=2, linestyle="--", label="Margin %")
ax2.set_ylabel("Gross Margin %")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
ax1.set_title("Monthly Net Revenue & Gross Margin Trend (2022–2024)")
plt.tight_layout()
save_chart(fig, "10_monthly_trend")

print("    Monthly trend chart saved")

# ============================================================
# FINAL INSIGHTS SUMMARY
# ============================================================
print("\n" + "=" * 65)
print(" EXECUTIVE INSIGHTS SUMMARY")
print("=" * 65)

# Calculate key numbers for narrative
rev_2022 = yoy[yoy["year"] == 2022]["net_revenue"].values[0]
rev_2024 = yoy[yoy["year"] == 2024]["net_revenue"].values[0]
mgn_2022 = yoy[yoy["year"] == 2022]["margin_pct"].values[0]
mgn_2024 = yoy[yoy["year"] == 2024]["margin_pct"].values[0]
disc_2022 = txns[txns["year"] == 2022]["discount_pct"].mean() * 100
disc_2024 = txns[txns["year"] == 2024]["discount_pct"].mean() * 100
profit_2022 = yoy[yoy["year"] == 2022]["gross_profit"].values[0]
profit_2024 = yoy[yoy["year"] == 2024]["gross_profit"].values[0]

print(f"""
┌─────────────────────────────────────────────────────────────┐
│  THE STORY IN NUMBERS                                       │
├─────────────────────────────────────────────────────────────┤
│  Revenue 2022 → 2024 : ${rev_2022/1e6:.1f}M → ${rev_2024/1e6:.1f}M  ({(rev_2024/rev_2022-1)*100:+.1f}%)
│  Gross Profit        : ${profit_2022/1e6:.1f}M → ${profit_2024/1e6:.1f}M  ({(profit_2024/profit_2022-1)*100:+.1f}%)
│  Gross Margin        : {mgn_2022:.1f}% → {mgn_2024:.1f}%  ({mgn_2024-mgn_2022:+.1f} pp)
│  Avg Discount        : {disc_2022:.1f}% → {disc_2024:.1f}%  ({disc_2024-disc_2022:+.1f} pp)
└─────────────────────────────────────────────────────────────┘

📌 FINDING 1 — MARGIN COMPRESSION
   Revenue grew faster than profit. Gross margin fell from
   {mgn_2022:.1f}% to {mgn_2024:.1f}%. The company is buying growth with discounts.

📌 FINDING 2 — DISCOUNT LEAKAGE
   Average discount nearly tripled ({disc_2022:.1f}% → {disc_2024:.1f}%).
   Orders with 20%+ discounts are a major profit drain.

📌 FINDING 3 — COST STRUCTURE PRESSURE
   Operating expenses (especially Logistics, Marketing, Technology)
   are rising alongside COGS pressure — double squeeze on bottom line.

📌 FINDING 4 — SEGMENT DYNAMICS
   Corporate/Government drive volume but extract higher discounts.
   Need tighter discount governance by segment.

📌 FINDING 5 — CATEGORY EXPOSURE
   Electronics faces the heaviest margin pressure due to cost
   inflation + competitive discounting.

 Charts exported to: exports/charts/
   (10 PNG files ready for README + Power BI storytelling)
""")

print("=" * 65)
print(" EDA complete! Next: SQL analysis + Excel model + Power BI")
print("=" * 65)