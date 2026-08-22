#!/usr/bin/env python3
"""Question 2: Hospital Patient Records Dataset"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('question2_data.csv')
print("=" * 70)
print("QUESTION 2: HOSPITAL PATIENT RECORDS")
print("=" * 70)
print("\n--- ORIGINAL DATA ---")
print(df.to_string())

# TASK 1: Detect inconsistencies
print("\n" + "=" * 70)
print("TASK 1: INCONSISTENCIES & ANOMALIES DETECTION")
print("=" * 70)
anomalies = []
missing_pid = df['PatientID'].isna() | (df['PatientID'].astype(str).str.upper() == 'NULL')
anomalies.append({'Anomaly': 'Missing Patient IDs', 'Category': 'Completeness', 'Count': missing_pid.sum(), 'Impact': 'Cannot track patient history'})
dup_count = df.duplicated().sum()
anomalies.append({'Anomaly': 'Duplicate Records', 'Category': 'Uniqueness', 'Count': dup_count, 'Impact': 'Inflates admission counts'})
df_temp = df.copy()
df_temp['AdmissionDate'] = pd.to_datetime(df_temp['AdmissionDate'], format='%d-%m-%Y', errors='coerce')
df_temp['DischargeDate'] = pd.to_datetime(df_temp['DischargeDate'], format='%d-%m-%Y', errors='coerce')
invalid_stay = (df_temp['DischargeDate'] < df_temp['AdmissionDate']).sum()
anomalies.append({'Anomaly': 'Discharge Before Admission', 'Category': 'Temporal Validity', 'Count': invalid_stay, 'Impact': 'Negative stay duration'})
null_cost = df['TreatmentCost'].isna() | (df['TreatmentCost'].astype(str).str.upper() == 'NULL')
anomalies.append({'Anomaly': 'Null Treatment Costs', 'Category': 'Completeness', 'Count': null_cost.sum(), 'Impact': 'Cannot calculate revenue'})
diagnoses = df['Diagnosis'].dropna().unique()
anomalies.append({'Anomaly': 'Inconsistent Diagnosis Names', 'Category': 'Consistency', 'Count': len(diagnoses), 'Details': str(list(diagnoses)), 'Impact': 'Same disease split across categories'})
bad_age = ((df['Age'] > 120) | (df['Age'] <= 0) | (df['Age'].isna())).sum()
anomalies.append({'Anomaly': 'Unrealistic/Missing Ages', 'Category': 'Validity', 'Count': bad_age, 'Impact': 'Risk stratification fails'})
anomalies.append({'Anomaly': 'Multiple Date Formats', 'Category': 'Consistency', 'Count': 'All rows', 'Impact': 'Date sorting fails'})
anomalies_df = pd.DataFrame(anomalies)
print(anomalies_df.to_string(index=False))

# TASK 2: Rules for missing/invalid values
print("\n" + "=" * 70)
print("TASK 2: RULES FOR MISSING & INVALID VALUES")
print("=" * 70)
rules = """
RULE 1: Missing Patient IDs -> Assign AUTO_001, AUTO_002...
RULE 2: Duplicate Records -> Keep first, drop duplicates
RULE 3: Invalid Date Sequences -> Swap dates if typo
RULE 4: Null Treatment Costs -> Impute using median for same Diagnosis
RULE 5: Unrealistic Ages -> Impute with median age of same diagnosis group
RULE 6: Date Standardization -> Parse to datetime64, format YYYY-MM-DD
"""
print(rules)

# TASK 3: Standardize diagnosis names
print("=" * 70)
print("TASK 3: DIAGNOSIS NAME STANDARDIZATION")
print("=" * 70)
df_clean = df.copy()
diagnosis_mapping = {'diabetes': 'Diabetes', 'Diabtes': 'Diabetes', 'Diabetes': 'Diabetes', 'Hypertension': 'Hypertension', 'HYPERTENSION': 'Hypertension', 'Asthma': 'Asthma'}
print("Original:", df_clean['Diagnosis'].unique())
df_clean['Diagnosis'] = df_clean['Diagnosis'].map(diagnosis_mapping)
print("Standardized:", df_clean['Diagnosis'].unique())

# Apply all cleaning
null_pid = df_clean['PatientID'].isna() | (df_clean['PatientID'].astype(str).str.upper() == 'NULL')
for i, idx in enumerate(df_clean[null_pid].index):
    df_clean.at[idx, 'PatientID'] = f'AUTO_{i+1:03d}'
print(f"[✓] Fixed {null_pid.sum()} missing PatientIDs")
df_clean = df_clean.drop_duplicates().reset_index(drop=True)
print("[✓] Removed duplicates")
df_clean['AdmissionDate'] = pd.to_datetime(df_clean['AdmissionDate'], format='%d-%m-%Y', errors='coerce')
df_clean['DischargeDate'] = pd.to_datetime(df_clean['DischargeDate'], format='%d-%m-%Y', errors='coerce')
invalid_dates = df_clean['DischargeDate'] < df_clean['AdmissionDate']
for idx in df_clean[invalid_dates].index:
    df_clean.at[idx, 'AdmissionDate'], df_clean.at[idx, 'DischargeDate'] = df_clean.at[idx, 'DischargeDate'], df_clean.at[idx, 'AdmissionDate']
print(f"[✓] Swapped {invalid_dates.sum()} invalid date pairs")
df_clean['StayDuration'] = (df_clean['DischargeDate'] - df_clean['AdmissionDate']).dt.days
median_age = df_clean.loc[(df_clean['Age'] > 0) & (df_clean['Age'] <= 120), 'Age'].median()
df_clean['Age'] = df_clean['Age'].apply(lambda x: median_age if pd.isna(x) or x <= 0 or x > 120 else x)
print(f"[✓] Fixed invalid ages with median: {median_age}")
df_clean['TreatmentCost'] = pd.to_numeric(df_clean['TreatmentCost'], errors='coerce')
for diag in df_clean['Diagnosis'].unique():
    if pd.isna(diag): continue
    mask = (df_clean['Diagnosis'] == diag) & (df_clean['TreatmentCost'].isna())
    median_cost = df_clean[df_clean['Diagnosis'] == diag]['TreatmentCost'].median()
    df_clean.loc[mask, 'TreatmentCost'] = median_cost
print("[✓] Imputed missing TreatmentCosts by Diagnosis median")
print("\n--- CLEANED DATA ---")
print(df_clean.to_string())

# TASK 4: Impact on avg cost and stay
print("\n" + "=" * 70)
print("TASK 4: IMPACT ON AVG TREATMENT COST & HOSPITAL STAY")
print("=" * 70)
df_dirty = df.copy()
df_dirty['TreatmentCost'] = pd.to_numeric(df_dirty['TreatmentCost'], errors='coerce')
df_dirty['AdmissionDate'] = pd.to_datetime(df_dirty['AdmissionDate'], format='%d-%m-%Y', errors='coerce')
df_dirty['DischargeDate'] = pd.to_datetime(df_dirty['DischargeDate'], format='%d-%m-%Y', errors='coerce')
df_dirty['StayDuration'] = (df_dirty['DischargeDate'] - df_dirty['AdmissionDate']).dt.days
print("BEFORE CLEANING:")
print(f"  Avg Treatment Cost: {df_dirty['TreatmentCost'].mean():.2f}")
print(f"  Avg Stay Duration:  {df_dirty['StayDuration'].mean():.2f} days")
print("\nAFTER CLEANING:")
print(f"  Avg Treatment Cost: {df_clean['TreatmentCost'].mean():.2f}")
print(f"  Avg Stay Duration:  {df_clean['StayDuration'].mean():.2f} days")
print("\nBy Diagnosis (After):")
summary = df_clean.groupby('Diagnosis').agg({'TreatmentCost': 'mean', 'StayDuration': 'mean', 'PatientID': 'count'}).rename(columns={'PatientID': 'Count'})
print(summary.to_string())

# TASK 5: Data governance
print("\n" + "=" * 70)
print("TASK 5: DATA GOVERNANCE RECOMMENDATIONS")
print("=" * 70)
governance = """
1. INPUT VALIDATION: Mandatory PatientID, age range 0-120, discharge >= admission
2. CONTROLLED VOCABULARIES: Master Diagnosis Code table (ICD-10)
3. DEDUPLICATION: Composite unique key on (PatientID, AdmissionDate, Diagnosis)
4. DATA QUALITY DASHBOARD: Monitor completeness, validity, uniqueness
5. ROLE-BASED ACCESS: Restrict write access; maintain audit logs
6. TRAINING: SOPs for patient registration and data entry
"""
print(governance)
df_clean.to_csv('question2_cleaned.csv', index=False)
print("\n[✓] Cleaned data saved to question2_cleaned.csv")
