# ============================================================
# Integrated Business Data Analysis - Complete Starter Code
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
pd.set_option('display.max_columns', None)

# 1. Load all datasets
regions   = pd.read_csv("business_regions.csv")
products  = pd.read_csv("business_products.csv")
customers = pd.read_csv("business_customers.csv")
sales     = pd.read_csv("business_sales.csv")

print("Regions:", regions.shape)
print("Products:", products.shape)
print("Customers:", customers.shape)
print("Sales:", sales.shape)

# 2. Integrate (Merge) the datasets
df = sales.merge(customers, on='customer_id', how='left')
df = df.merge(products, on='product_id', how='left')
df = df.merge(regions, on='region_id', how='left')

df['sale_date'] = pd.to_datetime(df['sale_date'])
df['year_month'] = df['sale_date'].dt.to_period('M').astype(str)
df['year'] = df['sale_date'].dt.year
df['month'] = df['sale_date'].dt.month

print("\nCombined Dataset Shape:", df.shape)
print(df.head())
print("\nMissing values after merge:\n", df.isnull().sum())

# 3. Basic Exploration
print("\n=== Overall Business Metrics ===")
print(f"Total Revenue : ${df['total_amount'].sum():,.2f}")
print(f"Total Profit  : ${df['profit'].sum():,.2f}")
print(f"Total Orders  : {len(df):,}")
print(f"Average Order Value: ${df['total_amount'].mean():.2f}")

# 4. Most Profitable Products
print("\n=== Top 10 Most Profitable Products ===")
prod_perf = df.groupby(['product_id', 'product_name', 'category']).agg({
    'quantity': 'sum',
    'total_amount': 'sum',
    'profit': 'sum'
}).round(2).sort_values('profit', ascending=False)
print(prod_perf.head(10))

# 5. Best Customer Segments
print("\n=== Performance by Customer Segment ===")
seg_perf = df.groupby('segment').agg({
    'total_amount': 'sum',
    'profit': 'sum',
    'customer_id': 'nunique',
    'transaction_id': 'count'
}).round(2).rename(columns={'customer_id': 'num_customers', 'transaction_id': 'num_orders'})
seg_perf['profit_margin'] = (seg_perf['profit'] / seg_perf['total_amount'] * 100).round(2)
print(seg_perf.sort_values('profit', ascending=False))

# 6. Best Regions
print("\n=== Performance by Region ===")
reg_perf = df.groupby(['region_id', 'region_name']).agg({
    'total_amount': 'sum',
    'profit': 'sum',
    'transaction_id': 'count'
}).round(2).rename(columns={'transaction_id': 'num_orders'})
reg_perf['profit_margin'] = (reg_perf['profit'] / reg_perf['total_amount'] * 100).round(2)
print(reg_perf.sort_values('profit', ascending=False))

# 7. Correlations & Outliers
# The merge creates unit_price_x for the sales price and unit_price_y for the product price.
corr = df[['quantity', 'unit_price_x', 'total_amount', 'profit']].corr()
print("\nCorrelation Matrix:\n", corr.round(3))

plt.figure(figsize=(7, 5))
sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, fmt='.2f')
plt.title('Correlation Heatmap')
plt.tight_layout()
plt.savefig('Business_fig1.png', dpi=300, bbox_inches='tight')
plt.show()

# Outliers in Profit
Q1 = df['profit'].quantile(0.25)
Q3 = df['profit'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[df['profit'] > (Q3 + 1.5*IQR)]
print(f"\nHigh Profit Outlier Transactions: {len(outliers)}")

# 8. Time-based Analysis
monthly = df.groupby('year_month').agg({
    'total_amount': 'sum',
    'profit': 'sum',
    'transaction_id': 'count'
}).reset_index()

fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
axes[0].plot(monthly['year_month'], monthly['total_amount'], marker='o', color='steelblue')
axes[0].set_title('Monthly Revenue')
axes[0].set_ylabel('Revenue ($)')
axes[1].plot(monthly['year_month'], monthly['profit'], marker='o', color='green')
axes[1].set_title('Monthly Profit')
axes[1].set_ylabel('Profit ($)')
axes[1].tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig('Business_fig2.png', dpi=300, bbox_inches='tight')
plt.show()

# 9. Key Visualization Charts
# Top Products by Profit
top_prod = prod_perf.head(10).reset_index()
plt.figure(figsize=(11, 5))
sns.barplot(data=top_prod, x='product_name', y='profit')
plt.title('Top 10 Products by Profit')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('Business_fig3.png', dpi=300, bbox_inches='tight')
plt.show()

# Segment Performance
plt.figure(figsize=(8, 5))
sns.barplot(data=seg_perf.reset_index(), x='segment', y='profit')
plt.title('Total Profit by Customer Segment')
plt.tight_layout()
plt.savefig('Business_fig4.png', dpi=300, bbox_inches='tight')
plt.show()

# Region Performance
plt.figure(figsize=(9, 5))
sns.barplot(data=reg_perf.reset_index(), x='region_name', y='profit')
plt.title('Total Profit by Region')
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig('Business_fig5.png', dpi=300, bbox_inches='tight')
plt.show()

# Category Performance
cat_perf = df.groupby('category')['profit'].sum().sort_values(ascending=False)
plt.figure(figsize=(9, 5))
sns.barplot(x=cat_perf.index, y=cat_perf.values)
plt.title('Total Profit by Product Category')
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig('Business_fig6.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n=== FINAL KEY INSIGHTS ===")
print(f"Most Profitable Product   : {prod_perf.index[0][1]}")
print(f"Most Profitable Segment   : {seg_perf['profit'].idxmax()}")
print(f"Most Profitable Region    : {reg_perf['profit'].idxmax()[1]}")
print(f"Best Category             : {cat_perf.idxmax()}")
print(f"Overall Profit Margin     : {(df['profit'].sum() / df['total_amount'].sum() * 100):.2f}%")