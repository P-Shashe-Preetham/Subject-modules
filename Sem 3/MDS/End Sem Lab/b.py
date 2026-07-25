import pandas as pd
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

print("Intercept =", model.intercept_)
print("Coefficients =", model.coef_)