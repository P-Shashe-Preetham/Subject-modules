import numpy as np

# ─────────────────────────────────────────────
#  Neural Network – Student Success Score
# ─────────────────────────────────────────────
# Architecture
#   Input  layer : 3 neurons  (x1, x2, x3)
#   Hidden layer 1: 2 neurons  (ReLU)
#   Hidden layer 2: 2 neurons  (ReLU)
#   Output layer  : 1 neuron   (linear)
# ─────────────────────────────────────────────

# ── Activation function ──────────────────────
def relu(z):
    """ReLU: max(0, z)  applied element-wise."""
    return np.maximum(0, z)

# ── Network parameters ───────────────────────

# Input vector  [x1=7, x2=6, x3=8]
X = np.array([7, 6, 8], dtype=float)

# Hidden Layer 1
W1 = np.array([[0.4, 0.5, 0.1],
               [0.3, 0.4, 0.2]], dtype=float)   # shape (2, 3)
b1 = np.array([0.6, 0.4], dtype=float)          # shape (2,)

# Hidden Layer 2
W2 = np.array([[0.5, 0.3],
               [0.4, 0.6]], dtype=float)         # shape (2, 2)
b2 = np.array([0.3, 0.2], dtype=float)          # shape (2,)

# Output Layer
W3 = np.array([0.6, 0.4], dtype=float)          # shape (2,)
b3 = 0.5                                         # scalar

# ── Forward pass ─────────────────────────────

# Hidden Layer 1
Z1 = W1 @ X + b1          # pre-activation
A1 = relu(Z1)              # post-activation

# Hidden Layer 2
Z2 = W2 @ A1 + b2         # pre-activation
A2 = relu(Z2)              # post-activation

# Output Layer (no activation – raw regression output)
Z3 = W3 @ A2 + b3         # scalar output
output = Z3                # student success score

# ── Results ──────────────────────────────────
print("=" * 45)
print("   Student Success Score – Neural Network")
print("=" * 45)
print(f"\nInput vector (X)       : {X}")
print()
print("── Hidden Layer 1 ──────────────────────")
print(f"  Pre-activation  (Z1) : {Z1}")
print(f"  Post-activation (A1) : {A1}")
print()
print("── Hidden Layer 2 ──────────────────────")
print(f"  Pre-activation  (Z2) : {Z2}")
print(f"  Post-activation (A2) : {A2}")
print()
print("── Output Layer ─────────────────────────")
print(f"  Pre-activation  (Z3) : {Z3:.4f}")
print()
print(f"  ✅ Student Success Score : {output:.4f}")
print("=" * 45)
