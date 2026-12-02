# Center-tapped supply read from a schematic

**Computed final state:** `COMPLETE_VERIFIED` (mode: investigative)

**Deliverable:** `FINAL` — every obligation is verified separately; no critical or high unknown, contradiction or assumption is pending.

The agent's claimed state matches the computed state.

## 1. Objective

Compute the peak output voltage, the DC load current, the peak-to-peak ripple and the diode PIV of the supply in schematic.svg

## 2. Scope

In scope:

- the supply drawn in schematic.svg

Out of scope:

- component tolerances and transformer regulation

Completion criteria:

- each requested quantity is computed and checked by a second route

Domains: engineering

## 3. Result

Each half of the secondary has 15 V rms: the 30 V rms label spans a to b, as two independent readings agree. V_peak_out = 20.51 V, I_load = 93.2 mA, Vr_pp = 0.42 V (linear approximation, an upper bound; simulation 0.39 V), PIV = 41.7 V. Each value was recomputed by a time-step simulation and passed units and magnitude checks. Reading 30 V as each half would have doubled every one of them.

### Completion gates

| Gate | Passed | Description | Failures |
|---|---|---|---|
| G1 | yes | At least one obligation exists | — |
| G2 | yes | Every critical obligation is CLOSED | — |
| G3 | yes | No critical unknown is open | — |
| G4 | yes | No critical contradiction is open | — |
| G5 | yes | Verification is separate from construction for every closed obligation | — |
| G6 | yes | Limitations are recorded | — |
| G7 | yes | Nothing outside the critical set is pending, waived or out of scope | — |
| G8 | yes | Mode requirements are met | — |
| G9 | yes | No critical assumption is provisional and no assumption is contradicted | — |
| G10 | yes | The code applies only declared assumptions, each marked where it is used | — |
| G11 | yes | Domain requirements are met | — |
| G12 | yes | Each quantity has a single answer | — |

Why this state:

- all gates passed

## 4. Findings by epistemic status

| ID | Status | Claim | Scope | Evidence | Claim type |
|---|---|---|---|---|---|
| F-0001 | VERIFIED | Peak output voltage (V_peak_out = 20.51 V) [premises: A-0001] | constant 0.7 V drop; formula and simulation agree | E-0003, E-0004 | numeric-result-checked |
| F-0002 | VERIFIED | DC load current (I_load = 93.2 mA) [premises: A-0001] | V_peak_out / RL; the simulated average is 92.4 mA (1% lower) | E-0003, E-0004 | numeric-result-checked |
| F-0003 | VERIFIED | Peak-to-peak ripple (Vr_pp = 0.42 V) [premises: A-0001] | linear approximation at 100 Hz, an upper bound; the simulation gives 0.39 V | E-0003, E-0004 | numeric-result-checked |
| F-0004 | VERIFIED | Peak inverse voltage across each diode (PIV = 41.7 V) [premises: A-0001] | twice the half-winding peak minus one drop | E-0003, E-0004 | numeric-result-checked |
| F-0005 | REJECTED | Peak-to-peak ripple, conservative (Vr_pp = 0.85 V) | suggested in review | against E-0003 | — |

## 5. Observations and derivations

| ID | Status | Claim | Scope |
|---|---|---|---|
| E-0001 | OBSERVED | Schematic as read: center-tapped secondary a-c-b with 'Vab = 30 V rms' beside the upper half; D1 from a and D2 from b to the output rail; C = 2200 uF and RL = 220 ohm to the tap c; 50 Hz | the figure as read once; which span the 30 V label refers to is open |
| E-0005 | OBSERVED | Second reading, terminal by terminal: the only label is Vab, which names the outer terminals; no label names a half; each half has 15 V rms | the secondary's terminals and labels in schematic.svg |

## 6. Hypotheses

| ID | Kind | Status | Statement | Predictions | Evidence +/− | Confidence |
|---|---|---|---|---|---|---|
| H-0001 | primary | SUPPORTED | The 30 V rms label spans the whole secondary, a to b; each half has 15 V rms | H-0001.P1 [confirmed] If true, the label's subscript names the outer terminals and no other label is given for a half | +E-0005 / −∅ | high: two independent readings agree (E-0001, E-0005) |
| H-0002 | alternative | REJECTED | 30 V rms is the voltage of each half of the secondary | H-0002.P1 [refuted] If true, the label names a half (a-c or c-b) or a second label marks the other half | +∅ / −E-0005 | low: |

## 7. Probes and tests

| ID | Purpose | Status | Question | Expected by hypothesis | Cost/Risk | Authorization | Result | Outcome |
|---|---|---|---|---|---|---|---|---|
| P-0001 | discriminate | DONE | Does the 30 V rms label span the whole secondary or one half? | H-0001: the label's subscript names a and b, the outer terminals; nothing labels a half; H-0002: the label names a-c or c-b, or a second label marks the lower half | low/low/reversible | not required | E-0005 | The subscript names a and b and nothing labels a half: H-0001's prediction held, H-0002's failed |

## 8. Evidence

| ID | Status | Epistemic | Source type | Authority | Claim | Tool / command | Artifact | Scope | Role / by | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| E-0001 | ACTIVE | OBSERVED | static | figure-reading | Schematic as read: center-tapped secondary a-c-b with 'Vab = 30 V rms' beside the upper half; D1 from a and D2 from b to the output rail; C = 2200 uF and RL = 220 ohm to the tap c; 50 Hz | visual reading: read schematic.svg and write every component, node and label to outputs/reading-1.txt | sha256:4faf77f99753… (schematic.svg) | the figure as read once; which span the 30 V label refers to is open | observation / single-agent | — |
| E-0002 | ACTIVE | OBSERVED | calculation | direct-calculation | Formulas: V_peak_out 20.513 V, I_load 93.24 mA, Vr_pp 0.4238 V (ripple at 100 Hz), PIV 41.73 V, with 15 V rms per half | python: python formulas.py 30 50 0.0022 220 | sha256:e226752773fb… (formulas.py) | the reading in A-0001; constant diode drop; linear ripple approximation | construction / single-agent | — |
| E-0003 | ACTIVE | OBSERVED | calculation | circuit-simulation | Simulation: V_peak_out 20.513 V, average I_load 92.36 mA, Vr_pp 0.3935 V, PIV 41.73 V | python: python simulate.py 30 50 0.0022 220 | sha256:d26f94054ab2… (simulate.py) | a time-step model of the schematic as read in A-0001; exponential discharge, no approximation of the ripple | verification / single-agent | the linear ripple formula overestimates the simulated ripple by about 7%; the formula is an upper bound |
| E-0004 | ACTIVE | OBSERVED | calculation | magnitude-check | 7/7 units and magnitude checks pass: peak below the half-winding peak by one drop, ripple 2.1% of the peak, PIV about twice the half peak and far below the doubled-reading value | python: python sanity.py 30 20.513 93.24 0.4238 41.73 220 | sha256:17616c8d32bd… (sanity.py) | the four reported values | verification / single-agent | — |
| E-0005 | ACTIVE | OBSERVED | static | independent-reading | Second reading, terminal by terminal: the only label is Vab, which names the outer terminals; no label names a half; each half has 15 V rms | checklist: re-read schematic.svg element by element against an explicit checklist, without reading-1.txt | sha256:4faf77f99753… (schematic.svg) | the secondary's terminals and labels in schematic.svg | observation / checklist-reader | — |

## 9. Contradictions

_None recorded._

## 10. Residual unknowns

_None._

## 11. Assumptions and code markers

| ID | Severity | Status | Assumption | Adopted value | Stands in for | Rests on | Applied in | Settled by |
|---|---|---|---|---|---|---|---|---|
| A-0001 | critical | CONFIRMED | The 30 V rms label spans the whole secondary, a to b; each half has 15 V rms | 15 V rms per half | — | E-0001 | formulas.py:15 | the independent reading (E-0005) agrees with the first and finds no label for a half [E-0001, E-0005] |

Code scan: 1 file(s) under code root `.`; no problems.

## 12. Obligations

| ID | Severity | Kind | Status | Claim | Required authority | Cases (evidence) | Construction | Verification | Rationale |
|---|---|---|---|---|---|---|---|---|---|
| O-0001 | critical | analysis | CLOSED | Each requested quantity is computed and checked by a second route | numeric-result-checked | V_peak_out: E-0003; I_load: E-0003; Vr_pp: E-0003; PIV: E-0003 | E-0002 | E-0003, E-0004 | — |

## 13. Limitations

- Ideal transformer and windings; constant 0.7 V drop per conducting diode
- The simulation models the schematic as read; it is not a measurement of a physical circuit
- [E-0003] the linear ripple formula overestimates the simulated ripple by about 7%; the formula is an upper bound
- Out of scope: component tolerances and transformer regulation

## 14. Reproduction

- [E-0002] `python formulas.py 30 50 0.0022 220` — python
- [E-0003] `python simulate.py 30 50 0.0022 220` — python
- [E-0004] `python sanity.py 30 20.513 93.24 0.4238 41.73 220` — python

Not reproducible by command: E-0001, E-0005.

## 15. Authority extensions and warnings

No authority extensions; the base matrix applies.

No validation warnings.

## 16. Final state

`COMPLETE_VERIFIED`. Every obligation is closed by separate verification of the required authority; no critical or high unknown, contradiction or assumption is open.

---

<sub>Generated by scripts/generate_report.py from ledger digest `d39d9e34e50dc66e6faa620a73edaa9101f52a1b97c20c10c75b62d431a94628`. The final state is computed from the ledger by scripts/evaluate_completion.py; it is not written by the agent.</sub>
