# 📊 Financial Performance & Profitability Analysis
### Nexora Retail Group | 2022 - 2024

![Status](https://img.shields.io/badge/Status-In%20Progress-yellow)
![Tools](https://img.shields.io/badge/Tools-Python%20|%20SQL%20|%20Excel%20|%20PowerBI-blue)
![Domain](https://img.shields.io/badge/Domain-Finance%20|%20Business-green)

---

## 📌 Business Problem

Nexora Retail Group is a mid-size retail company operating across 
4 regions in the United States (North, South, East, West).

Despite recording **18% revenue growth** over 3 years (2022–2024),
the company's **net profit has declined by 7%**.

The CFO has commissioned this analysis to answer 3 critical questions:

> 1. Where exactly is profitability breaking down?
> 2. Which products, regions, and customer segments are most affected?
> 3. What concrete actions can restore profit margins?

---

## 🏢 About the Dataset

This is a **realistic simulated dataset** built with Python to mirror 
real-world financial data patterns.

| Table | Rows | Description |
|-------|------|-------------|
| `customers.csv` | 500 | Customer profiles, segments, regions |
| `products.csv` | 30 | Product catalog with costs and prices |
| `transactions.csv` | ~12,800 | 3 years of sales transactions |
| `budget.csv` | 192 | Quarterly revenue and profit targets |
| `expenses.csv` | 1,152 | Monthly operating expenses by region |

### Key Business Patterns Embedded in Data:
- 📈 Revenue grows each year (demand increasing)
- 📉 Costs grow **faster** than revenue (margins shrinking)
- 🏷️ Discounts increase year over year (hurting net revenue)
- ⚡ Electronics category faces the most margin pressure
- 🎯 2024 actuals consistently miss budget targets

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|------|---------|
| **Python** | Data generation, cleaning, EDA, visualizations |
| **SQL (SQLite)** | Data querying, KPI calculations, business logic |
| **Excel** | Financial modeling, pivot tables, variance analysis |
| **Power BI** | Interactive executive dashboard |

---

## 📁 Project Structure

01-financial-performance-analysis/
│
├── 📁 data/
│ ├── 📁 raw/ # Original generated datasets
│ │ ├── customers.csv
│ │ ├── products.csv
│ │ ├── transactions.csv
│ │ ├── budget.csv
│ │ └── expenses.csv
│ │
│ └── 📁 cleaned/ # Cleaned & transformed data
│
├── 📁 python/
│ ├── 01_generate_dataset.py # Dataset generation script
│ ├── 02_data_cleaning.py # Data cleaning & validation
│ └── 03_eda_analysis.py # Exploratory data analysis
│
├── 📁 sql/
│ ├── 01_create_database.sql # Schema creation
│ ├── 02_kpi_queries.sql # Core KPI calculations
│ ├── 03_profitability.sql # Profitability deep dive
│ └── 04_advanced_queries.sql # Window functions & CTEs
│
├── 📁 excel/
│ └── nexora_financial_model.xlsx # Financial model & pivot tables
│
├── 📁 powerbi/
│ └── nexora_dashboard.pbix # Interactive dashboard
│
├── 📁 exports/
│ ├── 📁 charts/ # Python generated charts
│ └── 📁 reports/ # Final report exports
│
├── 📁 documentation/
│ └── data_dictionary.md # Column definitions
│
└── README.md # You are here


---

## 🔍 Analysis Workflow

Step 1: Data Generation → Python (01_generate_dataset.py)
Step 2: Data Cleaning → Python (02_data_cleaning.py)
Step 3: Exploratory Analysis → Python (03_eda_analysis.py)
Step 4: SQL Analysis → SQLite (kpi_queries.sql)
Step 5: Financial Model → Excel
Step 6: Dashboard → Power BI
Step 7: Insights & Report → Documentation


---

PS C:\Users\jubri\Desktop\data-analytics-portfolio\01-financial-performance-analysis\python> python 03_eda_analysis.py
=================================================================
 NEXORA RETAIL GROUP - EXPLORATORY DATA ANALYSIS
=================================================================

 Loading cleaned data...
    11,210 completed transactions loaded
    Analysis period: 2022-01-01 → 2024-12-31

=================================================================
 ANALYSIS 1: Year-over-Year Performance
=================================================================

Year      Net Revenue   Gross Profit  Margin%  Rev Growth Profit Growth
──────────────────────────────────────────────────────────────────────
2022   $  18,249,943 $   6,552,451    35.9%           —             —
2023   $  23,204,504 $   7,812,219    33.7%      +27.1%        +19.2%
2024   $  29,315,367 $   8,762,231    29.9%      +26.3%        +12.2%
   💾 Chart saved: exports/charts/01_yoy_revenue_vs_profit.png

    KEY INSIGHT: Revenue grew strongly, but profit growth lagged
      and gross margin declined every year — classic margin compression.

=================================================================
  ANALYSIS 2: Discount Impact on Profitability
=================================================================

Discount     Orders    Net Revenue  Margin%  Rev Share
───────────────────────────────────────────────────────
0–5%          2,972 $  18,484,082    38.7%      26.1%
5–10%         2,919 $  17,105,629    36.6%      24.2%
10–15%        2,004 $  12,410,288    32.4%      17.5%
15–20%        1,399 $   9,326,395    29.4%      13.2%
20–30%        1,916 $  13,443,420    22.0%      19.0%
   💾 Chart saved: exports/charts/02_discount_vs_margin.png

   Average Discount by Year:
   2022: 5.8% avg discount | 0 high-discount orders (0.0%)
   2023: 10.4% avg discount | 297 high-discount orders (8.1%)
   2024: 15.7% avg discount | 1,629 high-discount orders (36.5%)

    KEY INSIGHT: As discounts climb past 15%, margins collapse.
      2024 high-discount orders are a major profit leak.

=================================================================
 ANALYSIS 3: Category Performance
=================================================================

Year   Category              Net Revenue   Gross Profit  Margin%  Avg Disc
───────────────────────────────────────────────────────────────────────────
2022   Electronics        $   7,341,264 $   1,927,386    26.3%      5.9%
2022   Furniture          $  10,740,058 $   4,530,558    42.2%      5.8%
2022   Office Supplies    $     168,621 $      94,507    56.0%      5.7%
2023   Electronics        $   9,489,801 $   2,282,167    24.0%     10.0%
2023   Furniture          $  13,489,054 $   5,406,562    40.1%     10.9%
2023   Office Supplies    $     225,649 $     123,489    54.7%     10.4%
2024   Electronics        $  11,535,311 $   2,270,316    19.7%     15.6%
2024   Furniture          $  17,486,713 $   6,340,304    36.3%     15.9%
2024   Office Supplies    $     293,342 $     151,610    51.7%     15.7%
   💾 Chart saved: exports/charts/03_category_margin_trend.png
   💾 Chart saved: exports/charts/04_category_revenue_profit_share.png

    KEY INSIGHT: Check which category lost the most margin points.
      Electronics is expected to show the steepest decline.

=================================================================
 ANALYSIS 4: Regional Performance
=================================================================

Year   Region      Net Revenue   Gross Profit  Margin%
───────────────────────────────────────────────────────
2022   East     $   4,883,805 $   1,760,676    36.1%
2022   North    $   4,006,993 $   1,406,812    35.1%
2022   South    $   4,530,985 $   1,606,640    35.5%
2022   West     $   4,828,161 $   1,778,322    36.8%
2023   East     $   5,485,968 $   1,874,579    34.2%
2023   North    $   5,190,600 $   1,765,952    34.0%
2023   South    $   5,924,699 $   2,001,023    33.8%
2023   West     $   6,603,236 $   2,170,665    32.9%
2024   East     $   6,738,657 $   1,992,592    29.6%
2024   North    $   7,124,941 $   2,150,864    30.2%
2024   South    $   6,921,663 $   2,033,540    29.4%
2024   West     $   8,530,106 $   2,585,235    30.3%
   💾 Chart saved: exports/charts/05_regional_revenue.png

    KEY INSIGHT: Identify strongest and weakest regions by margin.

=================================================================
 ANALYSIS 5: Customer Segment Analysis
=================================================================

Segment           Customers   Orders    Net Revenue  Margin%  Avg Disc  Rev Share
────────────────────────────────────────────────────────────────────────────────
Government              133    3,017 $  29,839,021    32.3%     12.9%      42.2%
Corporate               119    2,625 $  26,243,965    32.4%     12.6%      37.1%
Small Business          129    2,886 $  11,906,552    33.8%      9.7%      16.8%
Consumer                119    2,682 $   2,780,277    34.5%      9.8%       3.9%
   💾 Chart saved: exports/charts/06_segment_analysis.png

    KEY INSIGHT: Corporate/Government may drive revenue but
      negotiate heavier discounts — check if they destroy margins.

=================================================================
 ANALYSIS 6: Budget vs Actual
=================================================================

Year       Budget Rev     Actual Rev   Rev Var%  Budget Profit  Actual Profit  Profit Var%
──────────────────────────────────────────────────────────────────────────────────────────
2022   $  18,627,318 $  18,249,943      -2.0% $   3,725,464 $   6,552,451       +75.9%
2023   $  23,750,484 $  23,204,504      -2.3% $   4,750,097 $   7,812,219       +64.5%
2024   $  33,732,667 $  29,315,367     -13.1% $   6,746,533 $   8,762,231       +29.9%
   💾 Chart saved: exports/charts/07_budget_vs_actual.png

    KEY INSIGHT: 2024 should show the largest negative variance.

=================================================================
 ANALYSIS 7: Operating Expenses
=================================================================

Category                     2022         2023         2024  Growth 22→24
────────────────────────────────────────────────────────────────────────
Salaries             $   720,178 $   816,292 $   960,722        +33.4%
Marketing            $   178,649 $   253,465 $   309,975        +73.5%
Logistics            $   113,532 $   148,268 $   209,154        +84.2%
Rent & Utilities     $   140,109 $   150,616 $   168,035        +19.9%
Technology           $    60,836 $    90,105 $   124,468       +104.6%
Administrative       $    48,065 $    56,340 $    63,834        +32.8%

   Total OpEx:
   2022: $1,261,369
   2023: $1,515,086
   2024: $1,836,187
   💾 Chart saved: exports/charts/08_opex_trend.png

   Approximate P&L Bridge:
   Year     Gross Profit         OpEx Approx. Op. Profit
───────────────────────────────────────────────────────
   2022   $   6,552,451 $ 1,261,369 $       5,291,082
   2023   $   7,812,219 $ 1,515,086 $       6,297,133
   2024   $   8,762,231 $ 1,836,187 $       6,926,044

    KEY INSIGHT: Logistics, Marketing, Technology are rising fast.
      Combined with margin compression = double pressure on profit.

=================================================================
 ANALYSIS 8: Top & Bottom Products
=================================================================

    TOP 5 PRODUCTS BY GROSS PROFIT:
   Product                      Category               Profit  Margin%
   ────────────────────────────────────────────────────────────────────
   Conference Table             Furniture        $ 4,529,804    39.4%
   Reception Desk               Furniture        $ 2,913,395    38.6%
   Office Sofa                  Furniture        $ 2,578,216    38.5%
   Laptop Pro X2                Electronics      $ 1,962,354    20.8%
   Standing Desk                Furniture        $ 1,760,386    39.9%

     BOTTOM 5 PRODUCTS BY GROSS PROFIT:
   Product                      Category               Profit  Margin%
   ────────────────────────────────────────────────────────────────────
   Ballpoint Pens (Box)         Office Supplies  $    31,679    57.7%
   File Folders Pack            Office Supplies  $    31,286    57.5%
   Tape Dispenser               Office Supplies  $    30,369    50.0%
   Sticky Notes Pack            Office Supplies  $    26,971    62.5%
   Binder Clips Pack            Office Supplies  $    19,590    55.1%
   💾 Chart saved: exports/charts/09_top10_products.png

=================================================================
↩  ANALYSIS 9: Returns Analysis
=================================================================

Category              Returns    Completed  Return Rate   Return Value
──────────────────────────────────────────────────────────────────────
Electronics               308        3,710        7.67% $   2,552,484
Furniture                 306        3,741        7.56% $   3,207,849
Office Supplies           305        3,759        7.50% $      56,529

   Total return value (lost revenue): $5,816,862

    KEY INSIGHT: Returns silently erase revenue. Track by category.

=================================================================
 ANALYSIS 10: Monthly Revenue Trend
=================================================================
   💾 Chart saved: exports/charts/10_monthly_trend.png
    Monthly trend chart saved

=================================================================
 EXECUTIVE INSIGHTS SUMMARY
=================================================================

┌─────────────────────────────────────────────────────────────┐
│  THE STORY IN NUMBERS                                       │
├─────────────────────────────────────────────────────────────┤
│  Revenue 2022 → 2024 : $18.2M → $29.3M  (+60.6%)
│  Gross Profit        : $6.6M → $8.8M  (+33.7%)
│  Gross Margin        : 35.9% → 29.9%  (-6.0 pp)
│  Avg Discount        : 5.8% → 15.7%  (+9.9 pp)
└─────────────────────────────────────────────────────────────┘

📌 FINDING 1 — MARGIN COMPRESSION
   Revenue grew faster than profit. Gross margin fell from
   35.9% to 29.9%. The company is buying growth with discounts.

📌 FINDING 2 — DISCOUNT LEAKAGE
   Average discount nearly tripled (5.8% → 15.7%).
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


---

## 📈 Dashboard Preview

> ⏳ *Screenshot will be added after Power BI dashboard is complete*

---

## ✅ Business Recommendations

> ⏳ *Will be finalized after completing full analysis*

- Recommendation 1: TBD
- Recommendation 2: TBD
- Recommendation 3: TBD

---

## 🚀 How to Reproduce This Project

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/data-analytics-portfolio.git
cd data-analytics-portfolio/01-financial-performance-analysis

# 2. Install required Python libraries

pip install pandas numpy matplotlib seaborn openpyxl faker sqlalchemy

# 3. Generate the dataset
cd python
python 01_generate_dataset.py

# 4. Run data cleaning
python 02_data_cleaning.py

# 5. Run EDA

python 03_eda_analysis.py

👤 Author
Your Name
Data Analyst
📧 your.email@gmail.com
🔗 LinkedIn
🐙 GitHub

📄 License
This project is open source and available under the
MIT License