import pandas as pd

# Read sales data
df = pd.read_csv('sales_data.csv')

# Create pivot table for max and min sale value by item
pivot_table = pd.pivot_table(df, values='Sale_amt', index='Item', aggfunc=['max', 'min'])

print("Pivot Table - Maximum and Minimum Sale Value by Item:")
print(pivot_table)