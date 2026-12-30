# The Self-Improvement Gate

How a number gets into (or changed in) an `expected_signals.json` manifest. Modeled
deliberately on GitGalaxy's tri-comparison system (`docs/self_scan/tri_comparison_README.md`
in the gitgalaxy repo): no raw number is ever trusted just because a tool printed it, and no
deviation is ever baked into a baseline without a recorded, human-checkable verdict.

## The core rule

**A manifest may only encode numbers whose every deviation from planted intent has a
`status: "validated"` entry in `deviation_ledger.json`.** "Deviation from planted intent"
means: the observed count differs from what the SPEC's probe table says was planted —
an overlap, a decoy that counted, an engine adjustment, anything. A deviation nobody can
explain is a stop-and-investigate, possibly a real engine bug — never bless it.

This is the same bar `tri_comparison_ledger.py`'s `has_open_question()` enforces for chart
badges: verified means someone (human, or an agent standing in for one) read the actual
evidence and recorded *why*, not that the numbers looked plausible.

## Ledger entry lifecycle (mirrors the tri-comparison ledger)

One entry per **deviation shape** (signal / cause / which languages exhibit it), not per
occurrence — a shape appearing in 30 languages is one systematic cause, not 30 findings.

1. **Born `unvalidated`** the moment a `--report` run shows a delta the author can't
   immediately tie to an existing validated shape.
2. **Investigated**: read the real source + the relevant engine rule/code path; a micro-repro
   (two minimal files differing only in the suspected cause, scanned for real) is the
   preferred evidence form — see the entries below for two worked examples.
3. **Validated** with a free-text `verdict` and a `disposition`:
   - `engine-semantic` — deliberate GitGalaxy behavior; bake into manifests, document in
     SPEC.md "Engine facts".
   - `keyword-overlap` — two rules legitimately match the same token; bake in, note in
     manifest.
   - `upstream-bug` (or `upstream-question`) — file a gitgalaxy issue, record its number,
     bake the *current* behavior in (the corpus measures what the engine does, not what it
     should do).
4. **When an upstream fix lands**: the affected manifests change in the same PR that flips
   the entry's `still_reproduces` to `false` — and from then on the entry explains nothing:
   the reports skip retired entries, so a cell that still deviates after the fix needs a live
   cause of its own (2026-09-06: three cells had coasted on a retired entry for four days) — never delete the entry, never flip
   `still_reproduces` by hand without a fresh verifying scan. This is the "self-improvement"
   loop: corpus finds → issue filed → engine fixed → corpus re-baselined, with the ledger
   as the audit trail connecting all three. **Closing the issue is not a step in that loop**
   and moves nothing on its own — the entry stays live and its cell keeps whatever colour its
   disposition implies — which is why `tools/ledger_issue_check.py` (below) watches the
   `upstream_issue` field for exactly this drift.

## What gates on the ledger

- **Per-language PRs** (the fan-out): the generating model must cite, in the manifest
  `notes` and/or decoy `outcome` fields, which ledger entries cover its deviations. A PR
  introducing an unexplained delta is rejected by review even if `verify_language.py`
  passes — passing only proves internal consistency, not that the numbers were understood.
- **Manifest edits**: any diff to an existing `expected_signals.json` must reference the
  ledger entry (new or updated) that justifies it — exactly the golden-master re-bless
  discipline from gitgalaxy's Differential Scan protocol, scaled down.
- **The bias report**: `tools/bias_report.py` output is only meaningful over languages whose
  manifests are fully gated; a language with open `unvalidated` entries is flagged in the
  report rather than silently included.

## Relationship to gitgalaxy's own gates

This corpus is inside gitgalaxy's CI: its `rosetta-audit` check runs `verify_language.py`
across every folder here (at this repo's `main`) against each engine PR's build, and reports
which languages that build moves — modelled on gitgalaxy's tri-comparison audit, and like it
advisory and baseline-gated. An engine PR that changes corpus-observed counts merges first;
the manifests + ledger here are re-blessed against engine main afterwards. See "Cross-repo
flow" below.

## Working a per-language tracking issue

The end-to-end workflow for sweeping one language's deviations (gitgalaxy epic #2560's
per-language children) — classification taxonomy, engine-vs-corpus fix routing, the ledger
and re-baseline steps above, cross-repo PR ordering, and close-out — is packaged as the
`rosetta-language-sweep` skill (`.claude/skills/rosetta-language-sweep/SKILL.md`).
`tools/language_deviations.py <lang>` prints the live vs-median band table it triages from.
The first full sweep (jcl: issue #2581 → gitgalaxy#2610 + this repo's PR #4) is the worked
example, and gitgalaxy's `docs/language_status/jcl.md` §10 is its capstone write-up.

## Cause categories: what a red cell *is*

A verdict (ledgered / derived / undefined / unexplained) says whether a red cell is accounted
for. It does not say what the cell is, and the consistency badge paints every out-of-band cell
the same red — a validated "this language cannot express that" and an open engine defect look
identical on the chart. That conflation is why the epic kept reading as an extraction problem
(gitgalaxy `docs/contract_roadmap.md` §1). `bias_report.py` therefore folds every gated red
cell into one **cause**, from the dispositions of the entries that explain it, most severe
first where an entry list mixes them:

| cause | from | right response |
|---|---|---|
| `unexplained` | no verdict | investigate; the gate fails on these |
| `extraction` | `upstream-bug`, `upstream-question`, `engine-defect`, `keyword-overlap` | a rule contract, audited per family (gitgalaxy `rule-contract-audit` skill) |
| `correlation` | the named entries in `CORRELATION_ENTRIES` (a proximity pair edited the recorded count) | roadmap Phase 2 moves the weight out of the count |
| `scoring` | `engine-semantic` | a formula contract (roadmap Phase 4), or leave as documented design |
| `inherency` | `intended-morphology`, `language-morphology`, or an `undefined` quotient | nothing — declare it (contract-level `n/a`, roadmap Phase 3) |
| `echo` | `derived` | nothing — never count it in a headline |

The report's "What the red cells are" section prints the split, the **open-defect share**
(`unexplained` + `extraction` + `correlation` cells over every comparable cell of the gated
metrics — the number the badge cannot express), and the ledger entries whose signal × language
cross-product explains no out-of-band cell at all (keyword-rosetta#75's decay check). Both ride
in `docs/bias_data.json` as `cell_categories` and `open_defect_share`. That check is
whole-entry and so cannot see an entry decaying a token at a time; `tools/ledger_orphan_check.py`
(below) is its per-token refinement, and the two never disagree — an entry the decay check lists
is one whose every token the orphan audit calls dead. Nothing here changes a
verdict or `--gate`; the categories are a lens on the same cells, and a disposition still means
what the lifecycle above says it means.

## n/a (incomparable) semantics

A signal whose rule is `None`/absent in the language's `LANGUAGE_DEFINITIONS` entry can never
be reported nonzero by the engine — a measured 0 there means "**not expressible as measured**",
not "the engine found nothing". The bias tooling (`bias_report.py`, the chart,
`findings_report.py`, `language_deviations.py`) renders those cells **n/a**: excluded from
medians, deviation bands, and consistency scores, never counted as −100% divergence. (`api` was
exempt from this inference while the gate read the adjusted `arch_api` column, which the
orphan-conversion mechanism synthesizes even where no rule exists; since gitgalaxy#2729 the
gate reads the raw rule count — see "What `api` asserts" below — and the exemption survives
only for the derived cells, next section.)

**Filling a `None` rule flips the cell to comparable — plan the corpus edit with it.** Because
n/a rests on rule *absence*, an engine PR that adds the missing rule ends the exemption whether
or not the corpus has anything for it to match. If the shell plants no instance of the new
idiom, the cell resolves to a measured `0` and is scored against the median like any other
number — turning a documented incomparability into a fresh red cell. Filed engine issues of the
"missing rule" shape (gitgalaxy#2644 yacc `class_start`, #2645 html `high_risk_execution`,
#2646/#2647 yaml `ownership`/`cleanup`) are therefore **paired work**: the rule and the plant
land together, or the rule waits. Before assuming a rule addition is corpus-inert, grep
`data/<lang>/` for the idiom it matches — on 2026-09-02 all four of the above would have
manufactured red cells, because the corpus contains no `%union`, no `srcdoc`, no `author:` and
no teardown verb.

Two hard rules keep n/a from becoming a rug:

1. **n/a is mechanical, correctness is not.** The n/a marker only states what the registry
   says today. Whether the absence is *right* is a bucket-2 question in the
   `rosetta-language-sweep` skill — jcl's `safety` rule was `None` until gitgalaxy#2610 proved
   JCL has real error-handling morphology (`COND=`). An absence is either real morphology
   (→ ledger it) or a missing-rule engine gap (→ file it); it is never simply fine.
2. **Unreviewed absences stay loud.** An n/a cell with no validated ledger entry naming that
   language AND that signal (the entry's `signal` field is a `|`-separated list) is rendered
   with a warning marker (†/⚠) in every report, and `language_deviations.py` exits nonzero on
   it. The worked example of "reviewed": `jcl-2610-rebaseline-residual-morphology` covers
   jcl's `cleanup|doc|test|globals` with the reasoning for each.

### Derived metrics (the `risk_*` columns)

> These are the vectors the report/chart now display under the gitgalaxy#2991
> "Structural Surface Profile" vocabulary (`risk_api_exposure` → *connectivity*,
> `risk_state_flux` → *mutation_surface*, …). That rename is display-only: `risk_*`
> stays the emitted DB column / JSON key, and everything below — the n/a rules,
> the dependency map, the ledger `signal` field — keys off `risk_*`. See the
> engine's `docs/vectors.md`.

The rule above governs *planted signals*. The `risk_*` columns are one step downstream —
formulas over those same signals — and until now had no n/a mechanism at all, so a language
whose every input was structurally absent was scored as a −100% outlier against languages
that actually measured something. (markdown defines **no** rules whatsoever; it was red on
every risk column for having nothing to measure.)

A derived metric is n/a for a language only when **all four** hold:

1. its formula consumes at least one registry-governed signal;
2. every one of those signals has a `None` rule for that language;
3. it consumes no engine-derived input — `unreferenced_by_name`, `duplicate_logic`, the `sec_*`
   family — that can be nonzero no matter what the registry says;
4. the scan confirms the observed value really is **0**.

Condition 4 is not decoration. Rule absence alone is *not* sufficient for a derived metric,
because these formulas also read structure the registry does not govern: LOC, doc lines, the
call graph, popularity. Two live cells prove it — `jcl/risk_api_exposure` = 8.67 and
`html/risk_verification` = 0.92 both have every registry input absent and still measure
something. Those are reported as **mismatches** and left comparable, never absorbed: a
mismatch means either the dependency map is incomplete or the engine synthesizes the input
downstream of the registry, the way orphan conversion synthesizes `api` (ledger
`api-contextual-baseline-fix`).

The dependency map is **derived live** from the engine's risk assembly
(`gitgalaxy/metrics/signal_processor.py`), never hand-copied — same doctrine as the registry
loader. If the assembly stops looking the way the parser expects, `risk_dependencies()`
raises rather than returning a stale map that would quietly mark comparable cells n/a.

**Review status is inherited, not invented.** A derived n/a is a mechanical consequence of
its inputs' absences, so it counts as ledgered only when *every* governed input is itself
ledgered for that language; one unreviewed input keeps the derived cell marked `n/a†` too.
That is rule 2 above, composed — and it means `na_check.py` audits the planted 18 plus the
non-planted inputs those formulas read (`concurrency`, `encapsulation`, `sync_locks`,
`dead_code`, `spec_exposure`, `immutability_locks`, `reflection_metaprogramming`), a scope
the #2560 sweep never covered. Inputs to formulas that condition 3 already disqualifies are
excluded on purpose: demanding a ledger entry for `llm_api` in the 40 languages that do not
define it would be review theatre, not review.

The `api` exemption gets one extra turn here. `api` stays out of the *planted signal* n/a
table, but it is a governed input to `risk_api_exposure` and `risk_documentation`, and the
engine's scoring reads the **adjusted** `api` (rule hits plus converted orphans — see below),
so a language with no api rule can still score nonzero there (`jcl/risk_api_exposure` above).
A derived cell can therefore rest its n/a on `api` only when the scan confirms the 0, and those
absences are audited (`markdown/api`, `jcl/api`) even though they never appear as n/a signals:
otherwise the derived cell is marked `n/a†` with nothing in the baseline to explain the marker,
and the reviewer has no row to chase.

## What `api` asserts (gitgalaxy#2729)

galaxyscope's Contextual Baseline Fix rewrites `api` in place for any file another file
imports: its uncalled functions (`unreferenced_by_name`) are added to `api` and its census is
zeroed. The recorder keeps the pre-adjustment count in `raw_arch_api` (gitgalaxy#2536). Until
2026-09-04 the gate read the adjusted `arch_api` column, so every a/b/c manifest recorded its
three converted probes as `api` and **36 of the 44 languages with an api rule passed `api`
without the rule matching anything** (shell's rule is `^export NAME`; no probe exported;
go's is a capitalised `func`; every probe was lowercase). The manifests asserted the import
chain, not the rule.

Two keys now carry the two facts, and a manifest lists both:

- **`api`** reads `raw_arch_api`: what the language's api rule found. This is the planted
  signal in the SPEC's sense — the file's *declared* public surface, in the language's own
  vocabulary (`pub`, `public`, `export`, a capitalised Go identifier, an `EXPOSE` line, a
  `%define`), and 0 where the language has no such construct the shell can carry.
- **`api_orphan_credit`** is `arch_api − raw_arch_api`: the orphans the conversion credited.
  Expect the file's uncalled-function count in a/b/c and 0 in main (popularity 0). It is kept
  in the gate because it is the gate's only proof that the main→a→b→c chain resolved — the
  swift and fortran DAG bugs (`swift-import-capture-min-two-chars`,
  `fortran-use-case-insensitive-dag`) were caught through exactly this number.

`bias_report.py` was never fooled — it measured `raw_arch_api` as its own column and had the
ten rule-firing languages ledgered as the outliers (`api-column-is-rule-hits-only`) — but a
raw column whose corpus median is 0 asks no question. The corpus wave that followed the gate
change gives every language whose api rule accepts a construct the shell can carry an
explicit public surface; the languages that still read 0 or 1 are ledgered by shape, not by
language (`api-export-list-morphology`, `api-non-function-surfaces`, `api-no-plantable-idiom`).

## Inert metrics

A metric that records exactly 0 in **every** language is not 100% consistent — it asked no
cross-language question. `risk_churn` (a hardcoded `0.0` in the risk assembly) and
`risk_secrets_risk` (needs `sec_*` signals no corpus shell plants) were both being badged
100% and folded into the headline average, inflating it. They are now reported as **inert**
and excluded from the average, alongside the separate "no comparable median" list.

Two metrics have since left the list by gaining what they were missing. `risk_secrets_risk`:
the SPEC plants one comment-form secret in every language's `c.<ext>` (the engine-lens plant,
SPEC.md), so the column reads a uniform 25.0 in 44 languages — markdown and yaml read 0
because galaxyscope's security lens skips inert data formats (`secrets-lens-inert-formats`,
gitgalaxy#2978). `risk_churn`: it was never hardcoded — the chronometer's git gate failed for
any scan rooted at a repo subdirectory, which every corpus scan is; gitgalaxy#2976 fixed the
gate and churn/stability now read the corpus's real git history, reported in the never-gated
commit-age context group. A metric goes inert again the day its plant or its input pipeline
is removed, and the regen reports it automatically.

## Program length is context (gitgalaxy#2669 F.1)

Six columns — `total_loc`, `coding_loc`, `token_mass`, `keyword_hits`, and the two that are
length by definition, `avg_func_loc` (lines per function, over a planted 13) and
`comment_lines` (documentation *lines*, where the SPEC plants markers) — measure how long a
language's 12-probe program came out. The SPEC plants counts, never length: a Dockerfile with
the same 12 probes cannot be as long as the Java version without padding, and padding would
move the planted signals. On 2026-09-04 every procedural language sat within a few percent of
the `coding_loc` median, and the out-of-band tail was exactly the non-procedural shells
(markdown, m4, yacc, jcl, css, html, dockerfile, makefile, yaml, sqlite) plus the two dense
ones (haskell, scheme): 49 cells with no honest fix on either side.

The test for membership: *would a perfect engine give the same value for the same program at
two lengths?* If no by definition, the metric is size and belongs here. If yes but the engine
does not (`func_internal_density`, `cog_raw`), it stays gated — its spread is an engine finding
(gitgalaxy#2705), and demoting it would hide one.

**Vocabulary is context too.** `control_flow_ratio` and `structural_mass` are built on
`structural_boundaries`, a per-language keyword *tally* (solidity matches every
`uint|address|bool|string|mapping`, perl every `my`): the same program spans 16× across
languages on it while `coding_loc` spans 4.7×. They measure how the language spells the program,
not what it does. #2705 decided not to redefine `control_flow_ratio` (a pre-trained ML feature),
the finding is ledgered (`control-flow-ratio-denominator-is-a-vocabulary-tally`), and a ledgered
finding that can never turn green is a fixture, not a gate — so both are charted as context
(`vocabulary_metrics` in `docs/bias_data.json`), out of the consistency average and the gate.

The bias tooling therefore treats them as **context**: reported and charted, no badge, no share
in the consistency average, no verdict, never counted by `--gate`. Two consequences:

- A context column that is out of band for a language may still explain a `derived` cell there
  (`derived: inherits coding_loc`) — that is a deviation entering through length. A ledger
  entry saying "this program is shorter" is **not** a valid explanation for any cell and must
  not be written; the length itself is already accounted for by being context.
- `coding_loc` is the x-axis of the report's **length-leak check**: for each derived metric,
  across the languages whose measured inputs are all in band (content held equal) *and* that
  share the engine's strictness stratum (gitgalaxy#2653/#2718's Irc/Ot constants — the
  high-gap languages are largely the short shells, so a strictness effect would otherwise read
  as a length effect), the rank correlation against `coding_loc`. A leak (|rho| ≥ 0.6 over ≥ 8
  languages) is one finding on one engine formula — the same program at 46 lengths should
  score the same — filed as an engine design issue in the gitgalaxy#2655 shape. It never
  alters a cell's verdict. The stratum map is read off `analysis_lens.strictness_constants` at
  regen time and stored as `strata` in `docs/bias_data.json`.

## The language-level constant is design; unplanted inputs are not signals (gitgalaxy#2669 F.3)

`analysis_lens.LANGUAGE_STRICTNESS` gives every language four yes/no columns (static types,
enforced errors, memory safety, no implicit globals) and `strictness_constants()` turns the
count of `False` columns into the constants the risk formulas read: `Irc` = gaps, `Ot` =
1 + 0.1 × gaps. Wiki 08-03 documents this as deliberate (gitgalaxy#2653, implemented by
#2718 — which deleted the three hand-listed scoring tiers this section used to describe;
`signal_processor._get_tier` no longer exists). Against a global median it reads as bias:
languages sharing a gap count report identical risk values with inputs identical to the median
language. The report therefore bands each **constant-reading** risk metric against **the median
of its own strictness stratum**, prints the per-stratum medians as the documented offset, and
stores the stratum map (`strata`, keyed `irc0`…`irc4`) and the metric list
(`constant_sensitive`) in `docs/bias_data.json`. Which metrics read a constant is taken off the
engine source at regen time (`_registry.risk_dependencies` records `reads_constant`), never
hand-listed. A ledger entry that says "this language is loosely typed" is not a valid
explanation for any cell; the constant is already accounted for by the reference median.

**Not held equal:** the per-language × per-signal fidelity coefficients
(`gitgalaxy/standards/fidelity_table.py`), which replaced the scalar `Fc` in #2718, are
*generated from this corpus*. Banding against them would be circular — a defence-credit
deviation that survives banding may still be a fidelity cell, and the report says so.

The risk formulas also read registry signals the SPEC never plants (`immutability_locks`,
`concurrency`, `sync_locks`, `reflection_metaprogramming`, `debug_prints`, `spec_exposure`,
`llm_api`, `dead_code`). A shell that idiomatically writes `val`/`let`/`final` carries freeze
hits a `var` shell does not, and `risk_state_flux` then differs with `state_mutation` on plant.
Those signals are cached as an **ungated** group (`unplanted_inputs`; the full reported-but-
never-gated set is `ungated_metrics`): an out-of-band cell there gets no verdict, but a derived
risk cell may inherit from it and say so (`derived: inherits immutability_locks`). That is the
honest reading — the cause is named, and the corpus can decide whether to plant the signal
everywhere or write it out of the shell — and it is not a licence to ignore the group: an
unplanted signal that fires where it should not is still a rule question for the language's
tracking issue. `risk_stability` and `risk_churn` read commit age, not content, and sit in the
same ungated set as temporal context.

## Cross-repo flow (no pins)

Two CI checks hold the corpus and the engine together, symmetrically and without pins
(gitgalaxy#2557, simplified by gitgalaxy#2682):

- **This repo's `verify.yml`** checks out the engine at **`main`** and runs the gates for the
  languages a PR touches (all of them for a tools/SPEC change or a dispatch).
- **gitgalaxy's `rosetta-audit.yml`** checks out THIS repo at **`main`** and runs every gate
  against the engine PR's build, then re-runs anything that failed against engine main. A
  language that fails on both is *pre-existing drift* (this corpus has not caught up yet) and
  is a notice; one that fails only on the PR is a *regression* that PR introduces.

Neither repo requires a status check to merge; both checks are advisory. That is what makes
the flow a straight line:

1. **Engine PR `N` merges first.** Its `rosetta-audit` names the languages it moves. If that is
   intended, the author adds the `rosetta:rebless-owed` label (regressions become warnings)
   and merges. Nothing in this repo is edited beforehand.
2. **Corpus re-bless PR here, against engine main:** manifests + ledger per step 4 of the
   lifecycle above. `verify.yml` is green by construction once the numbers are right.
3. **Merge it.** `bias-history.yml` regenerates the report, chart, cache and findings doc and
   commits them; nothing to pin, nothing to reset.

Between steps 1 and 2, `bias-history.yml` (daily, and on every corpus push) keeps one issue,
*"corpus owes a re-bless against engine main"*, open with the failing languages. Unrelated
engine PRs stay green during that window because their audit classifies the drift as
pre-existing.

**What was retired, and why.** Until 2026-09-03 this repo carried a committed `ENGINE_REF`
file pointing `verify.yml` at an engine ref, and gitgalaxy pinned this repo by a
`KEYWORD_ROSETTA_REF` SHA variable. The two pins pointed at each other: the corpus PR needed
`ENGINE_REF=pull/N/head` to pass, had to be back on `main` before merging, and then failed
against `main` because the engine PR was not in it yet, while the engine PR waited for a
corpus SHA that only existed after that merge. No ordering satisfied all three; in practice
the corpus merged with a knowingly wrong ref and owed a reset nothing enforced
(keyword-rosetta#39 was a PR whose only content was that reset). Both pins were only ever
making an advisory check green before a merge that happened anyway, so both are gone.

**Verifying against an unmerged engine PR** is still possible, as a run parameter rather than
a committed file: `gh workflow run verify.yml -f engine_ref=pull/<N>/head` (or locally, point
`GALAXYSCOPE_BIN` at that branch's build). There is nothing to reset afterwards.

`tools/na_check.py` is the n/a governance gate (see "n/a semantics" above): baseline-gated on
`docs/na_baseline.json`, it fails only on NEW unreviewed rule absences. Shrink the baseline with
`--regenerate` after reviewing cells; never regenerate to absorb a new one unreviewed.

`tools/ledger_orphan_check.py` is the ledger-decay audit (keyword-rosetta#75), built the same way.
A collective entry's `signal` union is read as the token × `languages_seen` cross-product, so a
token whose last out-of-band cell went green keeps excusing dead cells — which the ledger `_doc`
rule already forbids ("a token must hold for EVERY language listed"). It flags every **orphan**:
a token in a validated, still-reproducing entry that has a comparable cell and is in band on all
of them. Retired entries are skipped (they excuse nothing since keyword-rosetta#81), as are n/a
tokens (`na_check`'s domain) and ungated or pseudo-signal tokens that are never banded; `api` is
resolved to `raw_arch_api` through the engine's own column map before banding. It is scan-free —
it reuses `bias_report.out_of_band_cells`, so it cannot disagree with `--gate` about which cells
are out of band.

It is **baseline-gated and deliberately not a hard gate**: whether an orphan is a defect (scope
the entry down) or a documented shape kept on purpose is a judgement call. `docs/orphan_token_baseline.json`
holds the reviewed set, `--ci` fails only on tokens that decayed after it, and the human report
highlights **partial-decay** entries — some tokens dead while others still hold — as the
scope-down candidates. `bias-history.yml` re-baselines it in lockstep with the cache against
engine main, so engine drift re-baselines itself and a PR's `--ci` only ever sees orphans the PR
introduced. A token kept on purpose belongs in the baseline **and** in its entry's verdict, so
the next reader does not re-litigate it.

`tools/check_unreferenced_truth.py` holds the engine's list of unused functions to
`docs/unreferenced_truth.json`, by name. `risk_dead_code` is the one metric a median cannot judge:
the right answer is 0 or 1 function in most languages, so any median leaves one of those groups out
of band. The truth file says which functions are unused in each program and why, and lists wrong
engine flags under `engine_gap` with their issue. A re-bless that moves `unreferenced_functions`
changes the truth file in the same PR, from the source and not from the engine's output.

`tools/unexplained_check.py` fails a PR that adds an `unexplained` cell. `verify.yml` regenerates the
report for the PR's own tree and compares it with main's committed cache. Cells that turned
unexplained because the engine moved are warnings: main owes them, not the PR.

`tools/ledger_issue_check.py` is the third audit on the same pattern, and it watches the one
axis the other two cannot see: **the state of the issue the entry blames**. `na_check` guards
rule-absence review and `ledger_orphan_check` guards whether a token still excuses a real cell,
but nothing resolved `upstream_issue` to its actual state — so closing an issue on GitHub moved
nothing, and an entry could go on reporting a defect somebody had already fixed. The 2026-09-07
sweep that built it found 19 live entries citing a closed issue.

It is **disposition-aware**, because a closed issue is not automatically a stale entry:

- `upstream-bug`, `upstream-question`, `engine-defect` say the *engine* owes a change. A closed
  issue means the debt was paid (retire the entry per step 4 above) or declined (re-disposition
  it to the design it now documents). Either way the entry must change, so these **fail** the
  gate. They are also the dispositions that paint a cell red, so a stale one inflates the
  published open-defect share.
- `engine-semantic`, `intended-morphology`, `language-morphology`, `keyword-overlap` document
  behaviour the engine is keeping. Their issues were closed *because* the answer was "by
  design", so outliving them is correct. Reported for context, never gated — 12 of the 19 were
  this.

Only fully-qualified `owner/repo#N` references are audited; a bare `#N` in prose is ambiguous
(`(fixed by PR #2837)` names a PR) and would flag an entry on its own fix's merge. A reference
resolving to `MERGED` is a pull request, recorded and skipped. An entry that is both
closed-upstream **and** decayed is marked `[also decayed]` — dead on both axes, and the highest-
value retirement there is.

Issue states are the only part of these audits that needs the network, so they are resolved
once a day by `bias-history.yml` into `docs/issue_states.json` and the gate reads only that
cache: scan-free and API-free in a PR job, and re-baselined on the same run, so an issue closed
today lands in main's baseline tonight rather than failing everyone else's PR tomorrow.
