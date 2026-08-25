import pandas as pd

df = pd.read_csv('exam_data.csv')
df['name'] = df['name'].str.swapcase()
print(df)
