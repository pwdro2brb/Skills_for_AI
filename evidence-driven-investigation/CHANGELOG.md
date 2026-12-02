# Changelog

## 1.2.0 — 2026-12-02

Prompted by a second round of comparisons on the same assistant, without the
skill and in each mode. Version 1.1.0 fixed the contradiction between declared
unknowns and code: assumptions were identified, marked and labelled. But on
electronics exercises given as a PDF with the answer key removed, the run
without the skill was the most accurate and light mode came second; the
investigative and rigorous runs read a center-tapped secondary as if each half
had the full voltage, which doubled every derived value, and one replaced a
computed capacitance with a "conservative" value twice as large. More formality
did not buy more precision. This release ties depth to checks of premises and
numbers.

- **Numerical findings**: `record_finding.py --quantity --value --unit`, and
  `--assumption` for the premises a result rests on (both optional in the
  schema; 1.0 and 1.1 ledgers stay valid).
- **Gate G12, one answer per quantity**: findings that report the same quantity
  must agree (same unit, within 0.5%). A second value is a contradiction to
  resolve; the wrong one is REJECTED, which needs contradicting evidence, so a
  computed value cannot be swapped for a "safer" one without evidence.
- **Premise first (F10)**: a finding cannot be VERIFIED while one of its
  premises is not CONFIRMED. Rejecting a confirmed premise, or invalidating its
  confirmation, turns the findings that depend on it back to UNKNOWN.
- **Domain `engineering`** and numeric rules in G11: in engineering and
  mathematics, every finding that reports a quantity must be VERIFIED as
  `numeric-result-checked` (a second route plus a units or magnitude check),
  and in engineering a figure that was read must be re-read independently.
- **Authority matrix**: authorities `figure-reading`, `independent-reading`,
  `direct-calculation`, `dimensional-analysis`, `magnitude-check`,
  `circuit-simulation`; claim types `diagram-reading-confirmed` and
  `numeric-result-checked`.
- **SKILL.md**: rule 13 (check the premise before the arithmetic) and rule 14
  (one answer per quantity, no replacement without evidence); the light-mode
  check of a numerical answer must not repeat the derivation, and light-mode
  effort goes into that check rather than ledgers; rigorous mode: caution is
  not precision, a NOT_VALIDATED label does not replace the search for errors;
  artifacts as delimited blocks on platforms that cannot deliver files.
- **Domain adapter F, engineering calculations and figures**: read before
  computing, re-read independently, second route per number, magnitude checks,
  and a table of rectifier traps (center tap, ripple frequency, PIV with a
  capacitor filter, bridge, Zener).
- **New example** `circuit-from-figure` (COMPLETE_VERIFIED): the reading is
  confirmed before any result is verified, each value is checked by a
  time-step simulation, and a conservative second value for the ripple is
  caught by G12 and refused as a replacement.
- **Eval case 9** (`case-09-rectifier-figures`): two schematics given only as
  images, eight values scored one by one. The grader gains `answer_number`
  checks (tolerance, decimal comma, a second value for the same quantity
  fails), `accuracy_score`, failures by error category (interpretation,
  arithmetic, formula, unit) and a per-question summary across runs. The eval
  protocol covers mode comparisons and a second, self-review round.

## 1.1.0 — 2026-11-30

Prompted by a comparison on a real request (automating a monthly cost
allocation from spreadsheets that were not provided), run without the skill
and in each mode. The skill changed how uncertainty was stated, but the code
did not follow: answers listed a column or a business rule as UNKNOWN and then
hard-coded one answer to it, and a run correctly reported BLOCKED while its
code still wrote a file that looked final. This release ties what the agent
declares to what its code does.

- **Assumption register** (`A-0001`, `record_assumption.py`,
  `schemas/assumption.schema.json`, `references/assumption-register.md`): every
  value the work adopts without confirmation has an ID, the evidence it rests
  on (required for critical ones), the unknown it stands in for, and the places
  that apply it. It is settled only by new evidence: the requirement that
  suggested a value cannot confirm it.
- **Gate G9**: a provisional critical assumption, or a contradicted one, keeps
  the state below COMPLETE_*; a provisional high one keeps it below
  COMPLETE_VERIFIED.
- **Gate G10, code consistency**: `evaluate_completion.py` scans the declared
  locations and `--code-path` folders for `ASSUMPTION A-0001` markers and for
  each assumption's `--pattern`. It fails on an unmarked use of a provisional
  value, a marker of an unrecorded or rejected assumption, or a missing
  location. New `--code-root` and `--code-path` options on
  `init_investigation.py` and `update_investigation.py`.
- **Gate G11, domain requirements**: with `--domain finance`, no COMPLETE_*
  state without a critical obligation of the new claim type `amounts-conserved`,
  closed by a `reconciliation-check` (sum of the parts equals the original,
  overall and per key, within a stated tolerance).
- **Deliverable label**: the evaluation and both reports now say `FINAL`,
  `FINAL_WITH_LIMITATIONS` or `NOT_VALIDATED`, derived from the state, and list
  the provisional assumptions. The concise report shows the assumptions and
  where the code applies them.
- **Authority matrix**: authorities `reconciliation-check` and
  `spreadsheet-recalculation`; claim types `amounts-conserved` and
  `spreadsheet-values-computed`.
- **SKILL.md**: rules 11 (what you call unknown stays unknown in the work) and
  12 (label the deliverable; outputs of a prototype say NOT VALIDATED or are
  refused); a section on building when inputs are missing (configuration
  point, guard, fixtures, tests, stubs instead of imitations); financial work
  is not light mode; investigative and rigorous answers need a ledger even
  without code execution (a list of doubts is not a ledger).
- **Domain adapter E, finance and spreadsheet automation**: conservation,
  rounding and residual cents, denominators, double counting, layouts as
  unknowns, formulas written by libraries have no values, summaries versus
  pivot tables.
- **New example** `missing-inputs-allocation` (state BLOCKED, deliverable
  NOT_VALIDATED): the scan catches a draft that hard-codes the amount column,
  confirming an assumption with its own basis is refused, the amounts reconcile
  on a fixture and the program refuses a final output. The software-debugging
  example now records its empty-store return value as an assumption.
- **Eval case 8** (`case-08-missing-inputs`) and `evals/consolidate_runs.py`,
  which merges exported conversations into one file per comparison. The grader
  now runs the code scan and reports the deliverable label.
- Ledgers created with 1.0.x stay valid: the `assumptions` collection and the
  code fields are optional in the schema.

## 1.0.1 — 2026-11-25

- Light mode is now the explicit default. Being invoked by name, or the word
  "prove" in a standard exercise, no longer counts as a reason to build a
  ledger; only the task's own uncertainty or stakes, or an explicit request for
  a ledger, report or audit, do. Prompted by a first informal comparison in
  which the skill ran full investigations on two simple problems.
- `agents/openai.yaml`: the default prompt no longer asks for competing
  hypotheses and a computed state up front.
- The reverse-engineering example now prints paths with `/` on every platform,
  so it rebuilds byte-for-byte on Windows too. The full test suite passes on
  Windows 11.

## 1.0.0 — 2026-11-25

First release.

- `SKILL.md` with three modes (light, investigative, rigorous), ten rules, nine
  epistemic statuses and the investigation workflow.
- Ten reference documents loaded on demand, and a machine-readable authority
  matrix (37 authorities, 23 claim types) with per-investigation extensions.
- JSON Schemas (Draft 2020-12) for the ledger and its seven record types.
- Twelve standard-library Python scripts plus a shared library: create, record, update, validate,
  evaluate and report; the final state is computed, never declared.
- Four examples generated by real runs (software, reverse engineering,
  mathematics, data analysis), rebuilt byte-for-byte by the tests.
- Seven eval cases with expected outcomes and a deterministic grader; the
  comparison with and without the skill has not been run yet.
- Test suite: scripts, rules, final states, invalidation, reports, examples,
  grader. Passes on Python 3.9, 3.11, 3.12 and 3.13 (Linux).
