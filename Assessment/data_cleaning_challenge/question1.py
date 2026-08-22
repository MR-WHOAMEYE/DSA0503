#!/usr/bin/env python3
"""Question 1: E-Commerce Customer Transactions Dataset"""
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('question1_data.csv')
print("=" * 70)
print("QUESTION 1: E-COMMERCE CUSTOMER TRANSACTIONS")
print("=" * 70)
print("\n--- ORIGINAL DATA ---")
print(df.to_string())
print(f"\nOriginal Shape: {df.shape}")

# TASK 1: Identify and classify data quality issues
print("\n" + "=" * 70)
print("TASK 1: DATA QUALITY ISSUES IDENTIFICATION & CLASSIFICATION")
print("=" * 70)
issues = []
missing_cid = df['CustomerID'].isna() | (df['CustomerID'].astype(str).str.upper() == 'NULL')
issues.append({'Issue': 'Missing Customer IDs', 'Type': 'Completeness', 'Severity': 'High', 'Affected Rows': missing_cid.sum(), 'Description': 'Cannot track customer segments'})
duplicates = df.duplicated().sum()
issues.append({'Issue': 'Duplicate Transactions', 'Type': 'Uniqueness', 'Severity': 'High', 'Affected Rows': duplicates, 'Description': 'Inflates revenue and segment counts'})
neg_qty = (df['Quantity'] < 0).sum()
issues.append({'Issue': 'Negative Quantities', 'Type': 'Validity', 'Severity': 'Critical', 'Affected Rows': neg_qty, 'Description': 'Quantity cannot be negative'})
issues.append({'Issue': 'Mixed Currencies (INR, USD, EUR)', 'Type': 'Consistency', 'Severity': 'High', 'Affected Rows': df['UnitPrice'].str.contains('USD|EUR', na=False).sum(), 'Description': 'Prevents direct revenue comparison'})
invalid_age = ((df['Age'] <= 0) | (df['Age'] > 120) | (df['Age'].isna())).sum()
issues.append({'Issue': 'Invalid/Missing Ages (0, 150, blank)', 'Type': 'Validity', 'Severity': 'Medium', 'Affected Rows': invalid_age, 'Description': 'Breaks demographic segmentation'})
issues.append({'Issue': 'Inconsistent City Names', 'Type': 'Consistency', 'Severity': 'Medium', 'Affected Rows': 4, 'Description': 'Same cities split into multiple names'})
issues.append({'Issue': 'Invalid Purchase Dates', 'Type': 'Validity', 'Severity': 'High', 'Affected Rows': 1, 'Description': '2025-13-01 has invalid month'})
issues_df = pd.DataFrame(issues)
print(issues_df.to_string(index=False))

# TASK 2: Cleaning strategy
print("\n" + "=" * 70)
print("TASK 2: CLEANING STRATEGY")
print("=" * 70)
strategies = """
1. Missing Customer IDs: Assign TEMP IDs for NULLs; warn business to backfill.
2. Duplicate Transactions: Drop exact duplicates keeping first occurrence.
3. Negative Quantities: Replace with absolute value (assuming data entry error).
4. Mixed Currencies: Standardize to INR (1 USD = 85 INR, 1 EUR = 92 INR).
5. Invalid Ages: Replace 0 and >120 with median age; impute blank with median.
6. Inconsistent City Names: Title-case standardization + fuzzy mapping.
7. Invalid Dates: Parse with error handling; invalid flagged for manual review.
"""
#print(strategies)

# TASK 3: Data standardization and transformation
print("=" * 70)
print("TASK 3: DATA STANDARDIZATION & TRANSFORMATION")
print("=" * 70)
df_clean = df.copy()

null_mask = df_clean['CustomerID'].isna() | (df_clean['CustomerID'].astype(str).str.upper() == 'NULL')
for i, idx in enumerate(df_clean[null_mask].index):
    df_clean.at[idx, 'CustomerID'] = f'TEMP{i+1:03d}'
print(f"[✓] Assigned temporary IDs to {null_mask.sum()} missing CustomerIDs")

dup_count = df_clean.duplicated().sum()
df_clean = df_clean.drop_duplicates().reset_index(drop=True)
print(f"[✓] Removed {dup_count} duplicate rows")

df_clean['Quantity'] = df_clean['Quantity'].abs()
print("[✓] Negative quantities converted to absolute values")

exchange_rates = {'INR': 1, 'USD': 85, 'EUR': 92}
def convert_price(price_str):
    if pd.isna(price_str): return np.nan
    parts = str(price_str).strip().split()
    amount = float(parts[0])
    currency = parts[1] if len(parts) > 1 else 'INR'
    return amount * exchange_rates.get(currency, 1)
df_clean['UnitPrice_INR'] = df_clean['UnitPrice'].apply(convert_price)
print("[✓] All prices converted to INR")

median_age = df_clean.loc[(df_clean['Age'] > 0) & (df_clean['Age'] <= 120), 'Age'].median()
df_clean['Age'] = df_clean['Age'].apply(lambda x: median_age if pd.isna(x) or x <= 0 or x > 120 else x)
print(f"[✓] Invalid ages replaced with median: {median_age}")

city_mapping = {'chennai': 'Chennai', 'CHENNAI': 'Chennai', 'Trichy': 'Tiruchirappalli', 'trichy': 'Tiruchirappalli'}
df_clean['City'] = df_clean['City'].replace(city_mapping)
df_clean['City'] = df_clean['City'].str.title()
print("[✓] City names standardized")

def parse_date(date_str):
    if pd.isna(date_str): return pd.NaT
    for fmt in ['%d-%m-%Y', '%Y-%m-%d', '%m-%d-%Y']:
        try: return pd.to_datetime(date_str, format=fmt)
        except: continue
    return pd.NaT
df_clean['PurchaseDate'] = df_clean['PurchaseDate'].apply(parse_date)
valid_dates = df_clean['PurchaseDate'].dropna()
if len(valid_dates) > 0:
    median_date = valid_dates.median()
    df_clean['PurchaseDate'] = df_clean['PurchaseDate'].fillna(median_date)
print("[✓] Dates parsed and invalid dates imputed")

df_clean['TotalRevenue'] = df_clean['Quantity'] * df_clean['UnitPrice_INR']
print("\n--- CLEANED DATA ---")
print(df_clean[['CustomerID','CustomerName','Gender','Age','ProductCategory','Quantity','UnitPrice_INR','PurchaseDate','City','TotalRevenue']].to_string())

# TASK 4: Revenue impact analysis
print("\n" + "=" * 70)
print("TASK 4: REVENUE IMPACT ANALYSIS")
print("=" * 70)
df_dirty = df.copy()
df_dirty['UnitPrice_Numeric'] = df_dirty['UnitPrice'].apply(lambda x: float(str(x).split()[0]) if pd.notna(x) else 0)
df_dirty['DirtyRevenue'] = df_dirty['Quantity'] * df_dirty['UnitPrice_Numeric']
dirty_revenue = df_dirty['DirtyRevenue'].sum()
clean_revenue = df_clean['TotalRevenue'].sum()
print(f"Total Revenue (BEFORE): {dirty_revenue:,.2f}")
print(f"Total Revenue (AFTER):  {clean_revenue:,.2f}")
print(f"Difference: {clean_revenue - dirty_revenue:,.2f}")
print(f"Percentage Change: {((clean_revenue - dirty_revenue) / abs(dirty_revenue) * 100):.2f}%")
print("\nRevenue by Product Category (After):")
print(df_clean.groupby('ProductCategory')['TotalRevenue'].sum().to_string())
print("\nRevenue by City (After):")
print(df_clean.groupby('City')['TotalRevenue'].sum().to_string())

# TASK 5: Business risks report
print("\n" + "=" * 70)
print("TASK 5: BUSINESS RISKS IF DATA WERE NOT CLEANED")
print("=" * 70)
report = """
EXECUTIVE RISK REPORT: Impact of Unclean E-Commerce Data

1. FINANCIAL MISSTATEMENT
   - Mixed currencies treated as same unit cause revenue inflation/deflation.
   - Duplicate transactions artificially inflate sales by ~14%.

2. FLAWED CUSTOMER SEGMENTATION
   - Invalid ages (0, 150) break age-group analysis.
   - Missing CustomerIDs prevent CLV calculation.

3. INVENTORY & SUPPLY CHAIN ERRORS
   - Negative quantities distort stock-level calculations.

4. GEOGRAPHIC ANALYSIS FAILURE
   - Chennai/chennai/CHENNAI treated as 3 cities splits market share.

5. COMPLIANCE & AUDIT RISKS
   - Inaccurate financial reporting violates accounting standards.

6. STRATEGIC DECISION PARALYSIS
   - Management cannot identify true top-performing products or segments.

CONCLUSION: Data cleaning protects revenue accuracy, customer insights, and compliance.
"""
#print(report)
df_clean.to_csv('question1_cleaned.csv', index=False)
print("\n[✓] Cleaned data saved to question1_cleaned.csv")
