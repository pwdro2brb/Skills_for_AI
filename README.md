# Skills for AI

Agent Skills in the open [Agent Skills](https://agentskills.io/specification)
format. A skill is a folder of instructions (`SKILL.md`), references and
scripts that an agent loads when a task calls for it. These skills work with
Claude (Claude Code and the Claude apps) and with any other agent that reads
the format or can simply be given `SKILL.md` as instructions.

| Skill | Version | What it does |
| --- | --- | --- |
| [evidence-driven-investigation](evidence-driven-investigation/) | 1.2.0 | Evidence-gated investigation: competing hypotheses, recorded evidence with authority, residual unknowns, contradictions, obligations, assumptions marked in the code and checked against it, premises confirmed before results, one answer per quantity, and a final state and deliverable label (final or prototype) computed by scripts. |

> **Em português:** um resumo da skill está em
> [evidence-driven-investigation/README.pt-BR.md](evidence-driven-investigation/README.pt-BR.md),
> e as decisões de arquitetura em
> [docs/architecture.md](evidence-driven-investigation/docs/architecture.md).

---

## evidence-driven-investigation at a glance

### The problem it addresses

Agents produce answers that sound right. On tasks with real uncertainty, such
as a bug with an unknown cause, an undocumented file format, a striking
correlation, or an automation requested before the real input files exist, the
plausible answer is often wrong, and nothing in it shows which parts were
checked. Typical failures:

- the first cause that fits is never tested against an alternative;
- an inference is presented as an observation;
- "I did not find it" becomes "it does not exist";
- a unit test is taken as proof that the shipped artifact works;
- the report says a value is UNKNOWN while the code hard-codes one answer to
  it, and the program writes a file that looks final;
- a figure is misread, and every number computed from it is consistent and
  wrong; a computed value is swapped for a "safer" one without evidence;
- the work stops because the files were created.

### How it works

The instructions teach the method: separate observation from inference, test
competing falsifiable hypotheses, keep unknowns and contradictions visible,
verify by a route separate from the one that built the solution. The mechanism
is a JSON ledger and standard-library Python scripts. The scripts refuse
incoherent records, and they **compute** whether the work is complete, so the
agent cannot simply declare it.

```
agent ──record_*.py──▶ investigation.json ◀── validate_ledger.py
                              │
                              ├── evaluate_completion.py ──▶ final state + deliverable label
                              │        └── scans the code for ASSUMPTION markers (gate G10)
                              └── generate_report.py ──────▶ concise or rigorous report
```

| Record | Prefix | Purpose |
| --- | --- | --- |
| Evidence | `E-` | What a file, tool, execution or source showed: only OBSERVED or DERIVED, with provenance and scope |
| Hypothesis | `H-` | A falsifiable explanation with predictions |
| Probe | `P-` | An experiment, with the result each hypothesis predicts |
| Unknown | `U-` | An open question and the authority needed to close it |
| Contradiction | `C-` | A conflict that stays visible until new evidence explains it |
| Obligation | `O-` | A verifiable requirement for completion |
| Finding | `F-` | A claim of the conclusion with one of nine epistemic statuses; a numerical one carries its quantity, value, unit and premises |
| Assumption | `A-` | A value the work adopts without confirmation, marked `ASSUMPTION A-0001` in the code |

### Three modes

| Mode | When | What the agent does |
| --- | --- | --- |
| **Light** (default) | Known procedure, simple check | Does it, runs one real check, answers in a line or two. No ledger. |
| **Investigative** | Unknown cause, competing explanations, learning how something works | Ledger, competing hypotheses, discriminating probes, obligations, concise report |
| **Rigorous** | High stakes, extraordinary claims, proofs, audits | Adds null and alternative hypotheses, a counterexample search, an independent critic, reproducible evidence and the rigorous report |

Financial work whose numbers will be paid, booked or reported is never light
mode. With `--domain finance` the state cannot be complete without an executed
conservation check (the parts add up to the original).

### Final states and the deliverable label

`evaluate_completion.py` derives the state from the ledger, and from a scan of
the code, through twelve gates:

| State | Deliverable |
| --- | --- |
| `COMPLETE_VERIFIED` | `FINAL` |
| `COMPLETE_WITH_LIMITATIONS` | `FINAL_WITH_LIMITATIONS` |
| `PARTIALLY_VERIFIED`, `MITIGATED_NOT_RESOLVED`, `BLOCKED`, `INCONCLUSIVE`, `FAILED` | `NOT_VALIDATED`: a prototype, whose outputs must say so |

BLOCKED and INCONCLUSIVE are legitimate results. They come with what is
missing and the evidence that would change them.

### What a result looks like

From the [missing-inputs-allocation](evidence-driven-investigation/examples/missing-inputs-allocation/)
example, a cost allocation automated before the real invoice files exist. The
agent records the amount column as an assumption before building. Its first
draft reads `row[4]` directly, and the code scan catches it:

```
  [ ] G10 The code applies only declared assumptions, each marked where it is used
        - work/allocate.py:18: matches the pattern of A-0001 without an 'ASSUMPTION A-0001' marker on that line or the 2 lines above
```

After the fix, the allocation is tested on a synthetic fixture and the amounts
reconcile (`overall: input 95.85 output 95.85 diff 0.00`). The program refuses
`--final` while the assumptions are pending, and the report starts with:

```
**Computed final state:** `BLOCKED` (mode: investigative)

**Deliverable:** `NOT_VALIDATED` — a prototype. Do not use the code or its outputs as a final result. Provisional assumptions: A-0001, A-0002.
```

### Examples

Every file in these folders is real script output, and a test rebuilds them
byte for byte.

| Example | Mode | Computed state | What it shows |
| --- | --- | --- | --- |
| [software-debugging](evidence-driven-investigation/examples/software-debugging/) | investigative | `COMPLETE_VERIFIED` | Two independent causes behind one crash, each confirmed by controlled mutation; the fix verified separately |
| [reverse-engineering](evidence-driven-investigation/examples/reverse-engineering/) | investigative | `COMPLETE_VERIFIED` | A byte that changes with the speed is a checksum, not the speed |
| [mathematical-investigation](evidence-driven-investigation/examples/mathematical-investigation/) | rigorous | `COMPLETE_WITH_LIMITATIONS` | n²+n+41 holds for 40 cases and fails at n=40; numerical cases refused as proof |
| [data-analysis](evidence-driven-investigation/examples/data-analysis/) | investigative | `COMPLETE_WITH_LIMITATIONS` | A strong association explained by a confounder |
| [missing-inputs-allocation](evidence-driven-investigation/examples/missing-inputs-allocation/) | investigative, finance | `BLOCKED` | An allocation built before the real files exist: marked assumptions, conservation check, guarded output |
| [circuit-from-figure](evidence-driven-investigation/examples/circuit-from-figure/) | investigative, engineering | `COMPLETE_VERIFIED` | Numbers from a schematic: the reading confirmed before any result is verified, each value checked by a simulation, a "conservative" second value refused |

---

## Quick start

Requirements: Python 3.9 or newer, for the scripts. There are no packages to
install.

**1. Build the package.** It contains only the runtime files (no tests, evals
or examples, so an agent under evaluation never sees the answers):

```bash
python tools/package_skill.py evidence-driven-investigation
```

This writes `dist/evidence-driven-investigation-1.2.0.zip`.

**2. Install it.**

- **Claude Code**: unzip into `~/.claude/skills/` (all projects) or
  `.claude/skills/` inside a project, so the path ends in
  `skills/evidence-driven-investigation/SKILL.md`.
- **Claude apps**: upload the zip in the skills section of Claude's settings.
- **Other agents with Agent Skills support**: put the folder in that agent's
  skills directory.
- **Any other model**: give it `SKILL.md` as instructions. Without code
  execution it keeps the ledger by hand and says that the state is
  self-assessed.

**3. Ask normally.** The skill's description tells the agent when to load it.
You can also name it:

> Investigate why the nightly export fails on some days, using the
> evidence-driven-investigation skill.

> Automate the monthly allocation described in REQUIREMENTS.md. The real files
> arrive next week. Use evidence-driven-investigation, rigorous mode.

The agent then drives the scripts. For example:

```bash
S=path/to/evidence-driven-investigation/scripts
python $S/init_investigation.py --ledger inv.json --id export-bug --title "Export bug" \
    --objective "Find why export fails" --mode investigative --limitation "Linux only"
python $S/evaluate_completion.py --ledger inv.json
```

See the [skill README](evidence-driven-investigation/README.md) for a full
session and every script.

---

## Repository layout

```
README.md                         this file
tools/package_skill.py            builds dist/<skill>-<version>.zip with runtime files only
evidence-driven-investigation/
  SKILL.md                        entry point read by the agent: modes, rules, workflow
  references/                     loaded on demand: gates, authority matrix, assumptions, domains
  schemas/                        JSON Schema (Draft 2020-12) for the ledger and its records
  scripts/                        one script per operation + ledger_core.py (standard library only)
  templates/                      empty ledger and report templates
  examples/                       six investigations generated by real runs
  evals/                          nine cases, a deterministic grader, consolidate_runs.py
  tests/                          unittest suite
  docs/                           architecture and research notes, in Portuguese
  CHANGELOG.md
```

---

## Development

Run the test suite (scripts, rules, final states, examples rebuilt byte for
byte, docs consistency, grader). It passes on Python 3.9, 3.11, 3.12 and 3.13
on Linux, and version 1.0.1 was also run on Windows 11.

```bash
cd evidence-driven-investigation
python -m unittest discover -s tests
```

Rebuild an example after changing the scripts:

```bash
cd evidence-driven-investigation/examples/software-debugging
python build_example.py
```

Compare an agent with and without the skill. The protocol is in
[evals/README.md](evidence-driven-investigation/evals/README.md). Grade a run:

```bash
python evidence-driven-investigation/evals/grade.py --case case-08-missing-inputs --condition skill \
    --workdir runs/c8/skill-1 --answer runs/c8/skill-1/answer.md --out results/c8-skill-1.json
```

When the runs happen in a chat interface, export each conversation to a text
file (`01_baseline.txt`, `02_light.txt`...) and merge them for review:

```bash
python evidence-driven-investigation/evals/consolidate_runs.py --out runs/consolidated.txt runs/
```

### Adding a skill

1. Create a folder whose name matches the `name` in its `SKILL.md` front
   matter, with a `metadata.version`.
2. Keep runtime files in `SKILL.md`, `agents/`, `references/`, `schemas/`,
   `scripts/` and `templates/`, which are the folders `tools/package_skill.py`
   packages. Keep tests, evals and examples out of them.
3. Add a row to the table at the top of this file.

---

## Versions

| Version | Date | Highlights |
| --- | --- | --- |
| 1.2.0 | 2026-12-02 | One answer per quantity (G12), premises confirmed before results (F10), engineering domain with a second route per number, figure-reading authorities, engineering adapter, new example and eval case scored per question |
| 1.1.0 | 2026-11-30 | Assumption register and code scan (G9, G10), finance conservation gate (G11), deliverable label, guidance for building when inputs are missing, new example and eval case |
| 1.0.1 | 2026-11-25 | Light mode is the explicit default; Windows rebuild fix |
| 1.0.0 | 2026-11-25 | First release |

Details: [CHANGELOG.md](evidence-driven-investigation/CHANGELOG.md).

## Limits worth knowing

- The scripts check coherence, not truth. Evidence mislabelled by the agent
  passes; the reports show every tool and command so a reviewer can catch it.
- The code scan sees only the assumptions the ledger declares.
- Where the agent cannot run the scripts, the gates are self-assessed.
- Rigor is not accuracy. In informal comparisons on one assistant, the skill
  changed how uncertainty was stated far more than whether answers were right;
  on electronics exercises the run without the skill was the most accurate and
  light mode came second. Use light mode for procedural problems.
- The systematic comparison with and without the skill has not been run yet.
  Those informal comparisons led to versions 1.1.0 and 1.2.0.

## License

MIT. See [evidence-driven-investigation/LICENSE](evidence-driven-investigation/LICENSE).
