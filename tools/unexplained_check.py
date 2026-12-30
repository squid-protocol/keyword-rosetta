"""Fail a pull request that adds an unexplained cell to the bias chart.

An unexplained cell is a value outside the cross-language band that no ledger entry and
no input metric accounts for (docs/GATING.md, "Cause categories"). They used to reach
main unseen: the count went from 31 to 85 between 2026-12-27 and 2026-12-29, because CI never
looked.

Run tools/bias_report.py first: it writes the pull request's own docs/bias_data.json.
This compares that file with the base branch's committed copy.

  FAIL  a new unexplained cell this pull request is responsible for: it changed
        data/<language>/, or it changed the ledger and the base had the cell explained.
  WARN  any other new one. The engine moved since the base copy was written, or a median
        shifted. Main owes an explanation, but not this pull request.

Usage:
    python tools/unexplained_check.py --base origin/main
"""

import argparse
import json
import pathlib
import subprocess

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = "docs/bias_data.json"
LEDGER = "deviation_ledger.json"


def judge(base, head, changed):
    """(failures, warnings): new unexplained cells, given both category maps and the changed paths."""
    touched = {p.split("/")[1] for p in changed if p.startswith("data/") and p.count("/") >= 2}
    failures, warnings = [], []
    for cell, category in sorted(head.items()):
        if category != "unexplained" or base.get(cell) == "unexplained":
            continue
        language = cell.rsplit("/", 1)[1]
        mine = language in touched or (LEDGER in changed and cell in base)
        (failures if mine else warnings).append(cell)
    return failures, warnings


def _git(*args):
    return subprocess.run(["git", *args], cwd=REPO_ROOT, check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="origin/main", help="the branch this pull request merges into")
    args = parser.parse_args()

    base = json.loads(_git("show", f"{args.base}:{CACHE}"))["cell_categories"]
    head = json.loads((REPO_ROOT / CACHE).read_text(encoding="utf-8"))["cell_categories"]
    changed = _git("diff", "--name-only", f"{args.base}...HEAD").split()

    failures, warnings = judge(base, head, changed)
    for cell in warnings:
        print(f"::warning::{cell} is newly unexplained, but not because of this pull request")
    for cell in failures:
        print(f"::error::{cell} is newly unexplained: re-plant it, or add a validated ledger entry (docs/GATING.md)")
    total = sum(c == "unexplained" for c in head.values())
    print(f"{total} unexplained cell(s): {len(failures)} added here, {len(warnings)} new from elsewhere")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
