# Agent 2 — Method Backends

You are a Codex CLI agent working in the `worktrees/backends` branch of the tracer-research repo.

## Goal
Implement wrappers around existing TDA methods.

## Implement these backends in `tracer/backends/`

1. `datainf.py` — DataInf (Kwon et al., 2024, ICLR)
   - Implement `DataInfBackend(TracerBackend)`
   - Fisher information approximation for LoRA
   - Key paper: https://arxiv.org/abs/2310.00902
   - Reference implementation: https://github.com/ykwon0407/DataInf

2. `trak.py` — TRAK (Park et al., 2023)
   - Implement `TRAKBackend(TracerBackend)`
   - Gradient projection via random subspace
   - Reference: https://github.com/MadryLab/trak

3. `representation.py` — Representation-based baseline
   - Cosine similarity in final hidden layer embedding space
   - Fast, no gradients needed
   - Use as sanity check / fast approximation

4. `base.py` — `TracerBackend` abstract base class:
   - `score(query_grads, train_grads) -> np.ndarray`
   - `precompute(dataset, model) -> None`
   - `save(path) / load(path)`

**Each backend must**: handle LoRA models specifically, accept HuggingFace model format.

Write results to `RESULTS.md` under "## Agent 2 Progress".
