#!/usr/bin/env bash
# scripts/setup.sh — Full setup for tracer-research on DGX Spark
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "=== Tracer Research Setup ==="
echo

# 1. Python dependencies
echo "[1/5] Installing Python dependencies..."
pip install --quiet torch transformers peft datasets sympy google-generativeai wandb pytest

# 2. Install tracer in editable mode
echo "[2/5] Installing tracer package..."
pip install --quiet -e .

# 3. Create git worktrees for agents
echo "[3/5] Creating git worktrees..."
for branch in scaffold backends tests; do
    if [ ! -d "worktrees/$branch" ]; then
        git worktree add "worktrees/$branch" -b "agent/$branch" 2>/dev/null || \
        git worktree add "worktrees/$branch" "agent/$branch" 2>/dev/null || \
        echo "  Worktree $branch already exists or git not initialized — skipping"
    else
        echo "  Worktree $branch already exists — skipping"
    fi
done

# 4. Verify sympy checks
echo "[4/5] Running SymPy verification..."
python research/sympy_checks.py

# 5. Check .env
echo "[5/5] Checking .env..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "  Created .env from .env.example — please fill in your API keys"
else
    echo "  .env already exists"
fi

echo
echo "=== Setup complete ==="
echo
echo "Next steps:"
echo "  1. Fill in .env with your API keys"
echo "  2. Run: codex login --device-auth"
echo "  3. Run: python orchestrate.py --status"
echo "  4. Run: python orchestrate.py --mode library"
