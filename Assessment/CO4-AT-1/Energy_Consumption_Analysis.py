# ============================================================
# Energy Consumption Analysis - Complete Starter Code
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
pd.set_option('display.max_columns', None)

# 1. Load & Explore
df = pd.read_csv("energy_consumption_dataset.csv")
df['date'] = pd.to_datetime(df['date'])
df['year_month'] = df['date'].dt.to_period('M').astype(str)
df['month'] = df['date'].dt.month
df['year'] = df['date'].dt.year

print("Shape:", df.shape)
print(df.head())
print("\nMissing values:\n", df.isnull().sum())
print("\nBasic stats:\n", df.describe().round(2))

# 2. Group by Location and Appliance Type
print("\n=== Average Consumption by Location ===")
loc_perf = df.groupby('location')['energy_consumption_kwh'].agg(['mean', 'sum', 'count']).round(2)
print(loc_perf.sort_values('mean', ascending=False))

print("\n=== Average Consumption by Appliance ===")
app_perf = df.groupby('appliance_type')['energy_consumption_kwh'].agg(['mean', 'sum', 'count']).round(2)
print(app_perf.sort_values('mean', ascending=False))

print("\n=== Location × Appliance (Top combinations) ===")
combo = df.groupby(['location', 'appliance_type'])['energy_consumption_kwh'].mean().round(2).sort_values(ascending=False)
print(combo.head(15))

# 3. Detect Unusually High Energy Consumption (Outliers)
Q1 = df['energy_consumption_kwh'].quantile(0.25)
Q3 = df['energy_consumption_kwh'].quantile(0.75)
IQR = Q3 - Q1
upper_bound = Q3 + 1.5 * IQR

outliers = df[df['energy_consumption_kwh'] > upper_bound]
print(f"\nHigh Consumption Outliers: {len(outliers)}")
print(outliers.nlargest(10, 'energy_consumption_kwh')[['household_id', 'location', 'appliance_type', 'energy_consumption_kwh', 'peak_usage_kwh']])

# Boxplot
plt.figure(figsize=(12, 5))
sns.boxplot(data=df, x='appliance_type', y='energy_consumption_kwh')
plt.title('Energy Consumption by Appliance (Outliers Visible)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('energy_fig1.png', dpi=300, bbox_inches='tight')
plt.show()

# 4. Relationship: Appliance vs Total / Peak Usage
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='energy_consumption_kwh', y='peak_usage_kwh', hue='appliance_type', alpha=0.6)
plt.title('Energy Consumption vs Peak Usage')
plt.tight_layout()
plt.savefig('energy_fig2.png', dpi=300, bbox_inches='tight')
plt.show()

corr = df[['energy_consumption_kwh', 'peak_usage_kwh']].corr()
print("\nCorrelation:\n", corr.round(3))

# 5. Consumption Patterns Over Time
monthly = df.groupby('year_month')['energy_consumption_kwh'].mean().reset_index()

plt.figure(figsize=(14, 5))
plt.plot(monthly['year_month'], monthly['energy_consumption_kwh'], marker='o')
plt.title('Average Energy Consumption Over Time')
plt.xticks(rotation=45)
plt.ylabel('Avg kWh')
plt.tight_layout()
plt.savefig('energy_fig3.png', dpi=300, bbox_inches='tight')
plt.show()

# By Appliance over time (example for top appliances)
top_appliances = app_perf.sort_values('mean', ascending=False).head(4).index.tolist()
monthly_app = df[df['appliance_type'].isin(top_appliances)].groupby(['year_month', 'appliance_type'])['energy_consumption_kwh'].mean().reset_index()

plt.figure(figsize=(14, 6))
for app in top_appliances:
    temp = monthly_app[monthly_app['appliance_type'] == app]
    plt.plot(temp['year_month'], temp['energy_consumption_kwh'], marker='o', label=app)
plt.title('Consumption Trend - Top Appliances')
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('energy_fig4.png', dpi=300, bbox_inches='tight')
plt.show()

# 6. Key Charts for Presentation
plt.figure(figsize=(10, 5))
sns.barplot(x=loc_perf.sort_values('mean', ascending=False).index, 
            y=loc_perf.sort_values('mean', ascending=False)['mean'])
plt.title('Average Energy Consumption by Location')
plt.xticks(rotation=45)
plt.ylabel('Avg kWh')
plt.tight_layout()
plt.savefig('energy_fig5.png', dpi=300, bbox_inches='tight')
plt.show()

plt.figure(figsize=(10, 5))
sns.barplot(x=app_perf.sort_values('mean', ascending=False).index, 
            y=app_perf.sort_values('mean', ascending=False)['mean'])
plt.title('Average Energy Consumption by Appliance')
plt.xticks(rotation=45)
plt.ylabel('Avg kWh')
plt.tight_layout()
plt.savefig('energy_fig6.png', dpi=300, bbox_inches='tight')
plt.show()

# Heatmap
pivot = df.pivot_table(values='energy_consumption_kwh', index='location', columns='appliance_type', aggfunc='mean')
plt.figure(figsize=(14, 7))
sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlOrRd')
plt.title('Avg Consumption: Location × Appliance')
plt.tight_layout()
plt.savefig('energy_fig7.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n=== KEY INSIGHTS ===")
print(f"Highest consuming location : {loc_perf['mean'].idxmax()}")
print(f"Highest consuming appliance: {app_perf['mean'].idxmax()}")
print(f"Overall average consumption: {df['energy_consumption_kwh'].mean():.2f} kWh")