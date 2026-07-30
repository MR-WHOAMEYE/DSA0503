import pandas as pd

# Read sales data
df = pd.read_csv('sales_data.csv')

# Create pivot table for item wise units sold
pivot_table = pd.pivot_table(df, values='Units', index='Item', aggfunc='sum')

print("Pivot Table - Item Wise Units Sold:")
print(pivot_table)