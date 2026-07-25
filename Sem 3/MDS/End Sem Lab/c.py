import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

X = [
    [2,3],
    [4,5],
    [5,6],
    [6,7],
    [8,9]
]

Y = [35,52,60,74,90]

model = LinearRegression()
model.fit(X,Y)

pred = model.predict(X)

plt.plot(Y, label="Actual", marker='o')
plt.plot(pred, label="Predicted", marker='s')

plt.xlabel("Patient")
plt.ylabel("Treatment Cost (₹ Thousands)")
plt.title("Actual vs Predicted Treatment Cost")
plt.legend()
plt.show()