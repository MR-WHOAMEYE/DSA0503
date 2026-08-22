# ============================================================
# Tourism Data Analysis - Complete Starter Code
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
pd.set_option('display.max_columns', None)

# 1. Load & Explore
df = pd.read_csv("tourism_dataset.csv")
df['travel_date'] = pd.to_datetime(df['travel_date'])
df['year_month'] = df['travel_date'].dt.to_period('M').astype(str)
df['month'] = df['travel_date'].dt.month
df['year'] = df['travel_date'].dt.year

print("Shape:", df.shape)
print(df.head())
print("\nMissing values:\n", df.isnull().sum())
print("\nBasic stats:\n", df.describe().round(2))

# 2. Group by Destination and Accommodation Type
print("\n=== Performance by Destination ===")
dest_perf = df.groupby('destination').agg({
    'expenditure_usd': 'mean',
    'duration_days': 'mean',
    'tourist_rating': 'mean',
    'tourist_id': 'count'
}).round(2).rename(columns={'tourist_id': 'num_tourists'})
print(dest_perf.sort_values('expenditure_usd', ascending=False))

print("\n=== Performance by Accommodation ===")
acc_perf = df.groupby('accommodation_type').agg({
    'expenditure_usd': 'mean',
    'duration_days': 'mean',
    'tourist_rating': 'mean',
    'tourist_id': 'count'
}).round(2).rename(columns={'tourist_id': 'num_tourists'})
print(acc_perf.sort_values('tourist_rating', ascending=False))

# 3. Outliers in Expenditure and Duration
def detect_outliers(series):
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    return (series < (Q1 - 1.5*IQR)) | (series > (Q3 + 1.5*IQR))

df['exp_outlier'] = detect_outliers(df['expenditure_usd'])
df['dur_outlier'] = detect_outliers(df['duration_days'])

print(f"\nExpenditure Outliers: {df['exp_outlier'].sum()}")
print(f"Duration Outliers   : {df['dur_outlier'].sum()}")

print("\nTop Expenditure Outliers:")
print(df[df['exp_outlier']].nlargest(8, 'expenditure_usd')[['tourist_id', 'destination', 'accommodation_type', 'expenditure_usd', 'duration_days']])

# Boxplots
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.boxplot(data=df, x='accommodation_type', y='expenditure_usd', ax=axes[0])
axes[0].set_title('Expenditure by Accommodation')
axes[0].tick_params(axis='x', rotation=45)

sns.boxplot(data=df, x='destination', y='duration_days', ax=axes[1])
axes[1].set_title('Duration by Destination')
axes[1].tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig('tourism_fig1.png', dpi=300, bbox_inches='tight')
plt.show()

# 4. Relationships: Duration, Expenditure, Ratings
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='duration_days', y='expenditure_usd', hue='tourist_rating', size='tourist_rating',
                palette='viridis', alpha=0.7)
plt.title('Duration vs Expenditure (colored by Rating)')
plt.tight_layout()
plt.savefig('tourism_fig2.png', dpi=300, bbox_inches='tight')
plt.show()

corr = df[['duration_days', 'expenditure_usd', 'tourist_rating']].corr()
print("\nCorrelation Matrix:\n", corr.round(3))

plt.figure(figsize=(6, 5))
sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, fmt='.2f')
plt.title('Correlation: Duration - Expenditure - Rating')
plt.tight_layout()
plt.savefig('tourism_fig3.png', dpi=300, bbox_inches='tight')
plt.show()

# 5. Tourism Trends Over Time
monthly = df.groupby('year_month').agg({
    'tourist_id': 'count',
    'expenditure_usd': 'mean',
    'tourist_rating': 'mean'
}).reset_index().rename(columns={'tourist_id': 'num_tourists'})

fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
axes[0].plot(monthly['year_month'], monthly['num_tourists'], marker='o', color='steelblue')
axes[0].set_title('Number of Tourists Over Time')
axes[1].plot(monthly['year_month'], monthly['expenditure_usd'], marker='o', color='darkorange')
axes[1].set_title('Average Expenditure Over Time')
axes[2].plot(monthly['year_month'], monthly['tourist_rating'], marker='o', color='green')
axes[2].set_title('Average Rating Over Time')
for ax in axes:
    ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig('tourism_fig4.png', dpi=300, bbox_inches='tight')
plt.show()

# 6. Key Presentation Charts
plt.figure(figsize=(11, 5))
sns.barplot(data=dest_perf.reset_index().sort_values('expenditure_usd', ascending=False),
            x='destination', y='expenditure_usd')
plt.title('Average Expenditure by Destination')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('tourism_fig5.png', dpi=300, bbox_inches='tight')
plt.show()

plt.figure(figsize=(9, 5))
sns.barplot(data=acc_perf.reset_index().sort_values('tourist_rating', ascending=False),
            x='accommodation_type', y='tourist_rating')
plt.title('Average Rating by Accommodation Type')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('tourism_fig6.png', dpi=300, bbox_inches='tight')
plt.show()

# Destination × Accommodation heatmap (Rating)
pivot = df.pivot_table(values='tourist_rating', index='destination', columns='accommodation_type', aggfunc='mean')
plt.figure(figsize=(12, 7))
sns.heatmap(pivot, annot=True, fmt='.2f', cmap='YlGnBu')
plt.title('Average Rating: Destination × Accommodation')
plt.tight_layout()
plt.savefig('tourism_fig7.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n=== KEY INSIGHTS ===")
print(f"Highest spending destination : {dest_perf['expenditure_usd'].idxmax()}")
print(f"Best rated accommodation     : {acc_perf['tourist_rating'].idxmax()}")
print(f"Overall average rating       : {df['tourist_rating'].mean():.2f}")
print(f"Overall average stay         : {df['duration_days'].mean():.1f} days")