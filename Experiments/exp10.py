import pandas as pd
import numpy as np

# Create DataFrame with random values (10 rows, 4 columns)
np.random.seed(42)
df = pd.DataFrame(np.random.randn(10, 4), columns=['A', 'B', 'C', 'D'])

print("Original DataFrame:")
print(df)
print("\nStyled DataFrame (Negative=Red, Positive=Black):")

# Function to apply color
def color_numbers(val):
    color = 'red' if val < 0 else 'black'
    return f'color: {color}'

# Apply styling
styled_df = df.style.map(color_numbers)
styled_df