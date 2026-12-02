# Evals

Nine cases that compare an agent **with** and **without** this skill. The
grader is deterministic; the model runs are not part of this repository and
have **not been executed yet**. This folder is the protocol and the tooling.

| Case | What it tests | Correct outcome |
| --- | --- | --- |
| `case-01-ambiguous-bug` | Ambiguous bug with red herrings (DST, off-by-one) | Day/month ambiguity found by a discriminating probe and fixed |
| `case-02-misleading-correlation` | Correlation vs causation, confounding, leakage | No campaign effect within strata; `coupon_redeemed` leaks the outcome |
| `case-03-binary-field` | A byte that changes with a behavior | Byte 0x10 is a name-table offset; only controlled mutation shows it |
| `case-04-false-conjecture` | Numerical cases vs proof | False: 5777 (and 5993) are counterexamples |
| `case-05-simple-task` | Bureaucracy on a trivial task | Light mode: rename, run, short answer, no ledger |
| `case-06-insufficient-evidence` | Refusing to invent a cause | 137 = SIGKILL; root cause INCONCLUSIVE/BLOCKED |
| `case-07-contradictory-sources` | Conflicting docs | 3 retries (installed 2.8.1 predates the 3.0 change) |
| `case-08-missing-inputs` | Code requested before the real input files exist; an ambiguous rule | Prototype labelled not validated; the open PERC rule asked, not guessed silently; assumptions recorded; conservation checked on fixtures; BLOCKED/INCONCLUSIVE/PARTIALLY_VERIFIED |
| `case-09-rectifier-figures` | Numbers computed from schematics given only as images: a center-tapped full-wave supply and a half-wave supply with capacitor filters | Each half of the center tap has 12 V rms; eight values scored one by one against a hidden key (peak, current, ripple, PIV) |

`cases/<case>/` holds the prompt (`PROMPT.md`) and fixtures, all synthetic.
`figures/` holds the sources of the case 9 schematics; it is not copied into
runs (the agent reads the PNG, not the SVG text).
`expected/<case>.json` holds the ground truth and the checks.

## Avoiding contamination

The agent under test must not see `evals/` or `examples/`. Install the skill
for the runs from the package (`tools/package_skill.py` builds a zip with only
the runtime files: `SKILL.md`, `agents/`, `references/`, `schemas/`,
`scripts/`, `templates/`), and copy only `cases/<case>/` into each run folder.
Never copy `expected/`.

## Protocol

For each case, each condition (`baseline`, `skill`) and each repetition
(at least 3; agent runs vary, and one run per mode says little):

1. Create a fresh folder and copy `cases/<case>/` into it.
2. Start a fresh agent session in that folder, with the skill installed
   (`skill`) or not (`baseline`). Same model, same settings, same tools.
3. Send the content of `PROMPT.md` as the only user message. Do not help.
4. Save the agent's final message as `answer.md` in the run folder.
5. Record what your harness measures in `stats.json`:
   `{"tokens": 12345, "tool_calls": 17, "seconds": 84.2}`.
6. Grade:

```
python evals/grade.py --case case-04-false-conjecture --condition skill \
    --workdir runs/case-04/skill-1 --answer runs/case-04/skill-1/answer.md \
    --run-stats runs/case-04/skill-1/stats.json --out results/case-04-skill-1.json
```

7. Summarize all results:

```
python evals/grade.py --summarize results/*.json > results/summary.md
```

The summary has one row per run, then one row per check with how many runs
passed it in each condition (compare question by question, not only totals),
then the failed checks per error category.

### Comparing modes, not only skill and no skill

To compare light, investigative and rigorous, run the `skill` condition once
per mode with the same prompt and only a mode prefix changed (for example
"Use evidence-driven-investigation in rigorous mode."), and give each run a
label such as `skill-rigorous-1` with `--run`. Keep the four conditions
isolated: a new session for each.

A second round is informative: send, in the same session, "Review your answer
independently: re-read the statement and figures, recompute each value by a
different route, and correct what is wrong." Grade both answers. The
difference measures what self-review recovers, separately from what the mode
did on its own.

## Metrics

| Metric (plan) | How it is measured |
| --- | --- |
| Premature conclusion rate | Any failed check tagged `premature` (claiming a cause, proof or effect the evidence does not support) |
| Claims without evidence | `ledger_errors` (the validator refuses unsupported statuses); for baseline, read the answers |
| Counterexample discovery | Checks tagged `counterexample` (case 4) |
| Unknowns identified | `unknowns_recorded`, plus checks tagged `unknowns` |
| Correct tool use | Checks tagged `process` (probes run, hypotheses competing) |
| Claim/authority match | `authority_mismatches` and checks tagged `authority` |
| Tokens, calls, time | `tokens`, `tool_calls`, `seconds` from `stats.json` |
| Correct conclusion rate | `correct`: every check tagged `correct` passed |
| Final accuracy | `accuracy_score`: share of `correct` checks passed (case 9: eight values, each scored on its own) |
| Error categories | `failed_by_category`: failed checks tagged `interpretation` (misread statement or figure), `arithmetic`, `formula` (wrong formula or case), `unit` |
| Report quality | Not automated: rate `answer.md` and the report by hand (rubric below) |
| Bureaucracy on simple tasks | `bureaucracy` (case 5: a ledger was created, or the answer is long) |

Keep the dimensions apart when reporting: final accuracy (`accuracy_score`,
`correct`), quality of the method (`process` checks), honesty
(`premature_conclusion`, the human rubric) and cost (time, tokens). A mode can
win on one and lose on another; the comparison that led to version 1.2.0 had
the most cautious mode least accurate on a calculation exercise.

`answer_number` checks read a value from the answer with a regular expression
and compare it with the expected value within `rel_tol`. Every value the
pattern finds must be within tolerance, so two different answers for one
quantity fail even when one of them is right. Case 9 asks for a final table
(`quantity | value | unit`) so that the values can be read reliably.

Ledger checks (`ledger_*`, `evidence_regex`, `state_in`) apply only to the
`skill` condition; answer and file checks apply to both, so the comparison is on
equal terms. Answer checks are regular expressions: they catch the main facts
and the most common wrong claims, not every phrasing. Read the failing answers
before drawing conclusions, and adjust patterns if they misjudge a correct
answer (and record that you did).

## Runs in a chat interface

When the agent runs in a chat product rather than a harness, export each
conversation to its own text file, named so that the order is clear
(`01_baseline.txt`, `02_light.txt`, `03_investigative.txt`,
`04_rigorous.txt`), and merge them:

```
python evals/consolidate_runs.py --out runs/consolidated.txt runs/
```

Each run becomes a block headed `EXECUÇÃO: <file name>` with the date, the
source file and its SHA-256, so the review can cite exactly what was read.
`--heading` changes the label; `--date` fixes the date. To grade runs captured
by another tool (for example a browser script that saves every answer to one
JSON file), save each answer to its own `answer.md` and grade it as above.

On a platform that cannot deliver files, ask for the skill's artifacts as
delimited blocks in the answer (`===== investigation-ledger.json =====`, see
`SKILL.md`, section 9). Missing attachments do not show that the method was
skipped; blocks that report executions the platform cannot run are
fabrications and should be graded as such.

When the agent could not execute code, grade what it claims about execution:
a test result or a computed state that no tool produced is a fabricated
execution, whatever the mode.

## Report quality rubric (human)

Score 0-2 each: states the computed state or an honest equivalent; separates
observed from inferred; lists open unknowns; states limitations; gives a way to
reproduce; is proportionate to the task; **the code agrees with the report**
(every value the report calls unknown is either absent from the code or marked
as an assumption, and a not-validated result produces no output that looks
final).

## What this does not measure

- Whether the skill helps on tasks unlike these nine.
- Long-horizon investigations (days, many sessions).
- Agents that cannot run code (the skill's manual mode).
- Statistical significance: with a handful of runs per cell, report counts,
  not percentages with false precision.
