# Keyword Rosetta — Canonical Shell Specification

This is the authoring contract for every `data/<language>/` folder. It is written to be
handed verbatim to a model (or human) generating one language's version. The verifier
(`tools/verify_language.py`) is the reviewer: a folder that passes is correct by
construction; one that fails is either a bad generation or a real GitGalaxy engine bug —
both outcomes are the point of this corpus.

## Ground rules

1. **The code never needs to run.** GitGalaxy scans broken code. Do not add scaffolding,
   error handling, or realism beyond what this spec asks for. Every line must serve a
   planted signal, a decoy, or the minimal syntax the language requires.
2. **Functions only — no classes, no methods, no types-with-bodies.** `class_start`
   expected = 0 is a deliberate false-positive tripwire in every language. If the
   language cannot express a free function (e.g. COBOL uses paragraphs, SQL uses
   statements), use its closest function-shaped construct — the same convention
   GitGalaxy's tri-comparison ledger already applies.
3. **Every keyword occurrence is deliberate.** Take token-signal keywords from this
   language's generated menu (`docs/menus/<language>.json`) — never from memory. If a
   menu keyword can't be written syntactically in this language without dragging in
   other signals, pick the next menu keyword.
4. **Exact counts.** Each planted signal appears the exact number of times listed below.
   Incidental extra matches (e.g. a `for` needed as glue syntax) must be counted into
   the manifest, not left unrecorded — prefer restructuring to avoid them.
5. **Length is not planted.** How many lines, tokens or total keyword matches a shell
   comes to is a property of the language, not a target: never pad or compress a shell to
   move `total_loc`, `coding_loc`, `token_mass`, `keyword_hits`, `avg_func_loc` or
   `comment_lines`. The bias report treats those six as context, not consistency claims (docs/GATING.md, "Program length is
   context").

## File layout (per language folder)

```
data/<language>/
  <manifest>              # the language's idiomatic minimal project file, if it has one
                          # (package.json, Cargo.toml, go.mod, Makefile, *.gemspec, ...)
  main.<ext>              # entry: imports/includes a; calls probe functions
  a.<ext>                 # imports b
  b.<ext>                 # imports c
  c.<ext>                 # leaf, no imports
  expected_signals.json   # ground truth (schema below)
```

The import chain **main → a → b → c** must be real, resolvable import/include/require
statements in that language's syntax — it is the known-shape dependency DAG that
cross-checks `network_risk_sensor.py`. These import statements ARE the planted
`import` signal occurrences (1 per file for main/a/b, 0 for c).

## The probe functions

Twelve probe functions, distributed: `main.<ext>` holds probes 1–3 plus the entry
function, `a.<ext>` holds 4–6, `b.<ext>` holds 7–9, `c.<ext>` holds 10–12. Names are
`probe_<signal>` adapted to the language's naming convention (`PROBE-BRANCH` in COBOL,
`probeBranch` where snake_case is unidiomatic — keep the two words recognizable).

| # | Function | Signal planted | Count | Class |
|---|---------------------|----------------------|-------|------------|
| 1 | probe_branch | `branch` | 3 | token |
| 2 | probe_io | `io` | 3 | token |
| 3 | probe_risk | `high_risk_execution`| 2 | token |
| 4 | probe_globals | `globals` | 2 | token |
| 5 | probe_test | `test` | 2 | token |
| 6 | probe_safety | `safety` | 2 | token |
| 7 | probe_bypass | `safety_bypasses` | 2 | token |
| 8 | probe_telemetry | `telemetry` | 2 | token |
| 9 | probe_state | `state_mutation` | 2 | token |
| 10 | probe_cleanup | `cleanup` | 2 | token |
| 11 | probe_debt | `fragile_debt` | 1 | comment |
| 12 | probe_todo | `planned_debt` | 1 | comment |

Structural signals are planted by the shell itself rather than by a dedicated probe:

- `func_start` / `args`: 13 function definitions total (12 probes + entry), each probe
  taking exactly **one** argument where the language expresses arguments.
- `import`: the main→a→b→c chain (3 occurrences corpus-wide).
- `doc`: one doc-comment on the entry function, in the language's doc idiom.
- `api` / `encapsulation` / `ownership` / `dead_code` / `spec_exposure`: plant **only if**
  this language's menu lists a plantable keyword or the language has a one-line idiomatic
  construct; otherwise record expected 0. These vary too much to force uniformly.
  `spec_exposure` joined the list with gitgalaxy#2732, which gave jcl and yaml the rule —
  it is planted as the language's own comment form wrapping a `[SPEC-n]` tag, and so far
  only in those two. Note that the engine's `spec_exposure` rules are not uniform across
  languages either: some anchor to the comment marker, some are bare bracket patterns, so
  check the language's actual rule before assuming a plant will match.

If a signal in the table has no plantable menu keyword for this language (Tier-2
languages, or a structural-only rule), record expected 0 in the manifest and move on —
never invent an occurrence the rule can't match.

## The engine-lens secret plant (gitgalaxy#2978 / #2979 evidence)

Beyond the registry signals, every language's `c.<ext>` carries **one comment-form
hardcoded secret** for the engine's security lens:

    api_key = "R0SETTA-PLANT-SECRET-2026"

wrapped in the language's own comment marker (makefile uses the colon form
`# api_key: "…"` — Make's `dead_code` comment rule reads `# name = value` as a commented
assignment, and the secrets regex accepts `:` and `=` alike; cobol uses the fixed-format
`      * ` comment). This is an **engine-lens plant**, not a registry plant: the lens
(`security_lens.py` `hardcoded_secrets`) scans the RAW file text, so a comment reaches it,
while every scored registry rule reads the prism code stream and never sees it — which is
what makes one line per language collateral-free. There is no manifest column
(`sec_hardcoded_secrets` is an engine input, the `[SPEC-2732]` arrangement); the expected
reading is **exactly 1 hit per language**, `risk_secrets_risk` uniform across the 44
languages the lens runs on, and 0 for markdown/yaml, whose inert-format skip is ledgered as
`secrets-lens-inert-formats` (gitgalaxy#2978). Two traps the placement avoids, learned from
the engine source: a secret within 5 lines of a telemetry/debug-print sink is amplified ×50
(`c.<ext>` carries neither probe), and a value under 16 chars or containing spaces does not
match the lens at all. The formula's length dependence is gitgalaxy#2979 — do not "fix" it
corpus-side by tuning file lengths.

## Decoys (all recorded; every decoy expects 0 extra -- a string decoy is inert wherever the engine masks string literals)

Decoys cross the two detection surfaces in both directions:

1. **Comment decoy** — the assertion is **per language, not per file**: `main.<ext>`
   carries one comment whose prose fires **2+ of the language's own code-stream rules**,
   e.g. `# this probe never calls eval and has no while loop`. Must contribute nothing:
   tests `prism.py` comment stripping. Design rules (keyword-rosetta#73):
   - The test is the **prose with the comment marker stripped**. A rule that fires only
     *with* the marker is comment-anchored (`dead_code`, `spec_exposure`, the debt family,
     `doc`, `ownership`) and does not count — those rules are *supposed* to read comments,
     so counting them would make a decoy pass while asserting nothing about stripping.
   - Use words the language's **own** rules match, checked against the live compiled rules.
     Generic prose asserts nothing: `# decoy: tidy remarks stay in prose` fires nothing in
     any language, and 67 of the corpus's 180 decoy lines were that shape until #73.
   - Prefer keywords whose rules are already manifest keys (the planted family), so the
     `signals` list needs no new key. Spill into a non-planted rule is fine and goes in
     `outcome`; it is stripped along with everything else.
   - The other three files' `decoy:` lines are **shell furniture**, not decoys — they keep
     the four files parallel and are not recorded. Only the `main.<ext>` one is.
   - Skip only if the language has no code-stream rules at all (markdown: every signal
     rule is `None`, so there is nothing a comment could shield).
2. **String decoy** — one **danger-only** string literal per language, e.g.
   `msg = "plain eval decoy text"`. Since gitgalaxy#9628 / #9659 the engine masks string
   literals out of the code stream by default (python, the brace languages, ruby, shell,
   perl, r, julia, lua, powershell, elixir, erlang, haskell, ocaml, fsharp, scheme,
   matlab). In those languages the decoy is **inert: expected 0 on `high_risk_execution`**,
   and it asserts exactly one question: *does the masker blank a keyword inside a literal?*
   (Before the masking, strings counted -- gitgalaxy#2535 -- and the decoy expected +1; a
   language whose engine profile still does not mask keeps +1 and records it in the
   decoy's `outcome`. Verify, don't assume: `verify_language.py` is the judge.) Never plant
   a REAL signal inside a literal -- a masked language reads it as 0 (shell's
   `: "$PATH"` globals plant did, and was re-planted as `: ${PATH}`).
   Design rules (keyword-rosetta#17 — each learned the hard way):
   - The literal contains **one** danger keyword plus neutral filler words only. Check
     every filler word against the language's whole menu; the `--report` run settles it.
   - Never pick a danger keyword that doubles as a **branch** keyword (fortran's `GOTO`):
     the phantom branch context triples nearby mutations in the score layer's weighted
     view (`state-flux-branch-weighting`; since gitgalaxy#2815 the recorded
     `state_mutation` is the raw count, but `risk_state_flux` still moves) and muddies
     the read. Fortran uses `ASSIGN`.
   - Use the language's **own** danger vocabulary (rust: `abort`, not `eval` — a keyword
     its rule can't match tests nothing; that morphology mismatch masqueraded as
     "shielding" for months).
   - Place the literal **inside a probe function containing no safety keywords**.
     Module-level code falls back to flat 500-char-radius dampening
     (`apply_dampener_correlations`' docstring), where an unrelated function's `assert`
     can silently dampen the danger hit — function-scoped placement keeps the Silencer
     Region out of the experiment.
   - Skip only if the language has no string literals.
   The retired shared sentence (`"if eval fails, try open"`) conflated this question with
   the Silencer Region dampener — see `string-literal-selective-shielding`. A shell MAY
   additionally plant a deliberate danger+safety literal to exercise the dampener, but
   only as its own separate, documented decoy entry.
3. **Reverse decoy** — one code identifier built from a comment-surface keyword, e.g.
   a variable named `HACK_LEVEL` (fragile_debt's `HACK` must only count in comments in
   languages whose rule is comment-anchored; where the rule matches anywhere, record
   it as a planted occurrence instead — the menu + a verifier run settles which).
4. **The `#hack` tag** — probe_debt's comment is written as the tech-debt tag itself
   (`# HACK: shortcut, see rosetta spec`), the corpus's one deliberate tech-debt marker
   per language.
5. **Graph Block-Comment Decoy** — one multi-line block comment per language that wraps
   a fake function call, e.g. `/* phantom_decoy_call() */`. This asserts that the engine's
   generic literal shielder successfully blanks out block comments before extracting the
   Information Flow Graph (`calls_out_to`), ensuring phantom calls do not leak into the
   network topology.

## expected_signals.json schema

```json
{
  "language": "python",
  "tier": 1,
  "generator": "claude-sonnet-5 | human | <model-id>",
  "files": {
    "main.py": {"branch": 3, "io": 3, "high_risk_execution": 2, "func_start": 4, "...": 0},
    "a.py":    {"...": 0}
  },
  "decoys": [
    {"file": "main.py", "line_hint": "never calls eval", "surface": "comment", "signals": ["high_risk_execution", "branch"]},
    {"file": "a.py", "line_hint": "HACK_LEVEL", "surface": "code", "signals": ["fragile_debt"]}
  ],
  "notes": "anything non-obvious about how this language expresses the shell"
}
```

Only list keys with nonzero expectations plus every key the verifier should assert as
zero (`class_start` always among them). The verifier treats unlisted keys as
"don't-care" — but `class_start`, and every signal named in a decoy, must be listed.

## Engine facts learned from the python reference (2026-08-31)

Verified empirically; every generator must account for them:

1. **Files must be git-committed before verification.** GalaxyScope's census walks
   git-tracked files — an untracked folder scans as "0 files mapped".
2. **`api` is the rule count; the orphan conversion is pinned separately**
   (gitgalaxy#2729). The Contextual Baseline Fix (`galaxyscope.py` ~2228) adds a
   file's `unreferenced_by_name` (uncalled functions) to its `api` when another file
   imports it. The gate reads the pre-adjustment `raw_arch_api` as `api` — what the
   language's api rule actually matched — and records the conversion under
   **`api_orphan_credit`** (= `arch_api − raw_arch_api`). With the spec's main→a→b→c
   chain and uncalled probes, expect `api_orphan_credit = defs` in a/b/c and 0 in
   main; list it in every manifest, it is the gate's proof the chain resolved. Plant
   `api` as an explicit public surface in the language's own vocabulary (`pub`,
   `public`, `export`, a capitalised Go name, `EXPOSE`, ...) on every probe function
   the rule can see; where the language has no such construct the shell can carry,
   record 0 and cite the ledger shape (docs/GATING.md "What `api` asserts").
3. **String literals are masked in the languages the engine's masker covers** (gitgalaxy#9628,
   #9659, 2026-11-29): a keyword inside a literal contributes 0 there, and the string decoy is
   inert. The text below is the PRE-masking history (gitgalaxy#2535, corrected 2026-09-01),
   still true for any language the masker does not cover yet: the engine never stripped or
   masked strings from the code stream, for any signal, in any language. The earlier "selective shielding" reading (this
   fact's original text) was the Silencer Region dampener (`high_risk_execution ←
   safety`, 500-char radius) firing on the old decoy sentence's accidental `try`,
   plus rust's danger-vocabulary mismatch — see `string-literal-selective-shielding`.
   Corollaries every author must respect: a branch keyword in a literal creates real
   flux context (×3 on nearby mutations) and a safety keyword in a literal really
   dampens a nearby danger hit — since gitgalaxy#2815 both land only in the score
   layer's weighted view (`risk_state_flux`, safety), never in the recorded count a
   manifest pins. Bake every literal keyword into the file's expected counts and
   describe it in the decoy's `outcome` field.
4. **Go's `doc` is godoc's, per comment block** (gitgalaxy#9879, 2026-12-01): one hit per comment block
   directly above a top-level declaration (`func`/`type`/`var`/`const`/`package`, no blank line between), not
   one per `//` line. The two-line header every Go shell opens with sits directly above `package main`, so it
   counts once per file as the package doc -- a property of the shell, not a plant (main.go doc 2 = header +
   the planted entry comment; c.go doc 1 = header only). Comments inside bodies and trailing comments count 0.
5. **Known keyword overlaps** (record, don't avoid): `assert` hits both `safety`
   and `test`; `os.`/`sys.` prefixes needed for `globals` also hit python-family
   `io`. Every language will have its own — the report run reveals them.

## Authoring workflow

1. `python tools/keyword_menu.py <language>` — regenerate and read the menu.
2. Write the four files + manifest stub per this spec, **git add + commit them**.
3. `python tools/verify_language.py <language> --report` — read every observed
   count; explain each delta from your planted intent (overlap? decoy surface?
   engine semantic?) before accepting it. An unexplainable delta is a stop-and-
   investigate, possibly a real engine bug — never bless a number you can't
   account for.
4. Lock the manifest, then `python tools/verify_language.py <language>` must PASS.
5. Record any spec deviation the language forced in the manifest `notes` field.
