import pandas as pd
import matplotlib.pyplot as plt

days = [2,4,5,6,8]
tests = [3,5,6,7,9]
cost = [35,52,60,74,90]

plt.scatter(days, cost)
plt.xlabel("Treatment Days")
plt.ylabel("Treatment Cost (₹ Thousands)")
plt.title("Treatment Days vs Cost")
plt.show()

plt.scatter(tests, cost)
plt.xlabel("Diagnostic Tests")
plt.ylabel("Treatment Cost (₹ Thousands)")
plt.title("Diagnostic Tests vs Cost")
plt.show()