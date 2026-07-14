# 📖 Data Dictionary - Nexora Retail Group

## Table 1: customers.csv

| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| customer_id | STRING | Unique customer identifier | CUST-0001 |
| customer_name | STRING | Company name | Acme Corp |
| segment | STRING | Customer segment | Corporate |
| city | STRING | Customer city | Chicago |
| region | STRING | US region | North |
| credit_limit | FLOAT | Approved credit limit ($) | 75000.00 |
| join_date | DATE | Date customer joined | 2021-03-15 |

---

## Table 2: products.csv

| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| product_id | STRING | Unique product identifier | PROD-001 |
| product_name | STRING | Product name | Laptop Pro X1 |
| category | STRING | Product category | Electronics |
| unit_cost | FLOAT | Cost to acquire/produce ($) | 800.00 |
| unit_price | FLOAT | Listed selling price ($) | 1200.00 |
| margin_pct | FLOAT | Gross margin percentage | 33.33 |

---

## Table 3: transactions.csv

| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| transaction_id | STRING | Unique transaction ID | TXN-000001 |
| date | DATE | Transaction date | 2022-03-15 |
| year | INTEGER | Transaction year | 2022 |
| month | INTEGER | Transaction month | 3 |
| quarter | STRING | Fiscal quarter | Q1 |
| customer_id | STRING | FK → customers.customer_id | CUST-0001 |
| segment | STRING | Customer segment | Corporate |
| region | STRING | Customer region | North |
| city | STRING | Customer city | Chicago |
| sales_rep | STRING | Sales representative name | James Okafor |
| manager | STRING | Regional manager | Thomas Reed |
| product_id | STRING | FK → products.product_id | PROD-001 |
| product_name | STRING | Product name | Laptop Pro X1 |
| category | STRING | Product category | Electronics |
| quantity | INTEGER | Units sold | 10 |
| unit_price | FLOAT | Actual selling price ($) | 1200.00 |
| unit_cost | FLOAT | Actual unit cost ($) | 800.00 |
| discount_pct | FLOAT | Discount percentage applied | 0.15 |
| gross_revenue | FLOAT | Revenue before discount ($) | 12000.00 |
| discount_amount | FLOAT | Total discount given ($) | 1800.00 |
| net_revenue | FLOAT | Revenue after discount ($) | 10200.00 |
| total_cost | FLOAT | Total cost of goods ($) | 8000.00 |
| shipping_cost | FLOAT | Shipping cost ($) | 45.00 |
| gross_profit | FLOAT | Net revenue minus total cost ($) | 2200.00 |
| gross_margin_pct | FLOAT | Gross profit as % of net revenue | 21.57 |
| order_status | STRING | Status of the order | Completed |
| payment_method | STRING | How customer paid | Credit Card |

---

## Table 4: budget.csv

| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| year | INTEGER | Budget year | 2024 |
| quarter | STRING | Budget quarter | Q1 |
| region | STRING | Region | North |
| category | STRING | Product category | Electronics |
| budget_revenue | FLOAT | Target revenue ($) | 250000.00 |
| budget_profit | FLOAT | Target profit ($) | 50000.00 |
| budget_margin | FLOAT | Target margin (%) | 20.0 |

---

## Table 5: expenses.csv

| Column | Data Type | Description | Example |
|--------|-----------|-------------|---------|
| year | INTEGER | Expense year | 2024 |
| month | INTEGER | Expense month | 3 |
| quarter | STRING | Expense quarter | Q1 |
| region | STRING | Region | North |
| expense_category | STRING | Type of expense | Salaries |
| amount | FLOAT | Expense amount ($) | 18500.00 |

---

## 📊 Expense Categories Explained

| Category | Description |
|----------|-------------|
| Salaries | Staff compensation across all departments |
| Marketing | Advertising, campaigns, promotions |
| Rent & Utilities | Office space and utility bills |
| Logistics | Warehousing, delivery, fulfillment |
| Technology | Software, hardware, IT infrastructure |
| Administrative | Legal, accounting, office supplies |