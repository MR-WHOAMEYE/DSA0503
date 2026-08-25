import matplotlib.pyplot as plt

mathematics = [85, 72, 90, 68, 78, 95]
science = [88, 75, 92, 70, 81, 91]
plt.scatter(mathematics, science, color='teal')
plt.xlabel('Mathematics Marks')
plt.ylabel('Science Marks')
plt.title('Mathematics and Science Marks')
plt.show()
