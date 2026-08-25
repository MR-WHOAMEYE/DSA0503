import matplotlib.pyplot as plt
import pandas as pd

data = pd.read_csv('test.txt', sep=r'\s+', names=['x', 'y'])
plt.plot(data['x'], data['y'], marker='o')
plt.xlabel('X values')
plt.ylabel('Y values')
plt.title('Sample Graph')
plt.show()
