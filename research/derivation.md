# LoRA-IHVP Derivation
# Exact Inverse-Hessian-Vector Product in the LoRA Parameter Subspace

**Status**: In progress  
**Goal**: Derive a closed-form or exact IHVP for LoRA fine-tuned LLMs,  
tightening the approximation error in DataInf (Kwon et al., 2024).

---

## Background and Motivation

The influence function for training example z on test point z' is:

```
I(z, z') = -∇_θ L(z')ᵀ · H_θ⁻¹ · ∇_θ L(z)
```

Where:
- `∇_θ L(z)` = gradient of the loss on training example z
- `H_θ` = Hessian of the total training loss w.r.t. model parameters θ
- `H_θ⁻¹` = inverse Hessian (the IHVP problem)

**The core problem**: For a 7B parameter model, H_θ is a 7B×7B matrix.
Storing it requires 49 quintillion floats. Computing its inverse is intractable.

**The LoRA opportunity**: When fine-tuning with LoRA, we only train:
- Matrix A ∈ ℝ^{r×k} (rank-r "down" projection)
- Matrix B ∈ ℝ^{d×r} (rank-r "up" projection)
- Weight update: ΔW = BA ∈ ℝ^{d×k}
- Total trainable parameters: r(d+k) instead of dk

For a 7B model with rank-16 LoRA, this reduces the parameter space
from ~7B to ~20-50M. The Hessian in this subspace is tractable.

---

## Setup and Notation

Let:
- `θ = (vec(A), vec(B)) ∈ ℝ^{r(d+k)}` — vectorized LoRA parameters
- `W = W_0 + BA` — full weight matrix (W_0 frozen, BA trainable)
- `L(z; θ)` — loss on example z as a function of LoRA params
- `n` — number of training examples
- `H = (1/n) Σ_i ∇²_θ L(z_i; θ)` — Hessian of average training loss

**DataInf's approach**: Approximate H with:
```
H ≈ (1/n) Σ_i ∇_θ L(z_i) ∇_θ L(z_i)ᵀ    (Fisher approximation)
```
Then exploit LoRA structure to compute the inverse efficiently.

**DataInf's approximation error**: They additionally assume independence 
between gradients w.r.t. A and gradients w.r.t. B. This is the step we want to remove.

---

## Step 1: Gradient Structure in LoRA

The gradient of L w.r.t. full weight W is:
```
G_W = dL/dW ∈ ℝ^{d×k}
```

By the chain rule through ΔW = BA:
```
dL/dB = G_W · Aᵀ ∈ ℝ^{d×r}     ... (1.1)
dL/dA = Bᵀ · G_W ∈ ℝ^{r×k}     ... (1.2)
```

The full LoRA gradient vector is:
```
∇_θ L = [vec(dL/dA); vec(dL/dB)] ∈ ℝ^{r(d+k)}
```

**Verified by**: research/sympy_checks.py Step 2 ✓

---

## Step 2: Hessian Block Structure

The Hessian H ∈ ℝ^{r(d+k) × r(d+k)} has block structure:

```
H = | H_AA  H_AB |
    | H_BA  H_BB |
```

Where:
- `H_AA = d²L/dA dAᵀ ∈ ℝ^{rk × rk}`
- `H_BB = d²L/dB dBᵀ ∈ ℝ^{rd × rd}`  
- `H_AB = d²L/dA dBᵀ ∈ ℝ^{rk × rd}` (off-diagonal — this is what DataInf sets to 0)

**DataInf's approximation**: Set H_AB = H_BA = 0.
This decouples the A and B Hessians and makes inversion trivial.

**Our goal**: Keep H_AB and derive the exact block matrix inverse.

---

## Step 3: Block Matrix Inverse

For a block matrix:
```
M = | P  Q |
    | R  S |
```

The Schur complement formula gives:
```
M⁻¹ = | (P - QS⁻¹R)⁻¹           -(P - QS⁻¹R)⁻¹ QS⁻¹  |
      | -S⁻¹R(P - QS⁻¹R)⁻¹      S⁻¹ + S⁻¹R(P - QS⁻¹R)⁻¹ QS⁻¹ |
```

Where `(P - QS⁻¹R)` is the Schur complement of S in M.

Applied to our Hessian:
```
H⁻¹ = | (H_AA - H_AB H_BB⁻¹ H_BA)⁻¹                         ... |
      | ...                                                     ... |
```

**The Schur complement**: `Σ_A = H_AA - H_AB H_BB⁻¹ H_BA`

This is r k × r k dimensional — tractable for small r.

---

## Step 4: Computing H_AA and H_BB via Fisher

_[Next step to be derived — compute the individual diagonal blocks using Fisher approximation of the Hessian, then plug into Schur complement formula above.]_

---

## Open Questions

1. Are H_AA and H_BB individually invertible? Under what conditions?
2. How large is the correction term (H_AB H_BB⁻¹ H_BA) vs the DataInf result?
3. Can we compute the Schur complement efficiently without materializing the full H_AB?
4. What's the error bound compared to LOO ground truth?

---

## References

1. Koh & Liang (2017) — "Understanding Black-box Predictions via Influence Functions"  
   https://arxiv.org/abs/1703.04730

2. Kwon et al. (2024) — "DataInf: Efficiently Estimating Data Influence in LoRA-tuned LLMs and Diffusion Models" (ICLR 2024)  
   https://arxiv.org/abs/2310.00902

3. Park et al. (2023) — "TRAK: Attributing Model Behavior at Scale"  
   https://arxiv.org/abs/2303.14186

4. Shi et al. (2025) — "DATE-LM: A Benchmark for Data Attribution in LLMs" (NeurIPS 2025)  
   https://arxiv.org/abs/2410.05821

5. "Do Influence Functions Work on Large Language Models?" (EMNLP 2025)
