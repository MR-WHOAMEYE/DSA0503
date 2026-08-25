import numpy as np
import matplotlib.pyplot as plt

groups = ['A', 'B', 'C', 'D']
male = [75, 68, 82, 71]
female = [80, 74, 78, 85]
positions = np.arange(len(groups))
width = 0.35
plt.bar(positions - width / 2, male, width, label='Male')
plt.bar(positions + width / 2, female, width, label='Female')
plt.xticks(positions, groups)
plt.ylabel('Score')
plt.title('Scores by Group and Gender')
plt.legend()
plt.show()
