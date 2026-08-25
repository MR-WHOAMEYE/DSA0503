import pandas as pd

df = pd.read_csv('school_data.csv')
print(df.groupby(['school_code', 'class']).size())
