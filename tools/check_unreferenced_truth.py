"""Check every manifest's `unreferenced_functions` against docs/unreferenced_truth.json.

The manifest holds what the engine flags as never referenced (the input of
risk_dead_code, gitgalaxy#3266). The truth file holds which functions really are
unused, read from the sources by hand, with the reason for each language. A flag must
be in the truth, or be a known engine error recorded under `engine_gap` with its issue.

Usage:
    python tools/check_unreferenced_truth.py    # all languages; exit 1 on any difference

Reads committed files only: no engine and no scan. verify_language.py is what keeps
the manifests equal to the engine.
"""

import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TRUTH = REPO_ROOT / "docs" / "unreferenced_truth.json"
KEY = "unreferenced_functions"


def check(truth, manifest):
    """Problems (a list of strings) for one language."""
    if not truth.get("why"):
        return ["has no `why`"]
    gap = truth.get("engine_gap") or {}
    if gap and not re.fullmatch(r"[\w.-]+/[\w.-]+#\d+", gap.get("issue", "")):
        return ["`engine_gap` names no issue (owner/repo#N)"]
    wrong = gap.get("wrongly_flagged", {})
    if gap and not wrong:
        return ["`engine_gap` lists no function"]
    flagged = {}
    for section in ("fact_channels", "files"):
        for fname, entry in manifest.get(section, {}).items():
            if KEY in entry:
                flagged[fname] = set(entry[KEY])
            elif section == "files":
                return [f"{fname}: the manifest has no `{KEY}`"]
    problems = []
    for fname in sorted(set(flagged) | set(truth["unused"]) | set(wrong)):
        unused, known = set(truth["unused"].get(fname, [])), set(wrong.get(fname, []))
        got = flagged.get(fname, set())
        if both := unused & known:
            problems.append(f"{fname}: {sorted(both)} listed as unused and as wrongly flagged")
        if extra := got - unused - known:
            problems.append(f"{fname}: engine flags {sorted(extra)}, which the truth file does not explain")
        if missing := (unused | known) - got:
            problems.append(f"{fname}: truth file lists {sorted(missing)}, which the engine does not flag")
    return problems


def main():
    truth = json.loads(TRUTH.read_text(encoding="utf-8"))
    manifests = {p.parent.name: p for p in sorted((REPO_ROOT / "data").glob("*/expected_signals.json"))}
    problems = [f"{lang}: not in {TRUTH.name}" for lang in manifests if lang not in truth]
    problems += [f"{lang}: in {TRUTH.name} but has no manifest" for lang in truth if lang not in manifests and lang != "_meta"]
    for lang, path in manifests.items():
        if lang in truth:
            manifest = json.loads(path.read_text(encoding="utf-8"))
            problems += [f"{lang}: {p}" for p in check(truth[lang], manifest)]
    for line in problems:
        print(f"FAIL {line}")
    gaps = [lang for lang in manifests if truth.get(lang, {}).get("engine_gap")]
    print(f"{len(manifests)} languages checked, {len(problems)} problem(s), {len(gaps)} with a known engine error: {', '.join(gaps)}")
    return 1 if problems or not manifests else 0


if __name__ == "__main__":
    raise SystemExit(main())
