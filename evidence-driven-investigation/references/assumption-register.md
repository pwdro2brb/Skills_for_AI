# Assumption register

Schema: `schemas/assumption.schema.json`. Script: `scripts/record_assumption.py`.

Contents: 1. Why · 2. Unknown, assumption, ASSUMED finding · 3. Recording ·
4. Markers in the code · 5. Settling an assumption · 6. Effect on the state ·
7. The deliverable label · 8. Building when inputs are missing · 9. Limits

## 1. Why

A report can be careful while the code beside it is not. The failure this
register prevents: the agent writes "we do not know whether the amount is in
column E", then every formula in its code points at column E, and the program
writes a file that looks final. The report said UNKNOWN; the code said "E".

An assumption (`A-0001`) is the bridge. It names the value the work adopts,
says what the choice rests on, and lists where the work applies it. The code
repeats the ID, and `evaluate_completion.py` checks that the two agree.

## 2. Unknown, assumption, ASSUMED finding

| Record | What it is | Example |
| --- | --- | --- |
| Unknown `U-` | A question the evidence does not answer | Which column holds the amount? |
| Assumption `A-` | The answer the work adopts anyway, to proceed | The code reads the amount from column E |
| Finding with status ASSUMED | A claim of the conclusion accepted provisionally | Returning None for an empty store is acceptable |

An unknown stays open while an assumption stands in for it. Link them with
`--unknown U-0001`. Resolving the unknown does not settle the assumption: the
assumption must be confirmed or rejected with that evidence (gate G9 fails
while it stays PROVISIONAL).

## 3. Recording

Record one whenever the work applies something that is not established:

- a position or name in an input you have not seen (column, sheet, field, header row);
- a file-name or path rule (numeric name, date suffix);
- a business rule the user has not confirmed (which number of a field is the
  percentage, how to round, who absorbs the residual cents);
- an interpretation of an ambiguous requirement;
- a reading of a figure that could be read another way (which winding a
  voltage spans, which node is the reference): use
  `--required-authority diagram-reading-confirmed`, and have the results that
  depend on it cite it with `record_finding.py --assumption A-...`, so none of
  them can be VERIFIED before the reading is confirmed (`domain-adapters.md`, F).

```
python scripts/record_assumption.py --ledger L \
    --statement "The amount to allocate is in column E of the courier sheet" \
    --value "column E" --severity critical --unknown U-0001 \
    --basis "The process description names column E; no real file was provided" \
    --evidence E-0001 --location src/config.py --pattern "COLUMN_AMOUNT\s*=" \
    --required-authority schema-validation --requires-observation
```

| Field | Rule |
| --- | --- |
| `--severity` | critical when a wrong value invalidates the result; high when it materially limits it |
| `--evidence` | What the choice rests on: the requirement text, a sample, the user's words. Required for critical (A04); record the user's request as `user-report` evidence if that is all there is. Say "guess" in `--basis` when it is one |
| `--location` | Files or folders, relative to the code root, that apply it |
| `--pattern` | Optional regular expression for how the value looks in code (for example `["']E\d*["']`); every match needs the marker |
| `--required-authority` | What can confirm it: `schema-validation` for an observed layout, `user-reported` for a decision the user makes, `function-works` for a behavior |

New assumptions are always PROVISIONAL.

## 4. Markers in the code

Write the marker in any comment syntax, or inside a string that ends up in an
output:

```python
# config.py: every value below is unconfirmed until its assumption is CONFIRMED
COLUMN_AMOUNT = "E"          # ASSUMPTION A-0001: not observed on a real file
PERC_NUMBER = 1              # ASSUMPTION A-0002: first number of PERC; finance to confirm
BANNER = "NOT VALIDATED - depends on ASSUMPTION A-0001, A-0002"
```

Prefer one configuration point that the rest of the code imports. Then the
value appears once, is marked once, and changing it after confirmation is a
one-line change.

The code root is set with `init_investigation.py --code-root` (or
`update_investigation.py --code-root`) and stored relative to the ledger's
folder. `--code-path` adds files or folders that are scanned in full.
`evaluate_completion.py` scans every assumption location and every code path
(gate G10) and fails when:

- a PROVISIONAL assumption's location carries no `ASSUMPTION <id>` marker;
- a line matches a PROVISIONAL assumption's pattern without its marker on that
  line or the two lines above;
- a marker names an assumption that is not in the ledger;
- a marker, or a pattern match, of a REJECTED assumption is still present;
- a location declared for a PROVISIONAL assumption, or a code path, does not
  exist. After moving code, update the ledger:
  `record_assumption.py --id A-0001 --update --remove-location OLD --location NEW`.

The scan skips binary files, files over 2 MB, folders whose name starts with a
dot, `__pycache__`, `node_modules`, `site-packages`, `venv`, and the ledger
itself. It lists every marker it found with its file and line; the reports show
them in the "Applied in" column.

## 5. Settling an assumption

- **CONFIRMED** needs new active evidence that meets `required_authority`
  (observed only, with `--requires-observation`) and a rationale. The evidence
  the choice rested on cannot confirm it (A02): the requirement that said
  "column E" does not show that the real file has the amount in column E.
- **REJECTED** needs the evidence that refuted it and a rationale. Then change
  the code: G10 fails while the marker or the pattern of a rejected assumption
  remains.
- Evidence recorded with `--contradicts A-0001` is linked automatically. A
  contradicted assumption that is not REJECTED fails G9.
- Invalidating the evidence that confirmed or rejected an assumption reopens it
  as PROVISIONAL.

## 6. Effect on the state

| Situation | Effect |
| --- | --- |
| A critical assumption is PROVISIONAL | G9 fails: no COMPLETE_* state |
| An assumption is contradicted and not REJECTED | G9 fails |
| An assumption is PROVISIONAL although its unknown is RESOLVED | G9 fails |
| A high assumption is PROVISIONAL | G7 fails: at most COMPLETE_WITH_LIMITATIONS |
| A medium or low assumption is PROVISIONAL | Reported in the state's assumptions list and in the reports |
| The code and the ledger disagree | G10 fails: no COMPLETE_* state |

## 7. The deliverable label

`evaluate_completion.py` derives a label from the state; nothing else sets it.

| State | Deliverable | Meaning |
| --- | --- | --- |
| COMPLETE_VERIFIED | `FINAL` | Use it |
| COMPLETE_WITH_LIMITATIONS | `FINAL_WITH_LIMITATIONS` | Use it within the stated limitations |
| any other | `NOT_VALIDATED` | A prototype. Its outputs are not results |

Give the label with the state in the answer. While it is `NOT_VALIDATED`, the
code says so as well: the program either refuses to write a final result while
a critical assumption is PROVISIONAL, or it writes outputs whose file name and
visible content say NOT VALIDATED and name the pending assumptions. A file that
looks final is a claim, whatever the answer says.

## 8. Building when inputs are missing

When the real inputs are not available, the useful deliverable is not a
"final" program written against imagined files. It is:

1. a configuration point with every unconfirmed choice marked;
2. a guard that blocks or labels final outputs;
3. synthetic fixtures built only from what the requirements say;
4. tests that run on them, including the conservation check for amounts
   (`domain-adapters.md`, section E);
5. interfaces or stubs for what cannot be run here, labelled NOT VALIDATED;
6. the record of what was executed and what was not;
7. precise questions whose answers would confirm each critical assumption.

Keep the speculative surface small. Each feature written without a way to run
it is a place where the work can be wrong without anyone seeing it.

## 9. Limits

The scan checks what the ledger declares. It cannot find an assumption nobody
recorded: a constant that answers an open question silently passes unless a
location or a pattern covers it. Declaring a pattern for each critical
assumption, and scanning the whole source folder with `--code-path`, narrows
that gap. Reading the code against the list of unknowns closes the rest; in
rigorous mode that is a task for the independent critic.
