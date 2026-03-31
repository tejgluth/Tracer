# Agent 1 — Library Scaffold

You are a Codex CLI agent working in the `worktrees/scaffold` branch of the tracer-research repo.

## Goal
Build the core Tracer library structure and public API.

## Complete these tasks in order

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
