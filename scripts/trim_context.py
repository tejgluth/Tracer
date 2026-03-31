#!/usr/bin/env python3
"""
scripts/trim_context.py — Context management utilities for tracer-research.

Keeps RESULTS.md bounded so LLM respawns don't burn context budget on stale history.
derivation.md is never trimmed — agents always need the full math context.
"""

import os
import datetime
import pathlib


def get_tail_text(path, n_lines: int) -> str:
    """Return the last n_lines of a file as a string. Returns '' on any error."""
    try:
        lines = pathlib.Path(path).read_text().splitlines()
        return "\n".join(lines[-n_lines:])
    except Exception:
        return ""


def count_lines(path) -> int:
    """Return line count of a file. Returns 0 on any error."""
    try:
        return len(pathlib.Path(path).read_text().splitlines())
    except Exception:
        return 0


def trim_results_md(path, keep_lines: int = 80) -> bool | None:
    """
    If RESULTS.md exceeds keep_lines, archive the overflow and rewrite the file.

    Rewrite preserves:
      - First 2 header lines (# RESULTS.md / # Agents write here.)
      - One archival notice line
      - Last keep_lines lines of content

    Overflow is saved to logs/results_archive_{timestamp}.md beside the file.

    Returns:
      True   — trimmed successfully
      False  — no trim needed (file is within limit)
      None   — error occurred (caller should log and continue)
    """
    try:
        path = pathlib.Path(path)
        if not path.exists():
            return False

        lines = path.read_text().splitlines()
        if len(lines) <= keep_lines:
            return False

        # Determine archive directory (logs/ sibling to the file, or its parent)
        log_dir = path.parent if path.parent.name == "logs" else path.parent / "logs"
        log_dir.mkdir(exist_ok=True)

        # Archive the overflow
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_path = log_dir / f"results_archive_{timestamp}.md"
        overflow = lines[2:-keep_lines]  # everything after header, before the tail
        archive_path.write_text(
            f"# Results Archive — {timestamp}\n"
            f"# Archived {len(overflow)} lines from RESULTS.md\n\n"
            + "\n".join(overflow)
            + "\n"
        )

        # Rewrite RESULTS.md atomically
        header = lines[:2]  # "# RESULTS.md" and "# Agents write here."
        tail = lines[-keep_lines:]
        notice = f"# [{len(overflow)} lines archived — see logs/results_archive_{timestamp}.md]"
        new_content = "\n".join(header + [notice] + tail) + "\n"

        tmp_path = path.with_suffix(".md.tmp")
        tmp_path.write_text(new_content)
        os.replace(tmp_path, path)  # atomic on POSIX

        return True

    except Exception:
        return None
