import matplotlib.pyplot as plt

figure, axes = plt.subplots(2, 2, figsize=(8, 6))
axes[0, 0].plot([1, 2, 3], [1, 4, 9])
axes[0, 1].bar(['A', 'B', 'C'], [4, 7, 3])
axes[1, 0].scatter([1, 2, 3], [3, 1, 2])
axes[1, 1].pie([30, 45, 25], labels=['A', 'B', 'C'])
figure.tight_layout()
plt.show()
