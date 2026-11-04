import numpy as np
from sklearn.linear_model import LinearRegression

X = np.array([[1], [2], [3], [4], [5]])
y = np.array([2, 4, 6, 8, 10])

model = LinearRegression()
model.fit(X, y)

x_new = np.array([[6]])
prediction = model.predict(x_new)      

print(prediction)  # Output: [12.]