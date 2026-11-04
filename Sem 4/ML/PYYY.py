import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

np.random.seed(0)
X = np.linspace(-5, 5, 100)
y = X ** 2 + np.random.normal(0, 4, size=100)

X_train, X_test, y_train, y_test = train_test_split(X.reshape(-1, 1), y, test_size=0.2, random_state=42)