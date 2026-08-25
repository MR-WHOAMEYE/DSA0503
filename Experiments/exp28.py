import matplotlib.pyplot as plt

languages = ['Python', 'Java', 'C++', 'JavaScript', 'C#']
popularity = [30, 22, 18, 16, 14]
plt.barh(languages, popularity, color='steelblue')
plt.xlabel('Popularity (%)')
plt.title('Popularity of Programming Languages')
plt.show()
