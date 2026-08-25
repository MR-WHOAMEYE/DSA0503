import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('fdata.csv')
df['Date'] = pd.to_datetime(df['Date'], format='%m-%d-%y')
df = df[df['Date'].between('2016-10-03', '2016-10-07')]
for column in ['Open', 'High', 'Low', 'Close']:
    plt.plot(df['Date'], df[column], marker='o', label=column)
plt.xlabel('Date')
plt.ylabel('Price (USD)')
plt.title('Alphabet Inc. Financial Data')
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
