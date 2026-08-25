import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
plt.scatter(np.random.rand(50), np.random.rand(50))
plt.xlabel('X')
plt.ylabel('Y')
plt.title('Random Distribution Scatter Graph')
plt.show()
