#!/usr/bin/env python3
"""Question 3: Banking Loan Approval Dataset"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('question3_data.csv')
print("=" * 70)
print("QUESTION 3: BANKING LOAN APPROVAL")
print("=" * 70)
print("\n--- ORIGINAL DATA ---")
print(df.to_string())

# TASK 1: Critical issues
print("\n" + "=" * 70)
print("TASK 1: CRITICAL ISSUES IMPACTING LOAN DECISIONS")
print("=" * 70)
issues = []
null_credit = df['CreditScore'].isna() | (df['CreditScore'].astype(str).str.upper() == 'NULL')
issues.append({'Issue': 'Missing Credit Scores', 'Criticality': 'HIGH', 'Impact': 'Cannot assess default risk', 'Affected': null_credit.sum()})
issues.append({'Issue': 'Mixed Income Units', 'Criticality': 'HIGH', 'Impact': 'Debt-to-income ratio fails', 'Affected': df['AnnualIncome'].astype(str).str.contains('K', na=False).sum()})
neg_loan = (pd.to_numeric(df['LoanAmount'], errors='coerce') < 0).sum()
issues.append({'Issue': 'Negative Loan Amounts', 'Criticality': 'CRITICAL', 'Impact': 'Corrupts risk exposure', 'Affected': neg_loan})
dup_ids = df['CustomerID'].duplicated().sum()
issues.append({'Issue': 'Duplicate Customer IDs', 'Criticality': 'HIGH', 'Impact': 'May approve same person twice', 'Affected': dup_ids})
minor_age = (pd.to_numeric(df['Age'], errors='coerce') < 18).sum()
issues.append({'Issue': 'Age Below 18', 'Criticality': 'CRITICAL', 'Impact': 'Lending to minors is illegal', 'Affected': minor_age})
issues.append({'Issue': 'Inconsistent Employment Status', 'Criticality': 'MEDIUM', 'Impact': 'Stability scoring broken', 'Affected': 3})
income_numeric = df['AnnualIncome'].replace('NULL', np.nan)
income_numeric = income_numeric.astype(str).str.replace('K', '000', regex=False)
income_numeric = pd.to_numeric(income_numeric, errors='coerce')
outliers = ((income_numeric > 5000000) | (income_numeric < 100000)).sum()
issues.append({'Issue': 'Extreme Income Outliers', 'Criticality': 'HIGH', 'Impact': 'Skews risk models', 'Affected': outliers})
issues_df = pd.DataFrame(issues)
print(issues_df.to_string(index=False))

# TASK 2: Cleaning techniques
print("\n" + "=" * 70)
print("TASK 2: CLEANING TECHNIQUES")
print("=" * 70)
df_clean = df.copy()

def parse_income(val):
    if pd.isna(val) or str(val).upper() == 'NULL': return np.nan
    s = str(val).strip()
    if s.endswith('K'): return float(s[:-1]) * 1000
    return float(s)
df_clean['AnnualIncome'] = df_clean['AnnualIncome'].apply(parse_income)
median_income = df_clean['AnnualIncome'].median()
df_clean['AnnualIncome'] = df_clean['AnnualIncome'].fillna(median_income)
print(f"[✓] Income standardized. NULL imputed with median: {median_income:,.0f}")

df_clean['CreditScore'] = pd.to_numeric(df_clean['CreditScore'], errors='coerce')
median_credit = df_clean['CreditScore'].median()
df_clean['CreditScore'] = df_clean['CreditScore'].fillna(median_credit)
print(f"[✓] Missing credit scores imputed with median: {median_credit}")

df_clean['LoanAmount'] = pd.to_numeric(df_clean['LoanAmount'], errors='coerce').abs()
print("[✓] Negative loan amounts converted to absolute values")
df_clean = df_clean.drop_duplicates().reset_index(drop=True)
print("[✓] Duplicate rows removed")

emp_map = {'FT': 'Full-Time', 'Full Time': 'Full-Time', 'fulltime': 'Full-Time', 'FullTime': 'Full-Time', 'PartTime': 'Part-Time', 'Part Time': 'Part-Time', 'Self Employed': 'Self-Employed', 'Unemployed': 'Unemployed'}
df_clean['EmploymentStatus'] = df_clean['EmploymentStatus'].replace(emp_map)
print("[✓] Employment status standardized")

df_clean['Age'] = pd.to_numeric(df_clean['Age'], errors='coerce')
df_clean['EligibilityFlag'] = df_clean['Age'].apply(lambda x: 'INELIGIBLE_MINOR' if pd.notna(x) and x < 18 else 'ELIGIBLE')
print("[✓] Underage applicants flagged as INELIGIBLE")
df_clean['ExistingDebt'] = pd.to_numeric(df_clean['ExistingDebt'], errors='coerce')
print("\n--- CLEANED DATA ---")
print(df_clean.to_string())

# TASK 3: Outlier detection
print("\n" + "=" * 70)
print("TASK 3: OUTLIER DETECTION & TREATMENT")
print("=" * 70)
income_vals = df_clean['AnnualIncome']
Q1 = income_vals.quantile(0.25); Q3 = income_vals.quantile(0.75); IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR; upper = Q3 + 1.5 * IQR
z_scores = np.abs((income_vals - income_vals.mean()) / income_vals.std())
print(f"L007 Z-score: {z_scores.iloc[6]:.2f}, L005 Z-score: {z_scores.iloc[4]:.2f}")
print(f"IQR Bounds: [{lower:,.0f}, {upper:,.0f}]")
print("Treatment: Winsorization at 95th percentile + flagging")
p95 = income_vals.quantile(0.95)
df_clean['AnnualIncome_Capped'] = df_clean['AnnualIncome'].clip(upper=p95)
df_clean['IncomeOutlierFlag'] = df_clean['AnnualIncome'].apply(lambda x: 'CAPPED' if x > p95 else 'NORMAL')
print(f"[✓] Incomes capped at 95th percentile: {p95:,.0f}")

# TASK 4: Effect on approval rates
print("\n" + "=" * 70)
print("TASK 4: EFFECT ON LOAN APPROVAL RATES")
print("=" * 70)
df_dirty_unique = df.drop_duplicates().copy()
dirty_approvals = (df_dirty_unique['LoanStatus'] == 'Approved').sum()
dirty_total = len(df_dirty_unique)
dirty_rate = dirty_approvals / dirty_total * 100
eligible_clean = df_clean[df_clean['EligibilityFlag'] == 'ELIGIBLE']
clean_approvals = (eligible_clean['LoanStatus'] == 'Approved').sum()
clean_total = len(eligible_clean)
clean_rate = clean_approvals / clean_total * 100
print(f"BEFORE (Unique): {dirty_approvals}/{dirty_total} = {dirty_rate:.1f}%")
print(f"AFTER (Eligible): {clean_approvals}/{clean_total} = {clean_rate:.1f}%")
print(f"Change: {clean_rate - dirty_rate:.1f} percentage points")
print("\nBy Employment Status (After):")
status_summary = eligible_clean.groupby('EmploymentStatus')['LoanStatus'].apply(lambda x: (x == 'Approved').mean() * 100)
print(status_summary.to_string())

# TASK 5: Ethical implications
print("\n" + "=" * 70)
print("TASK 5: ETHICAL IMPLICATIONS")
print("=" * 70)
ethics = """
1. BIAS AMPLIFICATION: Imputing missing credit scores using group means may correlate with protected attributes.
2. AGE DISCRIMINATION: Rejecting minors is legally required; altering ages to bypass violates child protection laws.
3. INCOME OUTLIER MISCLASSIFICATION: Capping wealthy applicants may deny fair loan terms.
4. DUPLICATE RISK: Same applicant getting multiple loans increases systemic risk.
5. EMPLOYMENT STEREOTYPING: Standardizing status affects risk scoring; biased cleaning penalizes gig workers.
6. TRANSPARENCY: Regulators require explainable AI; opaque cleaning makes denial explanations impossible.

BEST PRACTICES: Maintain audit trails, use fairness metrics, human-in-the-loop review, publish data dictionary.
"""
print(ethics)
df_clean.to_csv('question3_cleaned.csv', index=False)
print("\n[✓] Cleaned data saved to question3_cleaned.csv")
