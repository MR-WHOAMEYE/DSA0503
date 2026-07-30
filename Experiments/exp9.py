import pandas as pd

# Read sales data
df = pd.read_csv('sales_data.csv')

# Create pivot table for total sale amount region wise, manager wise, salesman wise
pivot_table = pd.pivot_table(df, values='Sale_amt', index=['Region', 'Manager', 'SalesMan'], aggfunc='sum')

print("Pivot Table - Total Sale Amount (Region, Manager, Salesman Wise):")
print(pivot_table)