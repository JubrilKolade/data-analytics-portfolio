import pandas as pd
import numpy as np
from faker import Faker
import random
import os
from datetime import datetime, timedelta

# ============================================================
# CONFIGURATION
# ============================================================
fake = Faker()
np.random.seed(42)
random.seed(42)

# Output path
base_path = os.path.join(os.path.expanduser("~"), "Desktop", 
                          "data-analytics-portfolio",
                          "01-financial-performance-analysis",
                          "data", "raw")

print(" Starting Nexora Retail Group Dataset Generation...\n")

# ============================================================
# REFERENCE DATA - The building blocks of our business
# ============================================================

# Regions Nexora operates in
regions = {
    "North": ["Chicago", "Detroit", "Minneapolis", "Cleveland"],
    "South": ["Atlanta", "Houston", "Miami", "Dallas"],
    "East":  ["New York", "Boston", "Philadelphia", "Washington DC"],
    "West":  ["Los Angeles", "San Francisco", "Seattle", "Phoenix"]
}

# Product categories with their base costs and prices
# This is where we embed our business story:
# Electronics = high revenue but declining margins
# Furniture = stable
# Office Supplies = high volume low margin
products = {
    "Electronics": {
        "items": [
            "Laptop Pro X1", "Laptop Pro X2", "Wireless Mouse",
            "Mechanical Keyboard", "4K Monitor", "USB-C Hub",
            "Webcam HD", "Noise Cancelling Headphones",
            "Tablet S10", "Smartphone Stand"
        ],
        "base_cost":   [800, 950, 25, 45, 350, 35, 65, 120, 400, 15],
        "base_price":  [1200, 1450, 45, 85, 550, 65, 110, 200, 650, 30],
    },
    "Furniture": {
        "items": [
            "Executive Desk", "Ergonomic Chair", "Bookshelf",
            "Filing Cabinet", "Standing Desk", "Office Sofa",
            "Conference Table", "Whiteboard", "Locker Unit",
            "Reception Desk"
        ],
        "base_cost":  [300, 250, 80, 120, 400, 500, 800, 60, 150, 600],
        "base_price": [550, 450, 150, 220, 750, 900, 1500, 120, 280, 1100],
    },
    "Office Supplies": {
        "items": [
            "Printer Paper (Ream)", "Ballpoint Pens (Box)",
            "Sticky Notes Pack", "Stapler", "Binder Clips Pack",
            "Highlighters Set", "Notebook Pack", "File Folders Pack",
            "Whiteboard Markers", "Tape Dispenser"
        ],
        "base_cost":  [5, 3, 2, 8, 2, 4, 6, 3, 5, 4],
        "base_price": [12, 8, 6, 18, 5, 10, 14, 8, 12, 9],
    }
}

# Customer segments
segments = ["Corporate", "Consumer", "Small Business", "Government"]

# Sales representatives
sales_reps = [
    "James Okafor", "Sarah Mitchell", "David Chen",
    "Amara Nwosu", "Robert Taylor", "Linda Park",
    "Michael Brown", "Fatima Al-Hassan", "Chris Johnson",
    "Priya Sharma"
]

# Managers per region
managers = {
    "North": "Thomas Reed",
    "South": "Angela Williams",
    "East":  "Marcus Johnson",
    "West":  "Susan Lee"
}

print(" Reference data defined")

# ============================================================
# TABLE 1: CUSTOMERS
# ============================================================
print("\n Generating Customers table...")

num_customers = 500
customer_ids  = [f"CUST-{str(i).zfill(4)}" for i in range(1, num_customers + 1)]

customers_data = []
for cid in customer_ids:
    region   = random.choice(list(regions.keys()))
    city     = random.choice(regions[region])
    segment  = random.choice(segments)

    # Corporate and Government spend more on average
    if segment in ["Corporate", "Government"]:
        credit_limit = round(random.uniform(50000, 200000), 2)
    else:
        credit_limit = round(random.uniform(5000, 50000), 2)

    customers_data.append({
        "customer_id":   cid,
        "customer_name": fake.company(),
        "segment":       segment,
        "city":          city,
        "region":        region,
        "credit_limit":  credit_limit,
        "join_date":     fake.date_between(start_date="-5y", end_date="-1y")
    })

customers_df = pd.DataFrame(customers_data)
print(f"   → {len(customers_df)} customers created")

# ============================================================
# TABLE 2: PRODUCTS
# ============================================================
print("\n Generating Products table...")

products_data = []
product_id_counter = 1

for category, details in products.items():
    for i, item in enumerate(details["items"]):
        products_data.append({
            "product_id":   f"PROD-{str(product_id_counter).zfill(3)}",
            "product_name": item,
            "category":     category,
            "unit_cost":    details["base_cost"][i],
            "unit_price":   details["base_price"][i],
            "margin_pct":   round(
                (details["base_price"][i] - details["base_cost"][i]) 
                / details["base_price"][i] * 100, 2
            )
        })
        product_id_counter += 1

products_df = pd.DataFrame(products_data)
print(f"   → {len(products_df)} products created")

# ============================================================
# TABLE 3: SALES TRANSACTIONS
# This is our main fact table - 3 years of data (2022-2024)
# We embed the business story here:
# - Revenue grows each year
# - But costs grow FASTER (killing profit)
# - Discounts increase over time
# - Electronics margins erode
# ============================================================
print("\n Generating Sales Transactions table...")

transactions_data = []
transaction_id_counter = 1

# Year-specific multipliers to tell our story
year_config = {
    2022: {
        "num_transactions": 3500,
        "discount_range":   (0.0, 0.10),   # Low discounts
        "cost_multiplier":  1.0,            # Normal costs
        "demand_boost":     1.0             # Normal demand
    },
    2023: {
        "num_transactions": 4200,
        "discount_range":   (0.0, 0.18),   # Discounts creeping up
        "cost_multiplier":  1.12,           # Costs rising 12%
        "demand_boost":     1.15            # Revenue growing
    },
    2024: {
        "num_transactions": 5100,
        "discount_range":   (0.0, 0.28),   # High discounts hurting margins
        "cost_multiplier":  1.27,           # Costs up 27% from base
        "demand_boost":     1.30            # Revenue up but margins squeezed
    }
}

for year, config in year_config.items():
    for _ in range(config["num_transactions"]):

        # Pick random customer and product
        customer    = customers_df.sample(1).iloc[0]
        product_row = products_df.sample(1).iloc[0]
        category    = product_row["category"]

        # Random transaction date within the year
        start_date = datetime(year, 1, 1)
        end_date   = datetime(year, 12, 31)
        trans_date = start_date + timedelta(
            days=random.randint(0, (end_date - start_date).days)
        )

        # Quantity varies by segment and category
        if customer["segment"] in ["Corporate", "Government"]:
            quantity = random.randint(5, 50)
        elif customer["segment"] == "Small Business":
            quantity = random.randint(2, 20)
        else:
            quantity = random.randint(1, 5)

        # Apply cost multiplier (rising costs story)
        actual_cost = round(
            product_row["unit_cost"] * config["cost_multiplier"], 2
        )

        # Electronics get extra cost pressure
        if category == "Electronics":
            actual_cost = round(actual_cost * 1.08, 2)

        # Price with demand boost
        unit_price = round(
            product_row["unit_price"] * config["demand_boost"], 2
        )

        # Discount - higher in later years
        discount_pct = round(
            random.uniform(*config["discount_range"]), 3
        )

        # Government and Corporate customers negotiate higher discounts
        if customer["segment"] in ["Corporate", "Government"]:
            discount_pct = min(discount_pct * 1.3, 0.30)

        # Calculate financials
        gross_revenue    = round(unit_price * quantity, 2)
        discount_amount  = round(gross_revenue * discount_pct, 2)
        net_revenue      = round(gross_revenue - discount_amount, 2)
        total_cost       = round(actual_cost * quantity, 2)
        gross_profit     = round(net_revenue - total_cost, 2)
        gross_margin_pct = round(
            (gross_profit / net_revenue * 100) if net_revenue > 0 else 0, 2
        )

        # Assign sales rep based on region
        rep_pool = random.sample(sales_reps, 3)
        sales_rep = rep_pool[0]

        # Shipping cost (another cost that grew over time)
        base_shipping = random.uniform(10, 80)
        shipping_cost = round(
            base_shipping * config["cost_multiplier"], 2
        )

        # Order status
        status_weights = [0.88, 0.07, 0.05]  # completed, returned, cancelled
        order_status   = random.choices(
            ["Completed", "Returned", "Cancelled"],
            weights=status_weights
        )[0]

        # Payment method
        payment_method = random.choices(
            ["Credit Card", "Bank Transfer", "Check", "Net 30"],
            weights=[0.35, 0.30, 0.15, 0.20]
        )[0]

        transactions_data.append({
            "transaction_id":  f"TXN-{str(transaction_id_counter).zfill(6)}",
            "date":            trans_date.strftime("%Y-%m-%d"),
            "year":            year,
            "month":           trans_date.month,
            "quarter":         f"Q{(trans_date.month - 1) // 3 + 1}",
            "customer_id":     customer["customer_id"],
            "segment":         customer["segment"],
            "region":          customer["region"],
            "city":            customer["city"],
            "sales_rep":       sales_rep,
            "manager":         managers[customer["region"]],
            "product_id":      product_row["product_id"],
            "product_name":    product_row["product_name"],
            "category":        category,
            "quantity":        quantity,
            "unit_price":      unit_price,
            "unit_cost":       actual_cost,
            "discount_pct":    discount_pct,
            "gross_revenue":   gross_revenue,
            "discount_amount": discount_amount,
            "net_revenue":     net_revenue,
            "total_cost":      total_cost,
            "shipping_cost":   shipping_cost,
            "gross_profit":    gross_profit,
            "gross_margin_pct": gross_margin_pct,
            "order_status":    order_status,
            "payment_method":  payment_method
        })

        transaction_id_counter += 1

transactions_df = pd.DataFrame(transactions_data)
print(f"   → {len(transactions_df)} transactions created")

# ============================================================
# TABLE 4: BUDGET / TARGETS
# ============================================================
print("\n Generating Budget table...")

budget_data = []
categories_list = ["Electronics", "Furniture", "Office Supplies"]
quarters_list   = ["Q1", "Q2", "Q3", "Q4"]

for year in [2022, 2023, 2024]:
    for region in regions.keys():
        for category in categories_list:
            for quarter in quarters_list:

                # Get actual revenue for this combo
                actual = transactions_df[
                    (transactions_df["year"]     == year) &
                    (transactions_df["region"]   == region) &
                    (transactions_df["category"] == category) &
                    (transactions_df["quarter"]  == quarter) &
                    (transactions_df["order_status"] == "Completed")
                ]["net_revenue"].sum()

                # Budget is set slightly above actual (management optimism)
                # But in 2024 actuals fall below budget more often
                if year == 2024:
                    budget_multiplier = random.uniform(1.05, 1.25)
                else:
                    budget_multiplier = random.uniform(0.95, 1.10)

                budget_revenue = round(actual * budget_multiplier, 2)

                # Profit target is 20% of budget revenue
                budget_profit = round(budget_revenue * 0.20, 2)

                budget_data.append({
                    "year":            year,
                    "quarter":         quarter,
                    "region":          region,
                    "category":        category,
                    "budget_revenue":  budget_revenue,
                    "budget_profit":   budget_profit,
                    "budget_margin":   20.0
                })

budget_df = pd.DataFrame(budget_data)
print(f"   → {len(budget_df)} budget records created")

# ============================================================
# TABLE 5: OPERATING EXPENSES
# ============================================================
print("\n Generating Operating Expenses table...")

expense_data = []
expense_categories = {
    "Salaries":          {"2022": 180000, "2023": 205000, "2024": 238000},
    "Marketing":         {"2022":  45000, "2023":  62000, "2024":  78000},
    "Rent & Utilities":  {"2022":  36000, "2023":  38000, "2024":  41000},
    "Logistics":         {"2022":  28000, "2023":  38000, "2024":  52000},
    "Technology":        {"2022":  15000, "2023":  22000, "2024":  31000},
    "Administrative":    {"2022":  12000, "2023":  14000, "2024":  16000}
}

for year in [2022, 2023, 2024]:
    for region in regions.keys():
        for exp_cat, yearly_amounts in expense_categories.items():
            annual_amount = yearly_amounts[str(year)]

            for month in range(1, 13):
                # Add some monthly variation
                monthly_base  = annual_amount / 12
                monthly_noise = random.uniform(0.85, 1.15)
                monthly_amount = round(monthly_base * monthly_noise, 2)

                expense_data.append({
                    "year":             year,
                    "month":            month,
                    "quarter":          f"Q{(month - 1) // 3 + 1}",
                    "region":           region,
                    "expense_category": exp_cat,
                    "amount":           monthly_amount
                })

expenses_df = pd.DataFrame(expense_data)
print(f"   → {len(expenses_df)} expense records created")

# ============================================================
# SAVE ALL TABLES TO CSV
# ============================================================
print("\n Saving all tables to CSV...\n")

datasets = {
    "customers":    customers_df,
    "products":     products_df,
    "transactions": transactions_df,
    "budget":       budget_df,
    "expenses":     expenses_df
}

for name, df in datasets.items():
    file_path = os.path.join(base_path, f"{name}.csv")
    df.to_csv(file_path, index=False)
    print(f"    {name}.csv saved → {len(df)} rows, {len(df.columns)} columns")

# ============================================================
# QUICK SUMMARY
# ============================================================
print("\n" + "="*55)
print(" NEXORA RETAIL GROUP - DATASET SUMMARY")
print("="*55)

completed = transactions_df[transactions_df["order_status"] == "Completed"]

for year in [2022, 2023, 2024]:
    yr_data = completed[completed["year"] == year]
    revenue = yr_data["net_revenue"].sum()
    profit  = yr_data["gross_profit"].sum()
    margin  = (profit / revenue * 100) if revenue > 0 else 0
    print(f"\n   {year}")
    print(f"     Revenue : ${revenue:>12,.2f}")
    print(f"     Profit  : ${profit:>12,.2f}")
    print(f"     Margin  : {margin:>10.1f}%")

print("\n" + "="*55)
print(" Dataset generation complete!")
print(f" Files saved to:\n   {base_path}")
print("="*55)