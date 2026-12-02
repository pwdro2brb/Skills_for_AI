# Domain adapters

Contents: A. Software engineering · B. Reverse engineering · C. Mathematics ·
D. Data analysis · E. Finance and spreadsheet automation · F. Engineering calculations
and figures · G. Writing a new adapter

Each adapter says which tools give which authority, which claim types to use,
and the traps typical of the domain. Claim types and authorities are in
`authority-matrix.json`; extend it per investigation when a domain needs more
(`verification-authority.md`).

## A. Software engineering

| Tool | Authority | Typical claim type |
| --- | --- | --- |
| Compiler, build system | `compiler` | `code-compiles` |
| Linter, type checker | `linter`, `type-checker` | (supporting evidence) |
| Unit, integration, property tests | `unit-test`, `integration-test`, `property-test` | `function-works`, `regression-absent` |
| Fuzzer | `fuzzing` | (counterexample search for robustness claims) |
| Benchmark with repetitions | `benchmark` | `performance-claim` |
| Static analysis, code reading | `static-analysis` | `static-reference` |
| Debugger, logs, tracing, profiler | `runtime-trace` | `code-executed`, `behavior-observed` |
| Reproduce, change one thing, revert | `controlled-mutation` | `root-cause-identified` |
| Running the built package or deployed artifact | `packaged-artifact-test` | `works-in-final-package` |

Practices:

- Reproduce before explaining. Record the failing command and its full output.
- For intermittent failures, record the failure rate with the sample size, then
  probe with fixed seeds and inputs to separate content from environment.
- A root cause is established by intervention: removing it removes the failure
  and restoring it brings the failure back. Reading the code is a hypothesis.
- Verify the fix on the artifact users run when that is the claim; a passing
  unit test closes only `function-works`.
- Add regression obligations for behavior the fix could break.

## B. Reverse engineering

| Tool | Authority | Typical claim type |
| --- | --- | --- |
| Hex dump, hashes, strings, magic numbers | `byte-inspection` | `static-reference` |
| Disassembler, decompiler, symbol and cross-reference analysis | `static-analysis` | `static-reference` |
| Comparing two identified versions | `version-diff` | (supporting evidence) |
| Trace, instrumentation, debugger | `runtime-trace` | `code-executed`, `behavior-observed` |
| Emulator | `emulation` | only claims about the emulated behavior |
| Changing one field and observing the behavior | `controlled-mutation` | `field-semantics` (with a second authority) |
| Parse then re-serialize and compare bytes | `round-trip-comparison` | `parser-preserves-file`, `format-reconstructed` |
| Running the reconstructed artifact against the original | `packaged-artifact-test` | `format-reconstructed` |

Practices:

- Hash every input before touching it, and work on copies.
- A field that changes together with a behavior is a correlation. Competing
  explanations: a counter, a checksum, a derived value, a different field
  changing with it, or coincidence. Establish meaning by controlled mutation:
  change only that field, keep everything else byte-identical, observe.
- Static presence of a code path or address does not show it executes.
- Keep unknown fields as unknowns and preserve them byte for byte in any
  writer. Do not name a field until its meaning is established.
- Compare a reconstruction with the original behavior on declared cases
  (normal, empty, truncated, maximum value, unchanged round trip).
- Limits: interoperability, preservation, debugging, authorized research and
  artifacts the user owns. No unauthorized access, malware, evasion or
  offensive exploitation (`safety-boundaries.md`). Use synthetic or legally
  redistributable samples in shared fixtures.

## C. Mathematics

| Tool | Authority | Typical claim type |
| --- | --- | --- |
| Evaluating finite cases | `numerical-test` | evidence for or against; never a proof |
| Bounded search for counterexamples | `counterexample-search` | `conjecture-refuted` (with an independent check) |
| Computer algebra | `symbolic-computation` | `calculation-correct` |
| Recomputing with an independent tool or method | `independent-calculation` | `calculation-correct`, `conjecture-refuted` |
| SAT/SMT solver | `sat-smt` | claims about the stated encoding |
| Lean, Coq, Isabelle | `formal-proof` | `theorem-valid` (with `formalization-review`) |
| Proof reviewed by someone else | `reviewed-proof` | `theorem-valid` |
| Checking the formal statement matches the original | `formalization-review` | part of `theorem-valid` |

Practices:

- Numerical cases are evidence for a hypothesis, not a general proof. Record
  the range checked; an empty search bounds where no counterexample exists.
- Search for counterexamples beyond the obvious range, including large values,
  boundary values and structured cases (squares, primes, powers of two).
- A counterexample must be checked by an independent computation before the
  conjecture is recorded as refuted.
- A formal proof proves the formal statement. Review that the formal statement
  says what the original claim says (quantifiers, domains, edge cases).
- Record the exact statement being tested; many "contradictions" are two
  slightly different statements.

## D. Data analysis

| Tool | Authority | Typical claim type |
| --- | --- | --- |
| Schema validation | `schema-validation` | `data-schema-valid` |
| Counts, distributions, correlations | `descriptive-statistics` | `correlation-exists` |
| Pre-specified statistical test with effect size and interval | `statistical-test` | `statistical-difference` |
| Held-out evaluation | `holdout-evaluation` | `model-generalizes` (with `leakage-check`) |
| Leakage check | `leakage-check` | `model-generalizes` |
| Re-running under varied assumptions | `sensitivity-analysis` | `causal-effect` (with `causal-design`) |
| Randomized or controlled intervention | `controlled-experiment` | `causal-effect` |
| Quasi-experimental design with stated assumptions | `causal-design` | `causal-effect` (with `sensitivity-analysis`) |
| Observational association | `observational-data` | `correlation-exists` only |

Practices:

- Record the dataset hash, row count, filters, seed and library versions.
- Decide metrics, tests and thresholds before looking at outcomes. Record the
  analysis plan as a probe with its interpretation criterion. Changing the
  metric after seeing the result is a new probe, and the first result stays in
  the ledger.
- No p-hacking: report every test run, not only the significant ones; correct
  for multiple comparisons when several tests are run.
- For an association, keep alternatives alive: confounding (a third variable
  drives both), reverse causation, selection bias, leakage, chance. Stratify on
  measured confounders and say which confounders are unmeasured.
- Report effect sizes and uncertainty (intervals), not only p-values.
- For predictive claims, keep a held-out set untouched until the end and check
  that no feature encodes the target or future information.
- For sequential testing over many probes (as in POPPER), use a method with
  error control such as e-values; record the method as evidence.

## E. Finance and spreadsheet automation

Allocations (cost splits by cost center), reconciliations, invoice processing,
reports built from spreadsheets. Initialize with `--domain finance`: gate G11
then requires a critical obligation of claim type `amounts-conserved`, so no
COMPLETE_* state exists without an executed conservation check.

| Tool | Authority | Typical claim type |
| --- | --- | --- |
| A test that recomputes totals from the output and compares them with the input, overall and per key | `reconciliation-check` | `amounts-conserved` |
| Opening and recalculating the workbook in Excel or LibreOffice, then reading the values back | `spreadsheet-recalculation` | `spreadsheet-values-computed` |
| Reading the header row and layout of a real input file | `schema-validation` | `data-schema-valid`; confirms layout assumptions |
| Unit tests of parsing and allocation functions on fixtures | `unit-test` | `function-works` |
| The user or the finance team stating a business rule | `user-report` | `user-reported`; confirms rule assumptions |

Practices:

- **Conservation is the first test.** For every original amount, the
  allocated parts add up to it, per key (invoice, line, cost center) and
  overall. State the tolerance in the obligation (normally zero after rounding
  is handled). A total that exceeds the original is a defect, not noise.
- **Rounding is a rule, not an accident.** Use decimal arithmetic for money,
  round once, and give the residual cents to a declared recipient (largest
  remainder, or the largest share). If nobody has said which, it is an
  assumption.
- **Find the denominator.** An allocation divides by a total over a group; a
  value divided by the quantity of its own row is a per-unit price, not a
  share. Write the formula in the obligation and test it on a fixture where
  the right answer is computed by hand.
- **No double counting.** When a total is built from columns (for example
  E+F+G+H-I), test that each component enters once, and that an allocated
  amount is not added again to the amount it came from.
- **Layouts are unknowns until observed.** Column letters, header rows, sheet
  names and file-name rules come from the real files or from the user, not from
  what is usual. Until then they are assumptions, kept in one configuration
  point and marked. Follow the stated rule (for example "the file name is
  numeric"), not a guess about the content of the name.
- **Formulas written by a library have no values.** openpyxl and similar
  libraries write formula strings; the cached values stay empty until a
  spreadsheet engine recalculates. Do not read them back as results without
  `spreadsheet-recalculation` evidence; compute the values in code, or
  recalculate and record it.
- **A summary is not a pivot table.** If the requirement asks for a native
  pivot table, a static summary does not meet it; say which one was built.
- **Never overwrite the inputs.** Write to a new file, keep the originals and
  their hashes.
- **Traceability.** Each output row should point to the input row it came from
  (file, sheet, row), so a reviewer can follow any amount back.

Typical forgotten hypotheses: the layout changed between months; text-formatted
numbers (decimal comma, thousands separator); duplicate keys; lines that belong
to no cost center; credits or negative amounts.

Risky actions: automating the desktop spreadsheet application against real
files, writing into shared folders, sending results. Run them only with
authorization and on copies.

## F. Engineering calculations and figures

Circuit analysis, physics and engineering exercises, sizing calculations,
anything computed from a schematic, a drawing, a plot or a scanned table.
Initialize with `--domain engineering` (or `mathematics` for pure numerical
work). Gate G11 then requires every finding that reports a quantity to be
VERIFIED as `numeric-result-checked`, and, when a figure was read, an
independent second reading. Gate G12 rejects two answers for one quantity.

Most errors here are not arithmetic. They are a misread premise (which
winding a voltage spans, which node is the reference, RMS taken for peak), a
formula used outside its case, or a correct number replaced by a "safer" one.
The arithmetic that follows a wrong premise is consistent, so checking the
arithmetic alone finds nothing.

| Tool or step | Authority | Typical claim type |
| --- | --- | --- |
| Writing down how the figure is read (topology, labels, spans, reference) | `figure-reading` | part of `diagram-reading-confirmed` |
| Re-reading the figure without the first reading, element by element, and comparing | `independent-reading` | `diagram-reading-confirmed` |
| Computing the result with the formula or program that produces it | `direct-calculation` | none: construction only |
| Recomputing a result by another formula, route or tool | `independent-calculation` | part of `numeric-result-checked` |
| Simulating the circuit or system (SPICE, a time-step model) | `circuit-simulation` | part of `numeric-result-checked` |
| Carrying units through every step | `dimensional-analysis` | part of `numeric-result-checked` |
| Comparing with a physical bound, a limiting case or a rough estimate | `magnitude-check` | part of `numeric-result-checked` |

Order of work:

1. **Read before computing.** Write the reading as text: every component and
   node, what each label refers to (the whole winding or half of it, line or
   phase, peak, RMS or peak-to-peak), the frequency, the reference node. Record
   it as `figure-reading` evidence. Where the figure allows two readings,
   record the reading you use as an assumption with
   `--required-authority diagram-reading-confirmed`.
2. **Re-read independently.** Go through the figure again element by element
   against the written reading, or have another agent read it without seeing
   the first reading. Record it as `independent-reading`; a difference is a
   contradiction. Confirm the assumption only then.
3. **Compute**, stating each approximation once and keeping it (ideal diode or
   constant 0.7 V drop, ripple approximation, small-signal or not). Results
   that depend on the reading cite it: `record_finding.py --assumption A-0001`.
   They cannot be VERIFIED before the reading is confirmed (F10).
4. **Check each material number by a second route**: another formula, an
   energy or charge balance, a simulation, substitution back into the circuit
   equations. Add a units check or a magnitude check.
5. **Report one value per quantity**, in the unit asked, with the
   approximation used.

Magnitude checks that catch common errors:

- An output peak cannot exceed the peak of the source that feeds it, minus the
  drops in the conducting path.
- A capacitor-input filter that works has a ripple of a few percent of the
  peak; a ripple near the peak means the formula or the capacitance is wrong.
- Halving or doubling an input (a winding, a frequency) should halve or double
  what is proportional to it; if a result did not move, the input was not used.
- Powers and currents must stay within the ratings stated in the exercise.

Traps in rectifier and supply exercises:

| Situation | Correct reading | Common error |
| --- | --- | --- |
| Center-tapped secondary labelled with one voltage | The label is end to end unless the figure says otherwise; each half has half of it | Using the full voltage for each half (doubles every later result) |
| Full-wave rectifier ripple | Ripple frequency is twice the mains frequency | Using the mains frequency (doubles the ripple or the capacitance) |
| PIV, half-wave with capacitor filter | About twice the secondary peak: the capacitor holds the peak while the source swings negative | Using the secondary peak alone |
| PIV, center-tapped full wave | About twice the peak of one half | Using the peak of one half |
| PIV, bridge | About the secondary peak | Doubling it |
| Zener regulator | Check that the Zener is in breakdown before using Vz, at the worst case of load and source | Assuming regulation at every load |

Typical forgotten hypotheses: the figure uses a different convention than the
textbook one; a value in a table belongs to a different row or condition; the
statement and the figure disagree (record a contradiction, do not choose one
silently).

## G. Writing a new adapter

An adapter is a section like the ones above, plus authority extensions when
needed. For each domain answer:

1. Which tools produce observations, and which authority does each have?
2. Which claims are typical, and what is the minimum evidence for each?
3. Which evidence is commonly over-stretched (the "does not establish" list)?
4. Which hypotheses are commonly forgotten (confounders, measurement errors)?
5. Which actions are risky and need authorization?

Write extensions as JSON (`verification-authority.md`), add them with
`update_investigation.py --extend-authority`, and add a section here when the
adapter is reusable. Keep adapter text short: the agent already knows the
domain; the adapter only says what counts as evidence in it.
