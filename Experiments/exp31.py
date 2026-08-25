import numpy as np
import matplotlib.pyplot as plt

categories = ['A', 'B', 'C']
first = np.array([20, 35, 30])
second = np.array([15, 20, 25])
plt.bar(categories, first, yerr=[2, 3, 2], capsize=5, label='First')
plt.bar(categories, second, bottom=first, label='Second')
plt.ylabel('Value')
plt.title('Stacked Bar Plot with Error Bars')
plt.legend()
plt.show()
