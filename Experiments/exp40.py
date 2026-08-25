import pandas as pd

df = pd.read_csv('exam_data.csv', index_col='index')
print(df[['name', 'score']])
