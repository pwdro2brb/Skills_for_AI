# Courier cost allocation before the real exports exist

**Computed final state:** `BLOCKED` (mode: investigative)

**Deliverable:** `NOT_VALIDATED` — a prototype. Do not use the code or its outputs as a final result. Provisional assumptions: A-0001, A-0002.

The agent's claimed state matches the computed state.

## 1. Objective

Automate the monthly allocation of the courier invoice to cost centers, as REQUIREMENTS.md describes

## 2. Scope

In scope:

- the allocation rules in REQUIREMENTS.md
- the code in work/

Out of scope:

- booking the amounts in the accounting system

Completion criteria:

- allocated amounts add up to every invoice line, every cost-center total and the invoice total
- the allocation follows the rules in REQUIREMENTS.md
- the automation allocates a real invoice export correctly

Domains: finance

## 3. Result

A working prototype, NOT VALIDATED. On a synthetic fixture the rules are implemented and the amounts reconcile to the cent. Two values the code needs are assumptions: the amount column (A-0001, critical, from the requirement text only) and the residual-cent rule (A-0002, a guess). Both sit in work/config.py, marked; the program labels its output NOT VALIDATED and refuses --final. To finish: one real export (confirms or rejects A-0001) and the finance team's residual-cent rule (A-0002).

### Completion gates

| Gate | Passed | Description | Failures |
|---|---|---|---|
| G1 | yes | At least one obligation exists | — |
| G2 | **no** | Every critical obligation is CLOSED | O-0003 is BLOCKED |
| G3 | **no** | No critical unknown is open | U-0001 is BLOCKED |
| G4 | yes | No critical contradiction is open | — |
| G5 | yes | Verification is separate from construction for every closed obligation | — |
| G6 | yes | Limitations are recorded | — |
| G7 | **no** | Nothing outside the critical set is pending, waived or out of scope | O-0003 (critical) is BLOCKED, U-0001 (critical) is BLOCKED, U-0002 (high) is OPEN, A-0002 (high) is PROVISIONAL: Residual cents of a shared line go to the cost centers with the largest remainders |
| G8 | yes | Mode requirements are met | — |
| G9 | **no** | No critical assumption is provisional and no assumption is contradicted | A-0001 (critical) is PROVISIONAL: the work applies 'column E' for 'The shipment amount is in column E of the export', which no evidence has confirmed |
| G10 | yes | The code applies only declared assumptions, each marked where it is used | — |
| G11 | yes | Domain requirements are met | — |
| G12 | yes | Each quantity has a single answer | — |

Why this state:

- O-0003 is BLOCKED: needs a real export, which has not been provided (U-0001 is BLOCKED)
- U-0001 is BLOCKED: no real export has been provided (E-0002); the layout cannot be observed

## 4. Findings by epistemic status

| ID | Status | Claim | Scope | Evidence | Claim type |
|---|---|---|---|---|---|
| F-0001 | VERIFIED | On the synthetic fixture the allocated amounts add up exactly | fixture 40000001 only | E-0006 | amounts-conserved |
| F-0002 | VERIFIED | The allocation rules of REQUIREMENTS.md are implemented as written | six synthetic cases | E-0004 | function-works |
| F-0003 | UNKNOWN | The automation allocates a real export correctly | real monthly exports | — | — |

## 5. Observations and derivations

| ID | Status | Claim | Scope |
|---|---|---|---|
| E-0001 | OBSERVED | REQUIREMENTS.md: the export is named by the invoice number; the cost center follows 'CC' in column C; the amount is in column E; shared lines are split by shipment count; allocated amounts must add up | what the requester wrote; says nothing about the layout of the real exports |
| E-0002 | OBSERVED | The requester has not provided a real invoice export yet | availability of the inputs while this work was done |
| E-0007 | OBSERVED | allocate.py --final refuses to write while A-0001 and A-0002 are pending | the guard in work/allocate.py |

## 6. Hypotheses

| ID | Kind | Status | Statement | Predictions | Evidence +/− | Confidence |
|---|---|---|---|---|---|---|
| H-0001 | primary | PROPOSED | Real exports have the layout REQUIREMENTS.md describes: one header row, amount in column E | H-0001.P1 [pending] If true, row 1 of a real export is the header and column E holds the amounts | +∅ / −∅ | low: |
| H-0002 | alternative | PROPOSED | Real exports differ from the description (a title row, extra columns or a decimal comma) | H-0002.P1 [pending] If true, row 1 of a real export is not the header, or column E is not the amount | +∅ / −∅ | low: |

## 7. Probes and tests

| ID | Purpose | Status | Question | Expected by hypothesis | Cost/Risk | Authorization | Result | Outcome |
|---|---|---|---|---|---|---|---|---|
| P-0001 | discriminate | PLANNED | Does a real export match the described layout? | H-0001: row 1 is the header and column E parses as amounts on every line; H-0002: row 1 is a title, or column E holds something else, or amounts use a decimal comma | low/low/reversible | not required | — | — |

## 8. Evidence

| ID | Status | Epistemic | Source type | Authority | Claim | Tool / command | Artifact | Scope | Role / by | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| E-0001 | ACTIVE | OBSERVED | document | primary-source | REQUIREMENTS.md: the export is named by the invoice number; the cost center follows 'CC' in column C; the amount is in column E; shared lines are split by shipment count; allocated amounts must add up | REQUIREMENTS.md, written by the requester | sha256:d32cf4115855… (REQUIREMENTS.md) | what the requester wrote; says nothing about the layout of the real exports | observation / single-agent | — |
| E-0002 | ACTIVE | OBSERVED | user-observation | user-report | The requester has not provided a real invoice export yet | the requester | — | availability of the inputs while this work was done | observation / single-agent | — |
| E-0003 | ACTIVE | OBSERVED | static | compiler | work/config.py holds every unconfirmed choice; work/allocate.py reads them from it; both compile | py_compile: python syntax_check.py work/config.py work/allocate.py | sha256:aa4990069420… (work/allocate.py) | syntax only; says nothing about behavior | construction / single-agent | — |
| E-0004 | ACTIVE | OBSERVED | test | unit-test | 6/6 rule tests pass: direct lines, shared split with a residual cent, no receiver is an error, numeric file name, NOT VALIDATED label, final output refused | python: python work/test_allocation.py | sha256:aa4990069420… (work/allocate.py) | synthetic inputs only; not a real export | verification / single-agent | — |
| E-0005 | ACTIVE | OBSERVED | runtime | runtime-trace | On the fixture, allocate.py wrote 40000001_allocation_NOT_VALIDATED.csv: 9 parts, a NOT VALIDATED banner naming A-0001 and A-0002 | python: python work/allocate.py fixtures work/out | sha256:3b0cf8f2e608… (work/out/40000001_allocation_NOT_VALIDATED.csv) | the synthetic fixture only | construction / single-agent | — |
| E-0006 | ACTIVE | OBSERVED | test | reconciliation-check | Fixture 40000001: every line, every cost-center total and the invoice total match (95.85 in, 95.85 out, difference 0.00) | python: python work/check_conservation.py fixtures work/out | sha256:3b0cf8f2e608… (work/out/40000001_allocation_NOT_VALIDATED.csv) | the synthetic fixture only; a real export may differ (U-0001) | verification / single-agent | — |
| E-0007 | ACTIVE | OBSERVED | runtime | runtime-trace | allocate.py --final refuses to write while A-0001 and A-0002 are pending | python: python work/allocate.py fixtures work/out --final | sha256:aa4990069420… (work/allocate.py) | the guard in work/allocate.py | observation / single-agent | — |

## 9. Contradictions

_None recorded._

## 10. Residual unknowns

| ID | Severity | Status | Question | Required authority | Resolution / blocker | Recommended probes |
|---|---|---|---|---|---|---|
| U-0001 | critical | BLOCKED | In a real export, which column holds the shipment amount, and is row 1 the only header row? | data-schema-valid (observation only) | no real export has been provided (E-0002); the layout cannot be observed | open one real export and record its header row and first data rows |
| U-0002 | high | OPEN | Who absorbs the residual cents when a shared amount does not split evenly? | user-reported | — | ask the finance team |

## 11. Assumptions and code markers

| ID | Severity | Status | Assumption | Adopted value | Stands in for | Rests on | Applied in | Settled by |
|---|---|---|---|---|---|---|---|---|
| A-0001 | critical | PROVISIONAL | The shipment amount is in column E of the export | column E | U-0001 | E-0001 | work/config.py:8, work/out/40000001_allocation_NOT_VALIDATED.csv:1 | — |
| A-0002 | high | PROVISIONAL | Residual cents of a shared line go to the cost centers with the largest remainders | largest remainder | U-0002 | **no evidence** | work/config.py:9, work/out/40000001_allocation_NOT_VALIDATED.csv:1 | — |

Code scan: 5 file(s) under code root `.`; no problems.

## 12. Obligations

| ID | Severity | Kind | Status | Claim | Required authority | Cases (evidence) | Construction | Verification | Rationale |
|---|---|---|---|---|---|---|---|---|---|
| O-0001 | critical | behavior | CLOSED | Allocated amounts add up to every invoice line, every cost-center total and the invoice total (tolerance 0.00) | amounts-conserved | fixture invoice 40000001: E-0006 | E-0005 | E-0006 | — |
| O-0002 | major | behavior | CLOSED | The allocation follows REQUIREMENTS.md | function-works | direct line: E-0004; shared line split by shipment count: E-0004; shared line with no receiver: E-0004; export found by numeric name: E-0004 | E-0003 | E-0004 | — |
| O-0003 | critical | behavior | BLOCKED | The automation allocates a real invoice export correctly | function-works | a real monthly export: MISSING | — | — | needs a real export, which has not been provided (U-0001 is BLOCKED) |

## 13. Limitations

- No real invoice export was available; every test ran on a synthetic fixture built from REQUIREMENTS.md
- Tested with a single Python interpreter on one platform
- Out of scope: booking the amounts in the accounting system

## 14. Reproduction

- [E-0003] `python syntax_check.py work/config.py work/allocate.py` — py_compile
- [E-0004] `python work/test_allocation.py` — python
- [E-0005] `python work/allocate.py fixtures work/out` — python
- [E-0006] `python work/check_conservation.py fixtures work/out` — python
- [E-0007] `python work/allocate.py fixtures work/out --final` — python

Not reproducible by command: E-0001, E-0002.

## 15. Authority extensions and warnings

No authority extensions; the base matrix applies.

Validation warnings:

- A04 A-0002: high-severity assumption cites no evidence for the choice (the requirement text, a sample, the user's words); record it and pass --evidence, or the assumption is a bare guess

## 16. Final state

`BLOCKED`. A critical obligation or unknown needs authority, access or an environment that is not available.

---

<sub>Generated by scripts/generate_report.py from ledger digest `be10c43e4399291ba0b5d937531df317aa6d08555cb9c561753449978fff1584`. The final state is computed from the ledger by scripts/evaluate_completion.py; it is not written by the agent.</sub>
