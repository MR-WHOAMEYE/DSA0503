# ============================================================
# Social Media Engagement Analysis - Complete Starter Code
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Optional: for interactive charts (uncomment if you have plotly)
# import plotly.express as px

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
pd.set_option('display.max_columns', None)

# ------------------------------------------------------------
# 1. Load the Dataset
# ------------------------------------------------------------
df = pd.read_csv("social_media_engagement_dataset.csv")

# Convert date column
df['posting_date'] = pd.to_datetime(df['posting_date'])
df['year_month'] = df['posting_date'].dt.to_period('M').astype(str)
df['month'] = df['posting_date'].dt.month
df['year'] = df['posting_date'].dt.year

print("Dataset Shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())
print("\nData Info:")
print(df.info())
print("\nMissing Values:\n", df.isnull().sum())
print("\nBasic Statistics:")
print(df.describe().round(2))

# ------------------------------------------------------------
# 2. Explore Platform & Post Type Performance
# ------------------------------------------------------------
print("\n" + "="*50)
print("Average Engagement by Platform")
print("="*50)
platform_perf = df.groupby('platform').agg({
    'likes': 'mean',
    'shares': 'mean',
    'comments': 'mean',
    'views': 'mean',
    'engagement_rate': 'mean'
}).round(2).sort_values('engagement_rate', ascending=False)
print(platform_perf)

print("\n" + "="*50)
print("Average Engagement by Post Type")
print("="*50)
posttype_perf = df.groupby('post_type').agg({
    'engagement_rate': 'mean',
    'views': 'mean',
    'likes': 'mean'
}).round(2).sort_values('engagement_rate', ascending=False)
print(posttype_perf)

print("\n" + "="*50)
print("Platform × Post Type (Top Combinations)")
print("="*50)
combo = df.groupby(['platform', 'post_type'])['engagement_rate'].mean().round(2).sort_values(ascending=False)
print(combo.head(15))

# ------------------------------------------------------------
# 3. Relationship between Views and Engagement
# ------------------------------------------------------------
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='views', y='engagement_rate', hue='platform', alpha=0.6)
plt.title('Views vs Engagement Rate by Platform')
plt.xlabel('Views')
plt.ylabel('Engagement Rate (%)')
plt.xscale('log')  # better visualization
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig('social_fig1.png', dpi=300, bbox_inches='tight')
plt.show()

# Correlation
corr = df[['views', 'likes', 'shares', 'comments', 'engagement_rate']].corr()
print("\nCorrelation Matrix:")
print(corr.round(3))

plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, fmt='.2f')
plt.title('Correlation Heatmap')
plt.tight_layout()
plt.savefig('social_fig2.png', dpi=300, bbox_inches='tight')
plt.show()

# ------------------------------------------------------------
# 4. Detect Unusual Engagement (Outliers)
# ------------------------------------------------------------
# Using IQR method on engagement_rate
Q1 = df['engagement_rate'].quantile(0.25)
Q3 = df['engagement_rate'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = df[(df['engagement_rate'] < lower_bound) | (df['engagement_rate'] > upper_bound)]
print(f"\nNumber of Outliers (IQR method): {len(outliers)}")
print("\nTop High Engagement Outliers:")
print(outliers.nlargest(10, 'engagement_rate')[['post_id', 'platform', 'post_type', 'views', 'engagement_rate']])

# Boxplot
plt.figure(figsize=(12, 5))
sns.boxplot(data=df, x='platform', y='engagement_rate')
plt.title('Engagement Rate Distribution by Platform (Outliers Visible)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('social_fig3.png', dpi=300, bbox_inches='tight')
plt.show()

# ------------------------------------------------------------
# 5. Engagement Over Time
# ------------------------------------------------------------
monthly = df.groupby('year_month')['engagement_rate'].mean().reset_index()
monthly = monthly.sort_values('year_month')

plt.figure(figsize=(14, 5))
plt.plot(monthly['year_month'], monthly['engagement_rate'], marker='o', linewidth=2)
plt.title('Average Engagement Rate Over Time')
plt.xlabel('Year-Month')
plt.ylabel('Avg Engagement Rate (%)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('social_fig4.png', dpi=300, bbox_inches='tight')
plt.show()

# By Platform over time
monthly_platform = df.groupby(['year_month', 'platform'])['engagement_rate'].mean().reset_index()

plt.figure(figsize=(14, 6))
for platform in df['platform'].unique():
    temp = monthly_platform[monthly_platform['platform'] == platform]
    plt.plot(temp['year_month'], temp['engagement_rate'], marker='o', label=platform, alpha=0.8)
plt.title('Engagement Rate Trend by Platform')
plt.xlabel('Year-Month')
plt.ylabel('Avg Engagement Rate (%)')
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('social_fig5.png', dpi=300, bbox_inches='tight')
plt.show()

# ------------------------------------------------------------
# 6. Best Performing Content (Key Insight Charts)
# ------------------------------------------------------------
# Top platforms
plt.figure(figsize=(10, 5))
platform_avg = df.groupby('platform')['engagement_rate'].mean().sort_values(ascending=False)
sns.barplot(x=platform_avg.index, y=platform_avg.values)
plt.title('Average Engagement Rate by Platform')
plt.ylabel('Engagement Rate (%)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('social_fig6.png', dpi=300, bbox_inches='tight')
plt.show()

# Top post types
plt.figure(figsize=(10, 5))
posttype_avg = df.groupby('post_type')['engagement_rate'].mean().sort_values(ascending=False)
sns.barplot(x=posttype_avg.index, y=posttype_avg.values)
plt.title('Average Engagement Rate by Post Type')
plt.ylabel('Engagement Rate (%)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('social_fig7.png', dpi=300, bbox_inches='tight')
plt.show()

# Heatmap: Platform vs Post Type
pivot = df.pivot_table(values='engagement_rate', index='platform', columns='post_type', aggfunc='mean')
plt.figure(figsize=(12, 6))
sns.heatmap(pivot, annot=True, fmt='.2f', cmap='YlGnBu')
plt.title('Average Engagement Rate: Platform × Post Type')
plt.tight_layout()
plt.savefig('social_fig8.png', dpi=300, bbox_inches='tight')
plt.show()

# ------------------------------------------------------------
# 7. Final Summary Insights
# ------------------------------------------------------------
print("\n" + "="*60)
print("KEY INSIGHTS SUMMARY")
print("="*60)

best_platform = platform_avg.idxmax()
best_posttype = posttype_avg.idxmax()
best_combo = combo.idxmax()

print(f"• Best Platform by Engagement Rate : {best_platform} ({platform_avg.max():.2f}%)")
print(f"• Best Post Type by Engagement Rate: {best_posttype} ({posttype_avg.max():.2f}%)")
print(f"• Best Combination                 : {best_combo[0]} + {best_combo[1]} ({combo.max():.2f}%)")
print(f"• Total Posts Analyzed             : {len(df)}")
print(f"• Date Range                       : {df['posting_date'].min().date()} to {df['posting_date'].max().date()}")
print(f"• Overall Average Engagement Rate  : {df['engagement_rate'].mean():.2f}%")

print("\nAnalysis Complete!")