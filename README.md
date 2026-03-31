# Tracer Research System

> Training Data Attribution for fine-tuned LLMs — research infrastructure running on DGX Spark.

## What this repo is

This is the full research + library development system for Tracer, an open-source Python library
that answers "which training examples caused this model behavior?" for any fine-tuned LLM.

It contains:
- **The Tracer library** (being built) — `tracer/`
- **Research infrastructure** — math derivations, Lean 4 proofs, SymPy verification
- **Orchestration system** — Claude Code + Codex CLI agents running in parallel
- **Experiment harness** — LoRA fine-tuning + influence score validation on GPU
- **Automated verification** — Gemini API cross-checks, SymPy algebraic checks

## Quick start on DGX Spark

```bash
git clone https://github.com/YOUR_USERNAME/tracer-research
cd tracer-research
cp .env.example .env          # fill in your API keys
chmod +x scripts/setup.sh
./scripts/setup.sh            # installs everything
python orchestrate.py         # starts the agent system
```

## System architecture

```
You (director, via Claude claude.ai)
  └── Claude Code (orchestrator on Spark)
        ├── Codex CLI agent 1  →  tracer/ library scaffolding
        ├── Codex CLI agent 2  →  method backends (DataInf, TRAK, AirRep)
        ├── Codex CLI agent 3  →  tests + DATE-LM benchmark harness
        ├── verify.py          →  Gemini API + SymPy cross-checks
        └── experiments/       →  overnight GPU validation runs
```

## Key files

| File | Purpose |
|---|---|
| `TASKS.md` | Claude writes task specs here; agents read from it |
| `RESULTS.md` | Agents write results here; you read each morning |
| `orchestrate.py` | Spawns and manages Codex workers |
| `verify.py` | Runs Gemini + SymPy verification on derivations |
| `research/derivation.md` | The LoRA-IHVP math derivation (in progress) |
| `experiments/compare_methods.py` | Nightly GPU comparison runs |

## Research goal

Derive a closed-form or near-exact Inverse-Hessian-Vector Product (IHVP) for
LoRA fine-tuned models, tightening the approximation in DataInf (Kwon et al., 2024).

The key insight: LoRA constrains the parameter update to ΔW = BA where rank r << d.
This dramatically reduces the effective Hessian dimensionality, potentially making
exact IHVP tractable in the adapter subspace.

## Papers to read first

- Koh & Liang (2017) — original influence functions
- Kwon et al. (2024) — DataInf (ICLR 2024), the direct predecessor
- Park et al. (2023) — TRAK
- Shi et al. (2025) — DATE-LM benchmark (NeurIPS 2025)
- "Do Influence Functions Work on Large Language Models?" (EMNLP 2025)
