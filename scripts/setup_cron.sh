#!/usr/bin/env bash
# scripts/setup_cron.sh — Set up nightly experiment cron job
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="$(which python3)"

echo "=== Setting up nightly cron jobs ==="

# Nightly experiment at 10pm
CRON_EXPR="0 22 * * *"
CRON_CMD="$PYTHON $ROOT/experiments/compare_methods.py >> $ROOT/logs/nightly.log 2>&1"
CRON_LINE="$CRON_EXPR $CRON_CMD"

# Add to crontab if not already present
( crontab -l 2>/dev/null | grep -v "compare_methods"; echo "$CRON_LINE" ) | crontab -

echo "  Nightly experiment: $CRON_EXPR"
echo "  Log: $ROOT/logs/nightly.log"
echo
echo "Current crontab:"
crontab -l | grep tracer || echo "  (none matching 'tracer')"
echo
echo "=== Cron setup complete ==="
