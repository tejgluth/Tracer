#!/usr/bin/env bash
# scripts/git_push.sh
# Commit and push at a checkpoint. Safe to call repeatedly.
# Usage:
#   ./scripts/git_push.sh "step-4-verified"
#   ./scripts/git_push.sh "heartbeat"
#   ./scripts/git_push.sh "agent-scaffold-progress"

set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

MSG="${1:-heartbeat}"
TIMESTAMP="$(date +'%Y-%m-%d %H:%M')"

# Stage everything meaningful — never stage .env or model weights
git add \
    research/derivation.md \
    RESULTS.md \
    TASKS.md \
    tracer/ \
    experiments/ \
    research/sympy_checks.py \
    research/lean_proofs/ \
    2>/dev/null || true

# Only commit if there's something staged
if git diff --cached --quiet; then
    echo "[$TIMESTAMP] git_push: nothing to commit"
    exit 0
fi

git commit -m "[$MSG] $TIMESTAMP"

# Push — fail silently if no remote configured
if git remote | grep -q origin; then
    git push origin HEAD 2>&1 && echo "[$TIMESTAMP] Pushed: $MSG" \
        || echo "[$TIMESTAMP] Push failed (will retry next heartbeat)"
else
    echo "[$TIMESTAMP] No remote configured — commit only"
fi
