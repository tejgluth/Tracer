#!/usr/bin/env bash
# scripts/write_status.sh
# Writes a one-page STATUS.md and pushes to GitHub.
# Anyone with repo access can see system state without SSH.

set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

TIMESTAMP="$(date +'%Y-%m-%d %H:%M:%S')"

# Gather state
LAST_STEP=$(grep -E "✓" research/derivation.md 2>/dev/null | tail -1 || echo "none")
TMUX_WINDOWS=$(tmux list-windows -t tracer 2>/dev/null || echo "no tmux session")
RESULTS_TAIL=$(tail -20 RESULTS.md 2>/dev/null || echo "no RESULTS.md")
WATCHDOG_STATE=$(cat logs/watchdog_state.json 2>/dev/null || echo "{}")
DISK=$(df -h "$ROOT" | tail -1 | awk '{print $4}' 2>/dev/null || echo "unknown")

cat > STATUS.md << EOF
# System Status
_Last updated: $TIMESTAMP_

## Derivation
Last verified step: $LAST_STEP

## tmux windows
\`\`\`
$TMUX_WINDOWS
\`\`\`

## Watchdog state
\`\`\`json
$WATCHDOG_STATE
\`\`\`

## Recent results
\`\`\`
$RESULTS_TAIL
\`\`\`

## System
Disk free: $DISK
EOF

git add STATUS.md
git diff --cached --quiet || git commit -m "[status] $TIMESTAMP"
git remote | grep -q origin && git push origin HEAD 2>/dev/null || true
echo "STATUS.md updated and pushed"
