#!/usr/bin/env python3
"""
scripts/watchdog.py — Dual-orchestrator failover for tracer-research.

Fixes applied vs v1:
  - All paths resolved relative to this file, not cwd
  - Claude Code runs inside tmux:main so watchdog can monitor it
  - Limit detection uses multiple strategies, not just phrase matching
  - Codex spawned with -p flag (prompt arg) not stdin pipe
  - Self-recovery: watchdog catches all exceptions and keeps running
  - Reset time adds a 15-min buffer over 5h to avoid re-spawning too early
"""

import subprocess
import time
import pathlib
import datetime
import json
import sys
import hashlib

# ── Paths (all absolute, relative to this file) ──────────────────────────────
ROOT        = pathlib.Path(__file__).parent.parent.resolve()

# Make scripts/ importable for trim_context
sys.path.insert(0, str(pathlib.Path(__file__).parent))
try:
    from trim_context import trim_results_md, get_tail_text
    _TRIM_AVAILABLE = True
except Exception:
    _TRIM_AVAILABLE = False
    def trim_results_md(path, keep_lines=80):   # type: ignore[misc]
        return None
    def get_tail_text(path, n_lines):            # type: ignore[misc]
        try:
            lines = pathlib.Path(path).read_text().splitlines()
            return "\n".join(lines[-n_lines:])
        except Exception:
            return ""
LOG_DIR     = ROOT / "logs"
STATE_FILE  = LOG_DIR / "watchdog_state.json"
LOG_FILE    = LOG_DIR / "watchdog.log"
AGENTS_MD   = ROOT / "AGENTS.md"
CLAUDE_MD   = ROOT / "CLAUDE.md"
RESULTS_MD  = ROOT / "RESULTS.md"
RESUME_FILE = LOG_DIR / "resume_prompt.md"

# ── Config ────────────────────────────────────────────────────────────────────
TMUX_SESSION    = "tracer"
RESET_HOURS     = 5.25      # 5h + 15min buffer so limit is definitely reset
CHECK_INTERVAL  = 30        # seconds between polls
SILENCE_LIMIT   = 600       # 10 min no output = treat as stalled

# ── Limit phrases to detect in tmux pane output ───────────────────────────────
# Expand this list as you discover Claude Code's actual error messages
LIMIT_PHRASES = [
    "usage limit",
    "rate limit",
    "session limit",
    "try again later",
    "capacity",
    "quota exceeded",
    "claude pro usage",
    "you've reached",
    "limit reached",
    "too many requests",
    "529",           # HTTP 529 = overloaded
    "overloaded",
]

# ─────────────────────────────────────────────────────────────────────────────

def log(msg: str):
    LOG_DIR.mkdir(exist_ok=True)
    stamped = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(stamped, flush=True)
    with LOG_FILE.open("a") as f:
        f.write(stamped + "\n")


def save_state(state: dict):
    LOG_DIR.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, default=str, indent=2))


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {"mode": "claude", "limit_hit_at": None, "last_output_at": None}


def tmux_pane_output(window: str) -> str:
    """Capture last 50 lines from a tmux pane."""
    r = subprocess.run(
        ["tmux", "capture-pane", "-t", f"{TMUX_SESSION}:{window}", "-p", "-S", "-50"],
        capture_output=True, text=True
    )
    return r.stdout


def window_exists(window: str) -> bool:
    r = subprocess.run(
        ["tmux", "list-windows", "-t", TMUX_SESSION],
        capture_output=True, text=True
    )
    return window in r.stdout


def claude_hit_limit(output: str) -> bool:
    low = output.lower()
    return any(phrase in low for phrase in LIMIT_PHRASES)


def claude_is_silent(state: dict) -> bool:
    """Return True if main window has been silent for SILENCE_LIMIT seconds."""
    last = state.get("last_output_at")
    if not last:
        return False
    last_dt = datetime.datetime.fromisoformat(last)
    elapsed = (datetime.datetime.now() - last_dt).total_seconds()
    return elapsed > SILENCE_LIMIT


def append_results(msg: str):
    with RESULTS_MD.open("a") as f:
        f.write(f"\n---\n{msg}\n")


def spawn_codex_orchestrator():
    """Kill main window, spawn Codex as orchestrator."""
    log("Spawning Codex as orchestrator...")
    subprocess.run(
        ["tmux", "kill-window", "-t", f"{TMUX_SESSION}:main"],
        capture_output=True
    )
    time.sleep(2)

    # Trim RESULTS.md before embedding so the prompt stays bounded
    trim_result = trim_results_md(RESULTS_MD)
    if trim_result is None:
        log("WARNING: trim_results_md failed — proceeding with full file")
    elif trim_result:
        log("RESULTS.md trimmed before Codex spawn")

    results_tail = get_tail_text(RESULTS_MD, 40)
    derivation_path = ROOT / "research" / "derivation.md"
    try:
        derivation_full = derivation_path.read_text()
    except Exception:
        derivation_full = "(derivation.md not found)"

    # Embed content directly — Codex cannot accidentally read more than this
    prompt = (
        "You are the orchestrator for the tracer-research system, taking over from Claude Code "
        "which hit its usage limit. "
        "Recent system state (last 40 lines of RESULTS.md):\n"
        f"{results_tail}\n"
        "Full derivation (research/derivation.md — read in full for math context):\n"
        f"{derivation_full}\n"
        "Resume from the last verified step (last line marked ✓) above. "
        "Check agent status with: tmux list-windows -t tracer. "
        "If agents stalled, re-spawn: python orchestrate.py --mode library --skip-watchdog. "
        "Do not restart the derivation from Step 1."
    )

    cmd = (
        f"tmux new-window -t {TMUX_SESSION} -n main "
        f"\"cd {ROOT} && codex --model gpt-4o --full-auto -p '{prompt}'; read\""
    )
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        log(f"WARNING: Codex spawn failed: {result.stderr.strip()}")
        log("Codex may not be installed or logged in. Run: codex login --device-auth")
    else:
        log("FAILOVER: Claude Code → Codex orchestrator")

    append_results(
        f"## FAILOVER → Codex — {datetime.datetime.now():%Y-%m-%d %H:%M}\n"
        "Claude Code hit usage limit. Codex took over as orchestrator.\n"
        f"Claude Code will auto-respawn at ~{(datetime.datetime.now() + datetime.timedelta(hours=RESET_HOURS)):%H:%M}."
    )


def spawn_claude_orchestrator():
    """Kill main window, respawn Claude Code with resume context."""
    log("Respawning Claude Code as orchestrator...")
    subprocess.run(
        ["tmux", "kill-window", "-t", f"{TMUX_SESSION}:main"],
        capture_output=True
    )
    time.sleep(2)

    # Trim RESULTS.md before embedding so the resume file stays bounded
    trim_result = trim_results_md(RESULTS_MD)
    if trim_result is None:
        log("WARNING: trim_results_md failed — proceeding with full file")
    elif trim_result:
        log("RESULTS.md trimmed before Claude Code respawn")

    results_tail = get_tail_text(RESULTS_MD, 40)
    derivation_path = ROOT / "research" / "derivation.md"
    try:
        derivation_full = derivation_path.read_text()
    except Exception:
        derivation_full = "(derivation.md not found)"

    # Embed content directly — Claude reads this file on startup and needs no further searches
    RESUME_FILE.write_text(
        "# Resume Prompt — Tracer Orchestrator\n\n"
        "You are resuming as orchestrator after a usage limit reset.\n\n"
        "## Recent system state (last 40 lines of RESULTS.md)\n\n"
        f"{results_tail}\n\n"
        "## Full derivation (research/derivation.md — complete, for math context)\n\n"
        f"{derivation_full}\n\n"
        "## Steps to take\n"
        "1. Run: tmux list-windows -t tracer  — check which agents are alive\n"
        "2. If agents stalled: python orchestrate.py --mode library --skip-watchdog\n"
        "3. Continue from the last verified step (last ✓ line) in the derivation above.\n\n"
        "Do NOT read RESULTS.md in full — the relevant recent entries are already above.\n"
        "Do NOT restart from Step 1.\n"
    )

    cmd = (
        f"tmux new-window -t {TMUX_SESSION} -n main "
        f"\"cd {ROOT} && claude --dangerously-skip-permissions < {RESUME_FILE}; read\""
    )
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        log(f"WARNING: Claude Code spawn failed: {result.stderr.strip()}")
    else:
        log("RESTORED: Codex → Claude Code orchestrator")

    append_results(
        f"## RESTORED → Claude Code — {datetime.datetime.now():%Y-%m-%d %H:%M}\n"
        "Usage limit reset. Claude Code restored as primary orchestrator."
    )


def update_last_output(state: dict, output: str) -> dict:
    """Track whether pane output is changing (detects silence)."""
    prev = state.get("last_pane_hash")
    curr = hashlib.md5(output.encode(), usedforsecurity=False).hexdigest()
    if curr != prev:
        state["last_output_at"] = datetime.datetime.now().isoformat()
        state["last_pane_hash"] = curr
    return state


def main():
    LOG_DIR.mkdir(exist_ok=True)

    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        log("TEST MODE: simulating limit hit and recovery")
        save_state({"mode": "codex",
                    "limit_hit_at": (datetime.datetime.now() - datetime.timedelta(hours=5.5)).isoformat(),
                    "last_output_at": None, "last_pane_hash": None})
        log("State set to: mode=codex, limit_hit_at=5.5h ago")
        log("Next watchdog loop will trigger Claude Code respawn")
        log("Run watchdog normally to execute: python scripts/watchdog.py")
        sys.exit(0)

    log(f"Watchdog started. ROOT={ROOT}")
    log(f"Reset threshold: {RESET_HOURS}h after limit hit")
    log(f"Poll interval: {CHECK_INTERVAL}s")

    consecutive_errors = 0

    while True:
        try:
            state = load_state()

            if state["mode"] == "claude":
                if not window_exists("main"):
                    log("WARNING: tmux:main does not exist — nothing to monitor yet")
                else:
                    output = tmux_pane_output("main")
                    state = update_last_output(state, output)
                    save_state(state)

                    if claude_hit_limit(output):
                        log(f"Limit phrase detected in pane output")
                        save_state({
                            "mode": "codex",
                            "limit_hit_at": datetime.datetime.now().isoformat(),
                            "last_output_at": state.get("last_output_at"),
                            "last_pane_hash": state.get("last_pane_hash"),
                        })
                        spawn_codex_orchestrator()

                    elif claude_is_silent(state):
                        log(f"Main window silent for >{SILENCE_LIMIT}s — possible stall")
                        # Don't auto-failover on silence alone, just warn
                        # Could upgrade this to failover if silence persists longer

            elif state["mode"] == "codex":
                limit_hit_at = datetime.datetime.fromisoformat(state["limit_hit_at"])
                elapsed_h = (datetime.datetime.now() - limit_hit_at).total_seconds() / 3600
                remaining_h = RESET_HOURS - elapsed_h

                if remaining_h <= 0:
                    log(f"Reset window passed ({elapsed_h:.1f}h elapsed) — respawning Claude Code")
                    spawn_claude_orchestrator()
                    save_state({"mode": "claude", "limit_hit_at": None,
                                "last_output_at": None, "last_pane_hash": None})
                else:
                    log(f"Mode=codex | {remaining_h:.1f}h until Claude Code respawn")

            consecutive_errors = 0  # reset on successful loop

        except KeyboardInterrupt:
            log("Watchdog stopped by user.")
            sys.exit(0)

        except Exception as e:
            consecutive_errors += 1
            log(f"ERROR (#{consecutive_errors}): {e}")
            if consecutive_errors >= 10:
                log("10 consecutive errors — watchdog pausing 5 min before retry")
                time.sleep(300)
                consecutive_errors = 0

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
