import pandas as pd

df = pd.read_csv('missing_values_data.csv')
print(df.isna())
