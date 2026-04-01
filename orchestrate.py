"""
orchestrate.py — Tracer research orchestrator.

Claude Code runs this on the DGX Spark.
Spawns Codex CLI agents in named tmux windows — one window per agent.
Watch them live with: tmux attach -t tracer

Auth — NO API KEYS NEEDED:
  Claude Code  → uses Claude Pro subscription (automatic)
  Codex CLI    → uses ChatGPT Plus OAuth (run `codex login --device-auth` once)
  Gemini       → free API key in .env (only for verification calls)
  HuggingFace  → free token in .env (only for model downloads)

Usage:
    python orchestrate.py --mode library    # spawn 3 Codex agents for library dev
    python orchestrate.py --mode research   # verification + overnight GPU experiments
    python orchestrate.py --mode verify     # verification pass only
    python orchestrate.py --mode papers     # fetch and summarize all papers
    python orchestrate.py --status          # print system state
"""

import argparse
import datetime
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent
TASKS_FILE = ROOT / "TASKS.md"
RESULTS_FILE = ROOT / "RESULTS.md"
WORKTREES = ROOT / "worktrees"
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

TMUX_SESSION = "tracer"


def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def ts() -> str:
    return datetime.datetime.now().strftime("%H:%M")


def run(cmd: str) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def tmux_session_exists() -> bool:
    return run(f"tmux has-session -t {TMUX_SESSION} 2>/dev/null").returncode == 0


def ensure_tmux_session():
    if not tmux_session_exists():
        run(f"tmux new-session -d -s {TMUX_SESSION} -n main")
        print(f"  Created tmux session '{TMUX_SESSION}'")
    else:
        print(f"  Attaching to existing tmux session '{TMUX_SESSION}'")


def spawn_codex_agent(window_name: str, worktree: str, task_file: str,
                      model: str = "gpt-4o-mini") -> bool:
    """
    Spawn a Codex CLI agent in a named tmux window.
    Uses ChatGPT Plus OAuth — no API key needed.
    """
    worktree_path = WORKTREES / worktree
    task_path = ROOT / "codex_tasks" / task_file

    if not worktree_path.exists():
        print(f"  ⚠  Worktree missing: {worktree_path}")
        print(f"     Fix: git worktree add worktrees/{worktree} -b agent/{worktree}")
        return False

    if not task_path.exists():
        print(f"  ⚠  Task file missing: {task_path}")
        return False

    # Kill existing window with this name if present
    run(f"tmux kill-window -t {TMUX_SESSION}:{window_name} 2>/dev/null")

    # Spawn agent: cd to worktree, run codex, commit work on exit
    inner = (
        f"cd {worktree_path} && "
        f"echo '=== Agent: {window_name} starting ===' && "
        f"codex --model {model} --full-auto < {task_path}; "
        f"cd {ROOT} && bash scripts/git_push.sh 'agent-{window_name}-done'; "
        f"echo '=== Agent {window_name} finished — press enter ==='; read"
    )
    cmd = f"tmux new-window -t {TMUX_SESSION} -n {window_name} '{inner}'"
    result = run(cmd)
    if result.returncode == 0:
        print(f"  ✓  [{window_name}] spawned  (model: {model})")
        return True
    else:
        print(f"  ✗  [{window_name}] failed: {result.stderr.strip()}")
        return False


def run_library_agents(args=None):
    print(f"\n[{ts()}] Starting library agents...")
    ensure_tmux_session()

    agents = [
        # (tmux_window, worktree_dir, task_file, model)
        ("scaffold", "scaffold", "agent1_scaffold.md", "gpt-4o"),
        ("backends", "backends", "agent2_backends.md", "gpt-4o"),
        ("tests",    "tests",    "agent3_tests.md",    "gpt-4o-mini"),
    ]

    n = sum(spawn_codex_agent(*a) for a in agents)

    if not getattr(args, 'skip_watchdog', False):
        watchdog_log = LOG_DIR / "watchdog.log"
        run(
            f"tmux new-window -t {TMUX_SESSION} -n watchdog "
            f"'cd {ROOT} && python scripts/watchdog.py 2>&1 | tee {watchdog_log}; read'"
        )
        print(f"  ✓  [watchdog] auto-failover active (Claude ↔ Codex)")
    else:
        print(f"  ✓  [watchdog] skipped (already running)")

    print(f"\n  {n}/{len(agents)} agents running in tmux session '{TMUX_SESSION}'")
    print(f"\n  Watch live:")
    print(f"    tmux attach -t {TMUX_SESSION}")
    print(f"    Ctrl+B → W   list windows")
    print(f"    Ctrl+B → N   next window")
    print(f"    Ctrl+B → D   detach (agents keep running)")
    print(f"\n  Results accumulate in RESULTS.md")


def run_research_mode():
    print(f"\n[{ts()}] Research mode...")

    # Auto-fetch papers if not done yet
    summaries = ROOT / "research" / "paper_summaries"
    if not summaries.exists() or not list(summaries.glob("*.md")):
        print("  Paper summaries missing — fetching now (takes ~5 mins)...")
        subprocess.run([sys.executable, "fetch_papers.py"], cwd=ROOT)

    # Verification pass
    derivation = ROOT / "research" / "derivation.md"
    if derivation.exists():
        print("  Running verification...")
        subprocess.run([sys.executable, "verify.py", str(derivation)], cwd=ROOT)
    else:
        print("  No derivation.md yet — skipping verification")

    # Overnight GPU experiments in a tmux window
    ensure_tmux_session()
    exp = ROOT / "experiments" / "compare_methods.py"
    if exp.exists():
        log = LOG_DIR / f"exp_{datetime.datetime.now():%Y%m%d_%H%M}.log"
        run(
            f"tmux new-window -t {TMUX_SESSION} -n experiments "
            f"'python {exp} 2>&1 | tee {log}; echo Done; read'"
        )
        print(f"  Experiments running in tmux:experiments — log: {log.name}")


def check_codex_auth() -> str:
    r = run("codex login status")
    return "✓ logged in" if r.returncode == 0 else "✗ not logged in → run: codex login --device-auth"


def print_status():
    load_env()
    print("\n=== Tracer System Status ===\n")

    for label, ok in [
        ("CLAUDE.md",       (ROOT / "CLAUDE.md").exists()),
        (".env",            (ROOT / ".env").exists()),
        ("TASKS.md",        TASKS_FILE.exists()),
        ("derivation.md",   (ROOT / "research" / "derivation.md").exists()),
        ("paper summaries", bool(list((ROOT / "research" / "paper_summaries").glob("*.md")))
                            if (ROOT / "research" / "paper_summaries").exists() else False),
    ]:
        print(f"  {'✓' if ok else '✗'}  {label}")

    print(f"\n  Codex:       {check_codex_auth()}")
    gk = os.environ.get("GEMINI_API_KEY", "")
    hf = os.environ.get("HUGGINGFACE_TOKEN", "")
    print(f"  Gemini key:  {'✓ set' if gk and gk != 'AIza...' else '✗ missing — add to .env'}")
    print(f"  HF token:    {'✓ set' if hf and hf != 'hf_...' else '✗ missing — add to .env'}")

    print("\n  Git worktrees:")
    for name in ["scaffold", "backends", "tests"]:
        ok = (WORKTREES / name).exists()
        print(f"    {'✓' if ok else '✗'}  {name}")

    print("\n  tmux:")
    if tmux_session_exists():
        r = run(f"tmux list-windows -t {TMUX_SESSION}")
        windows = r.stdout.strip()
        for line in windows.splitlines():
            print(f"    {line}")
        watchdog_active = "watchdog" in windows
        print(f"  {'✓' if watchdog_active else '✗'}  watchdog (auto-failover Claude ↔ Codex)")
    else:
        print(f"    no session yet (created automatically on --mode library)")
    print()


def main():
    load_env()
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["library", "research", "verify", "papers", "test-failover"])
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--skip-watchdog", action="store_true",
                        help="Don't spawn watchdog (used when watchdog respawns agents itself)")
    args = parser.parse_args()

    if args.status or not args.mode:
        print_status()
        if not args.mode:
            print("Run with:")
            print("  --mode library    start Codex agents in tmux")
            print("  --mode research   verification + GPU experiments")
            print("  --mode papers     fetch paper summaries")
            print("  --mode verify     verify derivation only")
        return

    dispatch = {
        "library":      lambda: run_library_agents(args),
        "research":     run_research_mode,
        "verify":       lambda: subprocess.run(
            [sys.executable, "verify.py", str(ROOT / "research" / "derivation.md")],
            cwd=ROOT
        ),
        "papers":       lambda: subprocess.run([sys.executable, "fetch_papers.py"], cwd=ROOT),
        "test-failover": lambda: subprocess.run(
            [sys.executable, "scripts/watchdog.py", "--test"],
            cwd=ROOT
        ),
    }
    dispatch[args.mode]()


if __name__ == "__main__":
    main()
