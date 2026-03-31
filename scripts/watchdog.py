# scripts/watchdog.py
"""
Monitors the orchestrator tmux window.
- Detects when Claude Code hits its usage limit
- Fails over to Codex as orchestrator immediately
- Automatically respawns Claude Code after the 5-hour reset
"""
import subprocess, time, pathlib, datetime, json

TMUX_SESSION = "tracer"
RESET_HOURS = 5
CHECK_INTERVAL = 30
STATE_FILE = pathlib.Path("logs/watchdog_state.json")
LOG = pathlib.Path("logs/watchdog.log")

def log(msg: str):
    stamped = f"[{datetime.datetime.now():%H:%M:%S}] {msg}"
    print(stamped)
    LOG.open("a").write(stamped + "\n")

def get_pane_output(window: str) -> str:
    r = subprocess.run(
        f"tmux capture-pane -t {TMUX_SESSION}:{window} -p",
        shell=True, capture_output=True, text=True
    )
    return r.stdout

def claude_hit_limit(output: str) -> bool:
    limit_phrases = [
        "usage limit", "rate limit", "session limit",
        "try again", "capacity", "quota exceeded"
    ]
    return any(p in output.lower() for p in limit_phrases)

def save_state(state: dict):
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, default=str))

def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"mode": "claude", "limit_hit_at": None}

def spawn_codex_orchestrator():
    subprocess.run(f"tmux kill-window -t {TMUX_SESSION}:main 2>/dev/null", shell=True)
    agents_md = pathlib.Path("AGENTS.md")
    cmd = (
        f"tmux new-window -t {TMUX_SESSION} -n main "
        f"'codex --model gpt-4o --full-auto < {agents_md}; read'"
    )
    subprocess.run(cmd, shell=True)
    with open("RESULTS.md", "a") as f:
        f.write(f"\n---\n## FAILOVER → Codex — {datetime.datetime.now():%Y-%m-%d %H:%M}\n")
        f.write("Claude Code hit usage limit. Codex took over.\n")
        f.write("Claude Code will auto-respawn when limit resets.\n")
    log("FAILOVER: Claude Code → Codex")

def spawn_claude_orchestrator():
    subprocess.run(f"tmux kill-window -t {TMUX_SESSION}:main 2>/dev/null", shell=True)
    resume_prompt = pathlib.Path("logs/resume_prompt.md")
    resume_prompt.write_text(
        "You are resuming as orchestrator after a usage limit reset.\n"
        "1. Read RESULTS.md to see what happened while you were paused.\n"
        "2. Read research/derivation.md to find the last verified step.\n"
        "3. Continue from where you left off. Do not restart from Step 1.\n"
        "4. Check if Codex agents are still running: `tmux list-windows`\n"
        "5. If agents stalled, re-spawn: `python orchestrate.py --mode library`\n"
    )
    cmd = (
        f"tmux new-window -t {TMUX_SESSION} -n main "
        f"'claude --dangerously-skip-permissions < {resume_prompt}; read'"
    )
    subprocess.run(cmd, shell=True)
    with open("RESULTS.md", "a") as f:
        f.write(f"\n---\n## RESTORED → Claude Code — {datetime.datetime.now():%Y-%m-%d %H:%M}\n")
        f.write("Usage limit reset. Claude Code restored as orchestrator.\n")
    log("RESTORED: Codex → Claude Code")

def main():
    log("Watchdog started.")
    while True:
        state = load_state()
        if state["mode"] == "claude":
            output = get_pane_output("main")
            if claude_hit_limit(output):
                save_state({
                    "mode": "codex",
                    "limit_hit_at": datetime.datetime.now().isoformat()
                })
                spawn_codex_orchestrator()
        elif state["mode"] == "codex":
            limit_hit_at = datetime.datetime.fromisoformat(state["limit_hit_at"])
            elapsed = (datetime.datetime.now() - limit_hit_at).total_seconds() / 3600
            remaining = RESET_HOURS - elapsed
            if remaining <= 0:
                log("Reset window passed — respawning Claude Code")
                spawn_claude_orchestrator()
                save_state({"mode": "claude", "limit_hit_at": None})
            else:
                log(f"Waiting for reset — {remaining:.1f}h remaining (Codex covering)")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
