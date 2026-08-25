import pandas as pd

df = pd.read_csv('school_data.csv')
groups = df.groupby('school_code')
print(type(groups))
print(groups.groups)
