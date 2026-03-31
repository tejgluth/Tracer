"""
experiments/compare_methods.py — Nightly GPU comparison of attribution methods.

Runs all Tracer backends on a small dataset and compares influence scores.
Writes results to RESULTS.md.

Usage:
    python experiments/compare_methods.py
    python experiments/compare_methods.py --model TinyLlama/TinyLlama-1.1B-Chat-v1.0
    python experiments/compare_methods.py --n-train 50 --n-test 10
"""

import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

RESULTS_FILE = ROOT / "RESULTS.md"


def run_comparison(model_id: str, n_train: int, n_test: int):
    print(f"[{datetime.datetime.now():%H:%M}] Starting method comparison")
    print(f"  Model:   {model_id}")
    print(f"  n_train: {n_train}, n_test: {n_test}")
    print()

    results = {}

    for method in ["datainf", "trak", "representation", "lora_ihvp"]:
        print(f"  Running {method}...")
        try:
            from tracer.backends import (
                DataInfBackend, TRAKBackend, RepresentationBackend, LoRAIHVPBackend
            )
            # Backends are stubs — log as pending
            results[method] = "PENDING (backend not yet implemented)"
        except Exception as e:
            results[method] = f"ERROR: {e}"

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    report_lines = [
        f"\n---\n",
        f"## Experiment — compare_methods — {timestamp}\n",
        f"Model: `{model_id}`  n_train={n_train}  n_test={n_test}\n",
    ]
    for method, result in results.items():
        report_lines.append(f"- **{method}**: {result}")
    report_lines.append("")

    with open(RESULTS_FILE, "a") as f:
        f.write("\n".join(report_lines))

    print()
    print(f"Results written to RESULTS.md")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="TinyLlama/TinyLlama-1.1B-Chat-v1.0")
    parser.add_argument("--n-train", type=int, default=100)
    parser.add_argument("--n-test",  type=int, default=20)
    args = parser.parse_args()
    run_comparison(args.model, args.n_train, args.n_test)


if __name__ == "__main__":
    main()
