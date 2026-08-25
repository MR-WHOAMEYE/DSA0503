import matplotlib.pyplot as plt

languages = ['Python', 'Java', 'C++', 'JavaScript', 'C#']
popularity = [30, 22, 18, 16, 14]
plt.bar(languages, popularity, color=['#3776ab', '#ed8b00', '#00599c', '#f7df1e', '#68217a'])
plt.ylabel('Popularity (%)')
plt.title('Languages with Individual Bar Colors')
plt.show()
