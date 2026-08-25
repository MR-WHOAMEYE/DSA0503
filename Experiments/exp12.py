import numpy as np
import pandas as pd

np.random.seed(42)
df = pd.DataFrame(np.random.randn(10, 4), columns=list('ABCD'))
df.iloc[[1, 4, 9], [1, 2, 3]] = np.nan
print(df)
styled_df = df.style.set_properties(**{'background-color': 'black', 'color': 'yellow'})
styled_df
