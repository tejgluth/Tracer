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

# Git heartbeat every 2 hours
HEARTBEAT_CMD="bash $ROOT/scripts/git_push.sh heartbeat >> $ROOT/logs/heartbeat.log 2>&1"
HEARTBEAT_LINE="0 */2 * * * $HEARTBEAT_CMD"

# STATUS.md every hour
STATUS_CMD="bash $ROOT/scripts/write_status.sh >> $ROOT/logs/status.log 2>&1"
STATUS_LINE="0 * * * * $STATUS_CMD"

# Watchdog self-restart every minute
WATCHDOG_CMD="pgrep -f watchdog.py || $PYTHON $ROOT/scripts/watchdog.py >> $ROOT/logs/watchdog.log 2>&1 &"
WATCHDOG_LINE="*/1 * * * * $WATCHDOG_CMD"

(
    crontab -l 2>/dev/null \
        | grep -v "compare_methods\|git_push\|write_status\|watchdog.py";
    echo "$CRON_LINE";
    echo "$HEARTBEAT_LINE";
    echo "$STATUS_LINE";
    echo "$WATCHDOG_LINE"
) | crontab -

echo "  Nightly experiment: $CRON_EXPR"
echo "  Log: $ROOT/logs/nightly.log"
echo "  Heartbeat push:    every 2 hours"
echo "  STATUS.md push:    every hour"
echo "  Watchdog restart:  every minute if not running"
echo
echo "Current crontab:"
crontab -l | grep -E "tracer|watchdog|git_push|write_status" || echo "  (none matching)"
echo
echo "=== Cron setup complete ==="
