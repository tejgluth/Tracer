# TASKS.md
# Claude writes here. Codex agents and Claude Code read from here.
# Format: each ## section is a self-contained task for one agent.
# Update this file each session. Agents pick up the latest version.

_Last updated: [Claude updates this each session]_

---

## AGENT 1 — Library scaffold (worktrees/scaffold)

**Goal**: Build the core Tracer library structure and public API.

**Complete these tasks in order:**

1. Implement `tracer/attribution.py` — the main public API:
   - `Tracer` class with `__init__(model_path, dataset, method="datainf")`  
   - `attribute(query: str) -> AttributionResult` — returns ranked training examples
   - `AttributionResult` dataclass: examples, scores, metadata
   - Full type hints, docstrings

2. Implement `tracer/config.py`:
   - `TracerConfig` dataclass with all configurable parameters
   - Sensible defaults for LoRA fine-tuned models
   - JSON serialization/deserialization

3. Implement `tracer/utils/gradient.py`:
   - `get_lora_gradients(model, input_ids) -> Dict[str, Tensor]`
   - Extract gradients only from LoRA adapter parameters (not frozen base)
   - Handle gradient checkpointing for memory efficiency

4. Write `tracer/__init__.py` with clean public exports

5. Write `pyproject.toml` with correct deps and metadata

**Do not implement backends yet — stub them as `raise NotImplementedError`.**

**Run after each file**: `python -m pytest tracer/tests/ -x -q`

Write results to `RESULTS.md` under "## Agent 1 Progress".

---

## AGENT 2 — Method backends (worktrees/backends)

**Goal**: Implement wrappers around existing TDA methods.

**Implement these backends in `tracer/backends/`:**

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

---

## AGENT 3 — Tests + DATE-LM benchmark (worktrees/tests)

**Goal**: Build test suite and evaluation harness.

**Tasks:**

1. Write `tracer/tests/test_attribution.py`:
   - Unit tests using TinyLlama (small, fast)
   - Test: attribution scores are not all zero
   - Test: removing highest-influence example changes prediction
   - Test: scores are reproducible across runs

2. Write `tracer/tests/test_backends.py`:
   - Test each backend produces valid score arrays
   - Test backends agree on sign (positive = helpful, negative = harmful)
   - Test LoRA gradient extraction works correctly

3. Write `tracer/evaluate/date_lm.py`:
   - Evaluation harness compatible with DATE-LM benchmark (Shi et al., 2025)
   - Load DATE-LM tasks: data_selection, toxicity_filtering, factual_attribution
   - Score Tracer methods against DATE-LM metrics
   - Paper: https://arxiv.org/abs/2410.05821

4. Write `tracer/evaluate/loo_validation.py`:
   - Leave-one-out validation: remove top-k influential examples, measure prediction change
   - Compare predicted influence vs actual change (Pearson correlation)
   - This is ground truth validation

Write results to `RESULTS.md` under "## Agent 3 Progress".

---

## RESEARCH — LoRA-IHVP derivation (Claude handles, not an agent)

**Current status**: Not started.

**Goal**: Derive closed-form or near-exact IHVP in LoRA parameter subspace,
tightening the approximation in DataInf (Kwon et al. 2024).

**Setup**: 
- LoRA parameterization: ΔW = BA where B ∈ ℝ^{d×r}, A ∈ ℝ^{r×k}, rank r << d,k
- Fine-tune loss: L(θ_base + ΔW) where only A,B are trained
- Influence function: I(z, z') = -∇_θ L(z')ᵀ H⁻¹ ∇_θ L(z)
- Key question: can we compute H⁻¹ exactly (not approximately) in the LoRA subspace?

**DataInf's approximation** (what we want to beat):
- Approximates H with block-diagonal Fisher
- Assumes independence between A and B matrices  ← this is where they're loose

**Next step for Claude**: Start derivation in research/derivation.md, Step 1.
