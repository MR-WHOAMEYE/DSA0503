import pandas as pd
import matplotlib.pyplot as plt

# Read the stock data
df = pd.read_csv('alphabet_stock_data.csv', parse_dates=['Date'])

# Filter between two specific dates
start_date = '2021-01-04'
end_date = '2021-01-15'
mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
filtered_df = df.loc[mask]

# Create scatter plot
plt.figure(figsize=(10, 6))
plt.scatter(filtered_df['Volume'], filtered_df['Close'], color='red', s=100, alpha=0.7, edgecolors='black')

plt.title('Alphabet Inc. Trading Volume vs Close Price (Scatter Plot)')
plt.xlabel('Trading Volume')
plt.ylabel('Close Price (USD)')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()