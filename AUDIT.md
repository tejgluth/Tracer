You are Claude Code running a full audit and repair pass on the tracer-research repository.

Your job: make this repo completely ready to push to GitHub and deploy on a DGX Spark.
Work through every section below in order. Fix everything you find. Do not stop early.
At the end, print a clean PASS/FAIL summary of every check.

---

## SECTION 1 — Clean up garbage files

Delete any files or directories whose names start with `{` — these were created by accident.
Run: find . -name '{*' -print and delete everything it finds.
Also delete any empty files at the repo root that are not .env, .gitignore, or __init__.py.

---

## SECTION 2 — Verify and create the full directory structure

The repo must have exactly these directories. Create any that are missing.
For directories marked (empty ok), just ensure they exist. Others need files.

    tracer-research/
    ├── tracer/
    │   ├── __init__.py
    │   ├── attribution.py
    │   ├── backends/
    │   │   ├── __init__.py
    │   │   ├── base.py
    │   │   ├── datainf.py
    │   │   ├── trak.py
    │   │   ├── representation.py
    │   │   └── lora_ihvp.py
    │   ├── utils/
    │   │   ├── __init__.py
    │   │   └── model_loading.py
    │   ├── evaluate/
    │   │   └── __init__.py
    │   └── tests/
    │       ├── __init__.py
    │       └── conftest.py
    ├── experiments/
    │   ├── __init__.py
    │   ├── compare_methods.py
    │   └── runs/               ← create empty dir, add .gitkeep
    ├── research/
    │   ├── derivation.md
    │   ├── sympy_checks.py
    │   ├── lean_proofs/
    │   │   └── lora_ihvp.lean
    │   └── paper_summaries/    ← create empty dir, add .gitkeep
    ├── codex_tasks/
    │   ├── agent1_scaffold.md
    │   ├── agent2_backends.md
    │   └── agent3_tests.md
    ├── scripts/
    │   ├── setup.sh
    │   ├── setup_cron.sh
    │   ├── install_lean.sh
    │   └── test_gemini.py
    ├── logs/                   ← create empty dir, add .gitkeep
    ├── worktrees/              ← create empty dir, add .gitkeep
    │                             (git worktrees live here, created by setup.sh)
    ├── .github/
    │   └── workflows/
    │       └── ci.yml
    ├── CLAUDE.md
    ├── README.md
    ├── TASKS.md
    ├── RESULTS.md
    ├── WEEK_PLAN.md
    ├── orchestrate.py
    ├── verify.py
    ├── fetch_papers.py
    ├── pyproject.toml
    ├── .env.example
    └── .gitignore

---

## SECTION 3 — Verify every Python file has valid syntax

Run this exact command and show the output:

    python3 -c "
    import ast, pathlib
    errors = []
    for f in pathlib.Path('.').rglob('*.py'):
        if '.venv' in str(f) or '__pycache__' in str(f):
            continue
        try:
            ast.parse(f.read_text())
        except SyntaxError as e:
            errors.append(f'{f}: line {e.lineno}: {e.msg}')
    if errors:
        print('SYNTAX ERRORS:')
        for e in errors: print(' ', e)
    else:
        print('All Python files: syntax OK')
    "

Fix any syntax errors found before continuing.

---

## SECTION 4 — Verify all internal imports resolve

Run this and fix any ImportError:

    python3 -c "
    import sys
    sys.path.insert(0, '.')
    from tracer import Tracer, AttributionResult, TrainingExample
    from tracer.backends import TracerBackend, DataInfBackend, TRAKBackend
    from tracer.backends import RepresentationBackend, LoRAIHVPBackend
    from tracer.utils.model_loading import load_lora_model
    print('All imports: OK')
    "

If any import fails, inspect the file it points to and fix the issue.

---

## SECTION 5 — Run SymPy verification

Install sympy if needed: pip install sympy --break-system-packages --quiet
Then run: python3 research/sympy_checks.py

All checks must print ✓. Fix any that fail.

---

## SECTION 6 — Verify .gitignore is complete

Check that .gitignore contains ALL of these patterns.
Add any that are missing:

    .env
    .venv/
    __pycache__/
    *.pyc
    *.egg-info/
    dist/
    build/
    models/
    *.bin
    *.safetensors
    experiments/runs/*
    !experiments/runs/.gitkeep
    logs/*
    !logs/.gitkeep
    worktrees/
    research/paper_summaries/*
    !research/paper_summaries/.gitkeep
    research/pdfs/
    .pytest_cache/
    .coverage
    htmlcov/
    .DS_Store

---

## SECTION 7 — Verify .env.example is clean

Check that .env.example does NOT contain any real API keys (no sk-, no AIza, no hf_).
It should only contain placeholder values like: GEMINI_API_KEY=AIza...
If any real keys are present, replace with placeholders immediately.

Also verify it contains these and ONLY these keys:
    GEMINI_API_KEY
    HUGGINGFACE_TOKEN
    WANDB_API_KEY (optional)
    WANDB_PROJECT (optional)
    EXPERIMENT_MODEL (optional)
    EXPERIMENT_DATASET (optional)
    GEMINI_MODEL (optional)

No ANTHROPIC_API_KEY, no OPENAI_API_KEY. Remove them if present.

---

## SECTION 8 — Verify script permissions

Run: chmod +x scripts/setup.sh scripts/setup_cron.sh scripts/install_lean.sh
Confirm all three scripts are executable.

---

## SECTION 9 — Verify CLAUDE.md is present and contains key sections

CLAUDE.md must contain:
  - "## What you are" section
  - "## How to spawn Codex agents" section with tmux commands
  - "## Your daily loop" section
  - "codex login --device-auth" mentioned
  - "NO API KEYS NEEDED" or equivalent

If CLAUDE.md is missing any of these, add the missing sections.

---

## SECTION 10 — Verify orchestrate.py works

Run: python3 orchestrate.py --status

It must complete without any Python exception (tmux not found is OK,
missing .env keys is OK — those are expected before Spark setup).

If it throws an exception, fix the bug.

---

## SECTION 11 — Check for the accidental {tracer directory

Run: ls -la | grep '{'
If any entries appear, delete them: rm -rf '{tracer' '{tracer'

Also run: find . -maxdepth 3 -name '*{*' -o -name '*}*' | grep -v '.git'
Delete anything found.

---

## SECTION 12 — Initialize git repository

Check if .git exists: ls -la .git 2>/dev/null

If .git does NOT exist:
    git init
    git add .
    git commit -m "Initial commit: Tracer research system"
    echo "Git repository initialized."

If .git already exists:
    git add -A
    git status --short
    (show what's staged but do NOT commit — let the user decide)

---

## SECTION 13 — Final inventory

Run this and print the complete output:

    echo "=== FINAL FILE COUNT ===" && \
    find . -not -path './.git/*' -not -name '__pycache__' \
           -not -path './.venv/*' -type f | sort | \
    grep -v '.pyc' && \
    echo "" && \
    echo "Total files: $(find . -not -path './.git/*' -not -path './.venv/*' \
                              -not -name '*.pyc' -type f | wc -l)"

---

## SECTION 14 — Print audit summary

Print a table like this with actual PASS/FAIL for each check:

    ╔══════════════════════════════════════════════════════╗
    ║           TRACER REPO AUDIT RESULTS                 ║
    ╠══════════════════════════════════════════════════════╣
    ║  Garbage files removed          [PASS/FAIL]         ║
    ║  Directory structure complete   [PASS/FAIL]         ║
    ║  Python syntax valid            [PASS/FAIL]         ║
    ║  Internal imports resolve       [PASS/FAIL]         ║
    ║  SymPy checks pass              [PASS/FAIL]         ║
    ║  .gitignore complete            [PASS/FAIL]         ║
    ║  .env.example clean             [PASS/FAIL]         ║
    ║  Scripts executable             [PASS/FAIL]         ║
    ║  CLAUDE.md complete             [PASS/FAIL]         ║
    ║  orchestrate.py runs            [PASS/FAIL]         ║
    ║  Git initialized                [PASS/FAIL]         ║
    ╠══════════════════════════════════════════════════════╣
    ║  OVERALL: READY TO PUSH / NEEDS FIXES               ║
    ╚══════════════════════════════════════════════════════╝

If OVERALL is NEEDS FIXES, list exactly what still needs to be done.
If OVERALL is READY TO PUSH, print the exact git remote command the user
needs to run to connect to their GitHub repo.
