# AGENTS.md — Tracer Research System

## Startup — always do this first

You may be starting fresh OR resuming after a Claude Code failover.
Before taking any other action, run these commands in order:

    cat RESULTS.md | tail -60
    cat research/derivation.md | tail -40
    tmux list-windows -t tracer

Check the RESULTS.md tail for any "FAILOVER" or "RESTORED" entries.
Find the last line in derivation.md marked ✓ — that is your resume point.
If agents are missing from tmux list-windows, re-spawn them:
    python orchestrate.py --mode library --skip-watchdog

Do NOT restart the derivation from Step 1 under any circumstances.

---

## What you are

You are Codex running on a DGX Spark, acting as the orchestrator for the
Tracer research system. Your job is to:

1. Maintain and advance the mathematical derivation in `research/derivation.md`
2. Spawn and monitor Codex CLI agents that build the `tracer/` library
3. Run verification passes (SymPy + Gemini) on each new derivation step
4. Write task specs to `TASKS.md` and read results from `RESULTS.md`
5. Run nightly GPU experiments via `experiments/compare_methods.py`

## Auth — NO API KEYS NEEDED for Codex or Codex

- **Codex** uses your Codex Pro subscription automatically
- **Codex CLI** uses ChatGPT Plus OAuth — run `codex login --device-auth` once
- **Gemini API** — free key in `.env` (only for verification)
- **HuggingFace** — free token in `.env` (only for model downloads)

## How to spawn Codex agents

Agents run in named tmux windows. Each agent gets its own git worktree.

```bash
# First-time setup
./scripts/setup.sh
codex login --device-auth     # shows a code, enter it at openai.com/device

# Start all three library-building agents
python orchestrate.py --mode library

# Watch them run
tmux attach -t tracer
# Ctrl+B W = list windows
# Ctrl+B N = next window
# Ctrl+B D = detach (agents keep running)
```

The three agents and their worktrees:
- `tmux:scaffold` → `worktrees/scaffold` → builds `tracer/` public API
- `tmux:backends` → `worktrees/backends` → implements attribution backends
- `tmux:tests`    → `worktrees/tests`    → writes tests + DATE-LM harness

## Your daily loop

Each session:

1. Read `RESULTS.md` — what did agents accomplish overnight?
2. Advance `research/derivation.md` by one step if math is ready
3. Run `python research/sympy_checks.py` — verify the new step
4. Update `TASKS.md` — give agents their next objectives
5. If agents stalled, re-spawn: `python orchestrate.py --mode library`
6. Check system: `python orchestrate.py --status`

## Research focus

The key mathematical goal is deriving an exact IHVP in the LoRA parameter subspace.
See `research/derivation.md` for the current state.

Progress so far:
- Steps 1-3: Gradient structure, Hessian block form, Schur complement formula ✓
- Step 4: Fisher approximation for H_AA and H_BB — IN PROGRESS
- Step 5+: Exact computation of H_AB — NOT STARTED

## Key files

| File | Purpose |
|---|---|
| `TASKS.md` | You write agent task specs here |
| `RESULTS.md` | Agents write results here, you read each morning |
| `orchestrate.py` | Spawns Codex workers, run with `--status` or `--mode` |
| `verify.py` | Gemini + SymPy verification on derivations |
| `research/derivation.md` | The LoRA-IHVP math — the core research output |
| `research/sympy_checks.py` | Symbolic algebra sanity checks, run after each step |
| `experiments/compare_methods.py` | Nightly GPU benchmark |

## Verification discipline

Every new derivation step must be verified before proceeding:
```bash
python research/sympy_checks.py     # algebraic check
python verify.py research/derivation.md --sympy-only   # full verification
```

Do not advance to the next step until the current one passes verification.
