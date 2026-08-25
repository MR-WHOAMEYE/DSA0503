import pandas as pd

df = pd.read_csv('exam_data.csv')
print(df['name'].str.find('a'))
