import matplotlib.pyplot as plt

groups = {'Group A': ([55, 60, 65], [160, 165, 170]), 'Group B': ([50, 58, 63], [155, 162, 168]), 'Group C': ([62, 68, 72], [170, 175, 180])}
for name, (weights, heights) in groups.items():
    plt.scatter(weights, heights, label=name)
plt.xlabel('Weight (kg)')
plt.ylabel('Height (cm)')
plt.title('Weights and Heights by Group')
plt.legend()
plt.show()
