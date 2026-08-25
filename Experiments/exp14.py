import pandas as pd

df = pd.read_csv('missing_values_raw.csv', keep_default_na=True)
df = df.replace(['?', '--'], pd.NA)
print(df)
