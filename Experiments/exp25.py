import matplotlib.pyplot as plt

x = [1, 2, 3, 4, 5]
plt.plot(x, [1, 4, 9, 16, 25], label='Squares', color='navy', linewidth=2)
plt.plot(x, [1, 8, 27, 64, 125], label='Cubes', color='tomato', linewidth=3)
plt.legend()
plt.title('Lines with Legends, Widths and Colors')
plt.show()
