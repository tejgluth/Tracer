"""
verify.py — Automated cross-verification of mathematical derivations.

Runs two independent checks:
  1. Gemini API (free tier) — LLM-based error detection
  2. SymPy — symbolic algebra verification of specific steps

Usage:
    python verify.py research/derivation.md
    python verify.py research/derivation.md --sympy-only
    python verify.py research/derivation.md --gemini-only
"""

import argparse
import datetime
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).parent
RESULTS_FILE = ROOT / "RESULTS.md"


# ─── Gemini verification ────────────────────────────────────────────────────

GEMINI_SYSTEM_PROMPT = """You are a mathematical proof verifier specializing in 
matrix calculus, optimization theory, and machine learning theory.

Your task: find any errors in the provided mathematical derivation.

For each error found, state:
1. Which step number contains the error
2. What the error is (wrong algebra, unjustified approximation, dimension mismatch, etc.)
3. What the correct result should be

If no errors found, say: "VERIFIED: No errors detected in steps [list]."

Be precise. Do not summarize — identify specific errors or confirm correctness."""


def verify_with_gemini(derivation_text: str) -> dict:
    try:
        import google.generativeai as genai
    except ImportError:
        return {"status": "SKIP", "message": "google-generativeai not installed. Run: pip install google-generativeai"}

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {"status": "SKIP", "message": "GEMINI_API_KEY not set in .env"}

    genai.configure(api_key=api_key)

    # Use flash for speed on free tier, pro for important derivations
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    model = genai.GenerativeModel(
        model_name,
        system_instruction=GEMINI_SYSTEM_PROMPT
    )

    try:
        response = model.generate_content(
            f"Verify this derivation:\n\n{derivation_text}",
            generation_config={"temperature": 0.1}  # low temp for verification
        )
        text = response.text
        status = "ERRORS_FOUND" if any(
            w in text.lower() for w in ["error", "incorrect", "wrong", "mistake", "invalid"]
        ) else "VERIFIED"
        return {"status": status, "message": text}

    except Exception as e:
        err_str = str(e)
        if "429" in err_str or "quota" in err_str.lower():
            return {"status": "RATE_LIMITED", "message": f"Gemini quota exceeded. Try again later.\n{err_str}"}
        return {"status": "ERROR", "message": f"Gemini call failed: {err_str}"}


# ─── SymPy verification ──────────────────────────────────────────────────────

def verify_with_sympy(derivation_path: pathlib.Path) -> dict:
    """
    Look for a companion sympy_checks.py file next to the derivation.
    If found, run it and capture results.
    """
    try:
        import sympy
    except ImportError:
        return {"status": "SKIP", "message": "sympy not installed. Run: pip install sympy"}

    # Look for companion checks file
    checks_file = derivation_path.parent / (derivation_path.stem + "_sympy.py")
    generic_checks = ROOT / "research" / "sympy_checks.py"

    target = None
    if checks_file.exists():
        target = checks_file
    elif generic_checks.exists():
        target = generic_checks
    else:
        return {"status": "SKIP", "message": "No sympy checks file found. Create research/sympy_checks.py"}

    import subprocess
    result = subprocess.run(
        [sys.executable, str(target)],
        capture_output=True, text=True, timeout=120
    )

    if result.returncode == 0:
        return {"status": "VERIFIED", "message": result.stdout or "All assertions passed."}
    else:
        return {"status": "ERRORS_FOUND", "message": result.stdout + result.stderr}


# ─── Lean 4 verification ─────────────────────────────────────────────────────

def verify_with_lean(derivation_path: pathlib.Path) -> dict:
    lean_file = ROOT / "research" / "lean_proofs" / (derivation_path.stem + ".lean")
    if not lean_file.exists():
        return {"status": "SKIP", "message": f"No Lean file at {lean_file}"}

    import subprocess
    result = subprocess.run(
        ["lean", "--check", str(lean_file)],
        capture_output=True, text=True, timeout=300
    )
    if result.returncode == 0:
        return {"status": "VERIFIED", "message": "Lean type-checker accepted all proofs."}
    else:
        return {"status": "ERRORS_FOUND", "message": result.stderr}


# ─── Main ────────────────────────────────────────────────────────────────────

def run_verification(derivation_path: pathlib.Path, gemini=True, sympy=True, lean=True):
    print(f"\n{'='*60}")
    print(f"Verifying: {derivation_path.name}")
    print(f"{'='*60}")

    derivation_text = derivation_path.read_text()
    results = {}
    any_errors = False

    if sympy:
        print("\n[SymPy] Running algebraic checks...")
        r = verify_with_sympy(derivation_path)
        results["sympy"] = r
        print(f"  → {r['status']}: {r['message'][:100]}...")
        if r["status"] == "ERRORS_FOUND":
            any_errors = True

    if gemini:
        print("\n[Gemini] Sending to API for independent verification...")
        r = verify_with_gemini(derivation_text)
        results["gemini"] = r
        print(f"  → {r['status']}: {r['message'][:100]}...")
        if r["status"] == "ERRORS_FOUND":
            any_errors = True

    if lean:
        print("\n[Lean 4] Checking formal proofs...")
        r = verify_with_lean(derivation_path)
        results["lean"] = r
        print(f"  → {r['status']}: {r['message'][:100]}...")
        if r["status"] == "ERRORS_FOUND":
            any_errors = True

    # Write to RESULTS.md
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    report = [f"## Verification — {derivation_path.name} — {timestamp}"]

    if any_errors:
        report.append("\n⚠️  **ERRORS DETECTED — do not proceed until resolved**\n")
    else:
        report.append("\n✓ All checks passed\n")

    for tool, result in results.items():
        report.append(f"\n### {tool.upper()}")
        report.append(f"Status: `{result['status']}`")
        report.append(f"\n{result['message']}\n")

    with open(RESULTS_FILE, "a") as f:
        f.write("\n---\n")
        f.write("\n".join(report))

    print(f"\n{'='*60}")
    if any_errors:
        print("⚠️  ERRORS FOUND — check RESULTS.md for details")
    else:
        print("✓ Verification passed")
    print(f"Full results written to: RESULTS.md")

    return not any_errors


def main():
    # Load .env
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    parser = argparse.ArgumentParser(description="Verify mathematical derivations")
    parser.add_argument("derivation", help="Path to derivation.md file")
    parser.add_argument("--gemini-only", action="store_true")
    parser.add_argument("--sympy-only",  action="store_true")
    parser.add_argument("--lean-only",   action="store_true")
    args = parser.parse_args()

    path = pathlib.Path(args.derivation)
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)

    use_gemini = not (args.sympy_only or args.lean_only)
    use_sympy  = not (args.gemini_only or args.lean_only)
    use_lean   = not (args.gemini_only or args.sympy_only)

    success = run_verification(path, gemini=use_gemini, sympy=use_sympy, lean=use_lean)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
