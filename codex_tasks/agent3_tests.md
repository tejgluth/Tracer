# Agent 3 — Tests + DATE-LM Benchmark

You are a Codex CLI agent working in the `worktrees/tests` branch of the tracer-research repo.

## Goal
Build test suite and evaluation harness.

## Tasks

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
