"""Verify one language folder end-to-end: galaxyscope scan vs expected_signals.json.

Runs the real galaxyscope CLI (--db-only) over data/<language>/ — deliberately the
full pipeline (aperture, prism, detector, census), not a direct detector call, so
file-exclusion bugs (gitgalaxy#2512 class) surface as missing files here.

Usage:
    python tools/verify_language.py python              # gate: diff vs manifest, exit 1 on mismatch
    python tools/verify_language.py python --report     # print every nonzero observed signal per file
    python tools/verify_language.py python --engine <gitgalaxy-worktree>   # measure against a branch

Environment:
    GALAXYSCOPE_BIN  path to the engine's `gitgalaxy`, or to `galaxyscope` in an engine from
                     before gitgalaxy#12084 (default: whichever is on PATH)
    GITGALAXY_PATH   gitgalaxy checkout, for the SHORT_KEY_MAP schema (see _registry.py)

`--engine <worktree>` sets all three (GALAXYSCOPE_BIN, GITGALAXY_PATH, PYTHONPATH) the
way `_registry.apply_engine` documents, instead of the env-var recipe every
rule-contract-audit session was hand-writing (keyword-rosetta#113).

What a manifest key asserts (gitgalaxy#2729):
    Every signal key is the recorder column SHORT_KEY_MAP names for it, EXCEPT the
    ones in RAW_COLUMNS, which read the engine's pre-adjustment snapshot instead.
    galaxyscope's Contextual Baseline Fix rewrites `api` in place for any imported
    file (its uncalled functions become API surface), so the adjusted arch_api
    column let 36 of 44 languages pass `api` without their api rule matching
    anything. `api` now asserts what the rule found; the conversion is pinned
    separately as `api_orphan_credit` (DERIVED_KEYS) because it is also the gate's
    only proof that the main->a->b->c import chain resolved.
"""

import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _registry

sys.argv[1:] = _registry.consume_engine_arg(sys.argv[1:])
from _registry import GITGALAXY_PATH

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def scan_command(binary):
    """The argv that starts a scan. gitgalaxy#12084 made the scan `gitgalaxy scan`; an engine from before it
    installs `galaxyscope`. Both are accepted, so this repo works on either side of that merge."""
    return [binary, "scan"] if pathlib.Path(binary).stem == "gitgalaxy" else [binary]


# An old engine installs a `gitgalaxy` too, one with no `scan`, so its `galaxyscope` is looked for first.
GALAXYSCOPE_BIN = os.environ.get("GALAXYSCOPE_BIN") or shutil.which("galaxyscope") or "gitgalaxy"


# Signals whose manifest key reads the recorder's RAW (pre-adjustment) column rather
# than the one SHORT_KEY_MAP names. gitgalaxy#2536 added the snapshots; #2729 is why
# the gate reads them: `api` must assert the api RULE, not rule + converted orphans.
# Same map bias_report.py's RISK_INPUT_COLUMNS uses for the derivation edges.
RAW_COLUMNS = {"api": "raw_arch_api"}

# Synthetic manifest keys computed from two recorder columns: key -> (minuend,
# subtrahend). `api_orphan_credit` = arch_api - raw_arch_api = the orphans the
# Contextual Baseline Fix converted into API surface for an imported file. Expect
# it to equal the file's uncalled function count in a/b/c and 0 in main (popularity
# 0): a nonzero value is the proof the import chain resolved (ledger
# api-contextual-baseline-fix).
DERIVED_KEYS = {"api_orphan_credit": ("arch_api", "raw_arch_api")}

# Per-file manifest keys aggregated from function_data (gitgalaxy#2908 Phase 2):
# SUM of a per-function 0/1 column, joined to file_data by file_id. Unlike
# RAW_COLUMNS/DERIVED_KEYS above (same-row file_data arithmetic), these read a
# child table, so they get their own query in observed_signals() and their own
# missing-column guard: a scan DB from a pre-#2908 engine has a function_data
# table (CREATE TABLE IF NOT EXISTS won't retrofit an old one) but no
# is_public/is_documented columns on it. PRAGMA-introspecting function_data,
# mirroring the file_data introspection already below, just omits these keys
# for that DB instead of faulting. A manifest that doesn't carry these keys
# verifies unchanged either way: the compare loop in verify() only checks keys
# present in the manifest's file entry.
UNIT_AGGREGATE_KEYS = {"units_public": "is_public", "units_documented": "is_documented"}

# Per-file manifest key listing, by name, the functions the engine flags as never
# referenced (gitgalaxy#3266, the input of risk_dead_code). Names rather than a count,
# so one wrong flag cannot hide behind another that went away. What each list SHOULD
# be, and why, is docs/unreferenced_truth.json (tools/check_unreferenced_truth.py).
UNREFERENCED_KEY = "unreferenced_functions"


def _signal_columns():
    """{db_column: signal_key} for every SIGNAL_SCHEMA entry (RAW_COLUMNS applied)."""
    if GITGALAXY_PATH not in sys.path:
        sys.path.insert(0, GITGALAXY_PATH)
    from gitgalaxy.recorders.record_keeper import RecordKeeper
    from gitgalaxy.standards.analysis_lens import RECORDING_SCHEMAS

    keeper = RecordKeeper()  # only need the mapping; build it via a throwaway instance
    schema = RECORDING_SCHEMAS.get("SIGNAL_SCHEMA", [])
    return {
        RAW_COLUMNS.get(key, keeper.SHORT_KEY_MAP.get(key, key)): key for key in schema
    }


def scan(language_dir, out_dir):
    """Run galaxyscope --db-only and return the produced sqlite path."""
    before = set(out_dir.glob("*"))
    result = subprocess.run(
        [*scan_command(GALAXYSCOPE_BIN), str(language_dir), "--db-only"],
        cwd=out_dir,
        capture_output=True,
        text=True,
        timeout=600,
    )
    dbs = sorted(p for p in out_dir.rglob("*.db") if p not in before)
    if result.returncode != 0 or not dbs:
        sys.stderr.write(result.stdout[-2000:] + result.stderr[-2000:])
        raise RuntimeError(
            f"galaxyscope failed (rc={result.returncode}, dbs found: {dbs})"
        )
    return dbs[0]


def observed_signals(db_path, colmap):
    """{file_name: {signal_key: count}} for all scanned files, plus the file list."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    have = {r[1] for r in conn.execute("PRAGMA table_info(file_data)")}
    cols = [c for c in colmap if c in have]
    derived = {k: v for k, v in DERIVED_KEYS.items() if all(c in have for c in v)}
    extra = sorted({c for pair in derived.values() for c in pair} - set(cols))
    rows = conn.execute(
        f"SELECT file_name, file_path, {', '.join(cols + extra)} FROM file_data"
    ).fetchall()
    out = {}
    for row in rows:
        signals = {colmap[c]: (row[c] or 0) for c in cols}
        for key, (minuend, subtrahend) in derived.items():
            signals[key] = (row[minuend] or 0) - (row[subtrahend] or 0)
        signals["expected_function_nodes"] = {}
        out[row["file_name"]] = signals

    func_have = {r[1] for r in conn.execute("PRAGMA table_info(function_data)")}
    if all(c in func_have for c in UNIT_AGGREGATE_KEYS.values()):
        agg_select = ", ".join(
            f"SUM(function_data.{col}) AS {key}" for key, col in UNIT_AGGREGATE_KEYS.items()
        )
        unit_rows = conn.execute(
            f"SELECT file_data.file_name AS file_name, {agg_select} "
            "FROM file_data LEFT JOIN function_data "
            "ON function_data.file_id = file_data.id "
            "GROUP BY file_data.id"
        ).fetchall()
        for row in unit_rows:
            signals = out.setdefault(row["file_name"], {})
            for key in UNIT_AGGREGATE_KEYS:
                signals[key] = row[key] or 0
                
    if "calls_out_to" in func_have and "func_name" in func_have:
        cols_to_pull = [c for c in func_have if c not in ("id", "file_id", "func_name")]
        query = f"SELECT file_data.file_name, function_data.func_name, {', '.join(f'function_data.{c}' for c in cols_to_pull)} FROM file_data JOIN function_data ON function_data.file_id = file_data.id"
        graph_rows = conn.execute(query).fetchall()
        for row in graph_rows:
            if row["file_name"] not in out:
                continue
            signals = out[row["file_name"]]
            
            # Use expected_function_nodes instead of expected_calls_out_to
            if "expected_calls_out_to" in signals:
                del signals["expected_calls_out_to"]
                
            nodes_dict = signals.setdefault("expected_function_nodes", {})
            node_metrics = {}
            for c in cols_to_pull:
                val = row[c]
                signal_key = colmap.get(c, c)
                if signal_key == "calls_out_to":
                    try:
                        node_metrics[signal_key] = json.loads(val) if val else []
                    except Exception:
                        node_metrics[signal_key] = []
                else:
                    node_metrics[signal_key] = val or 0
            nodes_dict[row["func_name"]] = node_metrics

    if "is_unreferenced" in func_have:
        for signals in out.values():
            signals[UNREFERENCED_KEY] = []
        for row in conn.execute(
            "SELECT file_data.file_name AS file_name, function_data.func_name AS func_name "
            "FROM function_data JOIN file_data ON function_data.file_id = file_data.id "
            "WHERE function_data.is_unreferenced = 1 ORDER BY function_data.func_name"
        ):
            out[row["file_name"]][UNREFERENCED_KEY].append(row["func_name"])

    has_scarcity = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='scarcity_bound_data'"
    ).fetchone()
    if has_scarcity:
        sb_rows = conn.execute(
            "SELECT file_data.file_name AS file_name, "
            "COUNT(scarcity_bound_data.id) AS total_cnt, "
            "COALESCE(SUM(scarcity_bound_data.symbolic), 0) AS sym_cnt "
            "FROM file_data LEFT JOIN scarcity_bound_data "
            "ON scarcity_bound_data.file_id = file_data.id "
            "GROUP BY file_data.id"
        ).fetchall()
        for row in sb_rows:
            signals = out.setdefault(row["file_name"], {})
            signals["scarcity_bounds"] = row["total_cnt"] or 0
            signals["scarcity_bounds_symbolic"] = row["sym_cnt"] or 0

    return out


def verify(language, report=False):
    language_dir = REPO_ROOT / "data" / language
    manifest_path = language_dir / "expected_signals.json"
    if not language_dir.is_dir():
        print(f"no such language folder: {language_dir}")
        return 1

    colmap = _signal_columns()
    with tempfile.TemporaryDirectory(prefix=f"rosetta_{language}_") as tmp:
        db_path = scan(language_dir, pathlib.Path(tmp))
        observed = observed_signals(db_path, colmap)

    if report:
        print(f"=== observed nonzero signals: {language} ===")
        for fname in sorted(observed):
            nonzero = {k: v for k, v in sorted(observed[fname].items()) if v}
            print(f"\n{fname}:")
            for k, v in nonzero.items():
                print(f"  {k:32s} {v}")
        return 0

    if not manifest_path.exists():
        print(f"missing {manifest_path} — run with --report and author it first")
        return 1
    manifest = json.loads(manifest_path.read_text())

    failures = []
    expected_files = manifest.get("files", {})
    for fname, expectations in expected_files.items():
        if fname not in observed:
            failures.append(f"{fname}: NOT SCANNED (aperture/census exclusion? gitgalaxy#2512 class)")
            continue
        for key, want in expectations.items():
            got = observed[fname].get(key)
            if got is None:
                failures.append(f"{fname}: signal {key!r} not in scan schema")
            elif key == "expected_function_nodes":
                for func_name, expected_metrics in want.items():
                    if func_name not in got:
                        failures.append(f"{fname}: expected function '{func_name}' but it was not extracted")
                        continue
                    actual_metrics = got[func_name]
                    for metric_name, expected_val in expected_metrics.items():
                        actual_val = actual_metrics.get(metric_name)
                        if actual_val != expected_val:
                            failures.append(f"{fname} -> {func_name}: {metric_name} expected {expected_val}, got {actual_val}")
            elif got != want:
                failures.append(f"{fname}: {key} expected {want}, got {got}")
    for fname, expectations in manifest.get("fact_channels", {}).items():
        if fname not in observed:
            failures.append(f"{fname}: NOT SCANNED (fact_channels entry missing from scan)")
            continue
        for key, want in expectations.items():
            got = observed[fname].get(key)
            if got is None:
                failures.append(f"{fname}: fact channel {key!r} not in scan schema")
            elif got != want:
                failures.append(f"{fname}: {key} expected {want}, got {got}")

    for fname in observed:
        if fname not in expected_files and fname in {"main", "a", "b", "c"}:
            failures.append(f"{fname}: scanned but missing from manifest")

    if failures:
        print(f"FAIL {language}: {len(failures)} mismatch(es)")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"PASS {language}: {sum(len(v) for v in expected_files.values())} assertions across {len(expected_files)} files")
    return 0


def main(argv):
    if not argv[1:]:
        print(__doc__)
        return 2
    language = argv[1]
    return verify(language, report="--report" in argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
