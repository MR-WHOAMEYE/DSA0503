import pandas as pd
import matplotlib.pyplot as plt

# Read the stock data
df = pd.read_csv('alphabet_stock_data.csv', parse_dates=['Date'])

# Filter between two specific dates
start_date = '2021-01-04'
end_date = '2021-01-10'
mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
filtered_df = df.loc[mask]

# Create line plot
plt.figure(figsize=(10, 6))
plt.plot(filtered_df['Date'], filtered_df['Open'], label='Open', marker='o')
plt.plot(filtered_df['Date'], filtered_df['High'], label='High', marker='o')
plt.plot(filtered_df['Date'], filtered_df['Low'], label='Low', marker='o')
plt.plot(filtered_df['Date'], filtered_df['Close'], label='Close', marker='o')

plt.title('Alphabet Inc. Stock Prices (Line Plot)')
plt.xlabel('Date')
plt.ylabel('Price (USD)')
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()