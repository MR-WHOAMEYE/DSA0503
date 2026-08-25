import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
plt.scatter(np.random.rand(50), np.random.rand(50), facecolors='none', edgecolors='blue')
plt.title('Scatter Plot with Empty Circles')
plt.show()
