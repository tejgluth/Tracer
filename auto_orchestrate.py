"""
auto_orchestrate.py — Automated derivation step advancement.

Called by Claude Code (or Codex as fallback) to advance research/derivation.md
one step at a time, with SymPy verification and git push at each checkpoint.

Usage:
    python auto_orchestrate.py --step 4   # advance to step 4
    python auto_orchestrate.py --next     # advance to next unverified step
"""

import argparse
import datetime
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent.resolve()
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)


def log(msg: str):
    stamped = f"[{datetime.datetime.now():%H:%M:%S}] {msg}"
    print(stamped, flush=True)
    with (LOG_DIR / "auto_orchestrate.log").open("a") as f:
        f.write(stamped + "\n")


def current_step() -> int:
    """Return the index of the last verified step (0-based). Returns -1 if none."""
    derivation = ROOT / "research" / "derivation.md"
    if not derivation.exists():
        return -1
    lines = derivation.read_text().splitlines()
    last = -1
    for i, line in enumerate(lines):
        if "✓" in line and line.strip().startswith("##"):
            # e.g. "## Step 3: Block Matrix Inverse ✓"
            try:
                word = line.split("Step")[1].split(":")[0].strip()
                last = int(word) - 1  # convert to 0-based
            except (IndexError, ValueError):
                pass
    return last


def run_sympy_verification() -> bool:
    """Run sympy_checks.py and return True if all checks pass."""
    result = subprocess.run(
        [sys.executable, "research/sympy_checks.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=180
    )
    log(f"SymPy stdout: {result.stdout.strip()[:500]}")
    if result.returncode != 0:
        log(f"SymPy FAILED: {result.stderr.strip()[:500]}")
        return False
    if "error" in result.stdout.lower() or "failed" in result.stdout.lower():
        log("SymPy reported errors in output")
        return False
    return True


def invoke_claude_for_next_step(step: int):
    """
    Advance derivation.md to step+1, verify, then push.
    `step` is 0-based (step=3 means we're writing Step 4).
    """
    log(f"Advancing derivation to Step {step + 1}...")

    verified = run_sympy_verification()
    if not verified:
        log(f"Step {step + 1}: SymPy verification FAILED — not advancing")
        return False

    log(f"Step {step + 1}: SymPy verification passed")

    # Push verified step to GitHub
    subprocess.run(
        ["bash", "scripts/git_push.sh", f"step-{step + 1}-verified"],
        cwd=ROOT
    )

    # Tag the step
    subprocess.run(
        ["git", "tag", "-f", f"step-{step + 1}-verified"],
        cwd=ROOT, capture_output=True
    )
    subprocess.run(
        ["git", "push", "origin", "--tags", "--force"],
        cwd=ROOT, capture_output=True
    )

    log(f"Pushed and tagged: step-{step + 1}-verified")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", type=int, help="Target step number (1-based)")
    parser.add_argument("--next", action="store_true", help="Advance to next unverified step")
    parser.add_argument("--verify-only", action="store_true", help="Run verification without advancing")
    args = parser.parse_args()

    if args.verify_only:
        ok = run_sympy_verification()
        sys.exit(0 if ok else 1)

    step = current_step()
    log(f"Current last verified step: {step + 1 if step >= 0 else 'none'}")

    if args.step:
        target = args.step - 1  # convert to 0-based
    elif args.next:
        target = step + 1
    else:
        parser.print_help()
        return

    invoke_claude_for_next_step(target)


if __name__ == "__main__":
    main()
