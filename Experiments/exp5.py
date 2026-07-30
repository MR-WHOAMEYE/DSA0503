import pandas as pd
import matplotlib.pyplot as plt

# Read the stock data
df = pd.read_csv('alphabet_stock_data.csv', parse_dates=['Date'])

# Filter between two specific dates
start_date = '2021-01-04'
end_date = '2021-01-10'
mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
filtered_df = df.loc[mask]

# Create bar plot of trading volume
plt.figure(figsize=(10, 6))
plt.bar(filtered_df['Date'].dt.strftime('%Y-%m-%d'), filtered_df['Volume'], color='skyblue', edgecolor='black')

plt.title('Alphabet Inc. Trading Volume (Bar Plot)')
plt.xlabel('Date')
plt.ylabel('Volume')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()