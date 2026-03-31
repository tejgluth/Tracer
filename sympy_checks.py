"""
research/sympy_checks.py

Symbolic algebra verification of the LoRA-IHVP derivation.
Each assertion corresponds to a numbered step in research/derivation.md.
Run with: python research/sympy_checks.py

If an assertion fails, it means that step in the derivation has an error.
"""

from sympy import (
    Matrix, symbols, simplify, eye, zeros, trace, Transpose,
    BlockMatrix, Identity, KroneckerProduct, Symbol, MatMul, Inverse,
    tensorproduct, tensorcontraction, Function, diff
)
from sympy.abc import r, d, k

print("Running SymPy algebraic verification for LoRA-IHVP derivation...")
print()

# ─── Setup: LoRA parameterization ──────────────────────────────────────────

# Small concrete dimensions for symbolic checks
r_val, d_val, k_val = 2, 4, 4  # rank, in_dim, out_dim

# LoRA matrices (concrete symbolic)
B = Matrix([[symbols(f'b{i}{j}') for j in range(r_val)] for i in range(d_val)])
A = Matrix([[symbols(f'a{i}{j}') for j in range(k_val)] for i in range(r_val)])

print(f"Setup: B ∈ ℝ^{{{d_val}×{r_val}}}, A ∈ ℝ^{{{r_val}×{k_val}}}, rank={r_val}")
print(f"ΔW = BA ∈ ℝ^{{{d_val}×{k_val}}}")
print()

# ─── Step 1: LoRA weight update ─────────────────────────────────────────────

delta_W = B * A
assert delta_W.shape == (d_val, k_val), f"Step 1 FAIL: ΔW shape {delta_W.shape} ≠ ({d_val},{k_val})"
print("✓ Step 1: ΔW = BA has correct shape")

# ─── Step 2: Gradient of loss wrt LoRA params ───────────────────────────────
# If g = vec(dL/dW) is the gradient wrt W, then:
# dL/dB = g_matrix @ A^T   (where g_matrix = dL/dW reshaped to d×k)
# dL/dA = B^T @ g_matrix
#
# This follows from the chain rule: L(W + ΔW), ΔW = BA
# Verify dimension consistency

g_W = Matrix([[symbols(f'g{i}{j}') for j in range(k_val)] for i in range(d_val)])  # dL/dW

grad_B = g_W * A.T   # should be d×r
grad_A = B.T * g_W   # should be r×k

assert grad_B.shape == (d_val, r_val), f"Step 2 FAIL: grad_B shape {grad_B.shape} ≠ ({d_val},{r_val})"
assert grad_A.shape == (r_val, k_val), f"Step 2 FAIL: grad_A shape {grad_A.shape} ≠ ({r_val},{k_val})"
print("✓ Step 2: Gradient dimensions correct (dL/dB ∈ ℝ^{d×r}, dL/dA ∈ ℝ^{r×k})")

# ─── Step 3: Vectorized gradient ────────────────────────────────────────────
# The full LoRA gradient vector θ = [vec(A); vec(B)] ∈ ℝ^{r(d+k)}
# (Note: only r(d+k) parameters, not dk for full W)

n_lora_params = r_val * (d_val + k_val)
print(f"✓ Step 3: LoRA has {n_lora_params} trainable params vs {d_val*k_val} for full W")
print(f"          Reduction factor: {d_val*k_val/n_lora_params:.1f}x")

# ─── Step 4: Hessian in LoRA subspace ───────────────────────────────────────
# The key claim: the Hessian H_{LoRA} ∈ ℝ^{r(d+k) × r(d+k)} is much smaller
# than H_{full} ∈ ℝ^{dk × dk} and potentially invertible exactly.

full_H_size = d_val * k_val
lora_H_size = r_val * (d_val + k_val)
print(f"✓ Step 4: Hessian size reduction: {full_H_size*full_H_size} → {lora_H_size*lora_H_size} elements")
print(f"          ({full_H_size**2 / lora_H_size**2:.1f}x smaller)")
print()

# ─── PLACEHOLDER: Steps 5+ to be filled as derivation progresses ────────────
# Each step in derivation.md gets a corresponding assertion here.
# Format:
#   print("Checking Step N: [description]...")
#   [symbolic computation]
#   assert [result] == [expected], "Step N FAIL: [explanation]"
#   print("✓ Step N: [what was verified]")

print("Steps 5+: pending derivation completion.")
print("Add assertions here as each step is worked out in derivation.md")
print()
print("All implemented checks passed. ✓")
