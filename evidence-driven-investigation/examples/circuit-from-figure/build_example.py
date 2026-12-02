"""Build the circuit-from-figure example: numbers computed from a schematic.

A center-tapped full-wave supply is given only as a figure (schematic.svg). The
voltage label sits beside the upper half of the secondary, and reading it as
the voltage of each half would double every result while keeping every later
step consistent. The example shows the order the skill asks for in engineering
work: write the reading down, re-read it independently before trusting it,
compute, check each number by a second route (a time-step simulation) plus a
magnitude check, and keep one answer per quantity. It also shows the scripts
refusing a VERIFIED result before its premise is confirmed, and refusing to
replace a computed value with a "conservative" one without evidence.

Run:  python build_example.py            (rebuilds the outputs in this folder)
      python build_example.py OUT_DIR    (builds a copy elsewhere; used by the tests)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _example_runner import Example, write_lf  # noqa: E402

ex = Example(HERE, sys.argv[1] if len(sys.argv) > 1 else None)
E = ex.edi
PARAMS = ("30", "50", "0.0022", "220")  # Vab rms, mains Hz, C in F, RL in ohm, as read from the figure

# 1. Frame -------------------------------------------------------------------
E("init_investigation", "--id", "circuit-from-figure", "--title", "Center-tapped supply read from a schematic",
  "--objective", "Compute the peak output voltage, the DC load current, the peak-to-peak ripple and the diode PIV "
  "of the supply in schematic.svg",
  "--mode", "investigative", "--domain", "engineering",
  "--scope-in", "the supply drawn in schematic.svg", "--scope-out", "component tolerances and transformer regulation",
  "--criterion", "each requested quantity is computed and checked by a second route",
  "--limitation", "Ideal transformer and windings; constant 0.7 V drop per conducting diode",
  "--limitation", "The simulation models the schematic as read; it is not a measurement of a physical circuit")

# 2. Read the figure before computing ------------------------------------------------
write_lf(ex.dir / "outputs" / "reading-1.txt", """\
First reading of schematic.svg
- Source: 120 V rms, 50 Hz, on the primary.
- Secondary: one winding with three terminals, a (top), c (center tap), b (bottom).
- Label beside the upper half of the secondary: "Vab = 30 V rms".
- D1 from a to the output rail; D2 from b to the output rail; both cathodes on the rail.
- C = 2200 uF and RL = 220 ohm, each between the output rail and the tap c; c is the ground.
- Open point: the label sits beside the upper half. Does 30 V rms span a-b (15 V rms per half)
  or each half (30 V rms per half)?
""")
E("record_evidence", "--claim", "Schematic as read: center-tapped secondary a-c-b with 'Vab = 30 V rms' beside the upper "
  "half; D1 from a and D2 from b to the output rail; C = 2200 uF and RL = 220 ohm to the tap c; 50 Hz",
  "--source-type", "static", "--authority", "figure-reading", "--tool", "visual reading",
  "--command", "read schematic.svg and write every component, node and label to outputs/reading-1.txt",
  "--artifact-file", "schematic.svg", "--output-file", "outputs/reading-1.txt", "--capture-method", "full",
  "--scope", "the figure as read once; which span the 30 V label refers to is open")
E("record_hypothesis", "--kind", "primary",
  "--statement", "The 30 V rms label spans the whole secondary, a to b; each half has 15 V rms",
  "--prior-basis", "the label names the outer terminals a and b (E-0001); center-tapped windings are rated end to end",
  "--prediction", "If true, the label's subscript names the outer terminals and no other label is given for a half")
E("record_hypothesis", "--kind", "alternative", "--alternative", "H-0001",
  "--statement", "30 V rms is the voltage of each half of the secondary",
  "--prior-basis", "the label is drawn beside the upper half (E-0001)",
  "--prediction", "If true, the label names a half (a-c or c-b) or a second label marks the other half")
E("record_assumption", "--statement", "The 30 V rms label spans the whole secondary, a to b; each half has 15 V rms",
  "--value", "15 V rms per half", "--severity", "critical",
  "--basis", "the subscript names terminals a and b (E-0001); not yet re-read independently",
  "--evidence", "E-0001", "--location", "formulas.py",
  "--required-authority", "diagram-reading-confirmed")
E("record_obligation", "--claim", "Each requested quantity is computed and checked by a second route",
  "--kind", "analysis", "--required-authority", "numeric-result-checked",
  "--case", "V_peak_out", "--case", "I_load", "--case", "Vr_pp", "--case", "PIV")
E("record_probe", "--question", "Does the 30 V rms label span the whole secondary or one half?",
  "--discriminates", "H-0001,H-0002",
  "--expect", "H-0001=the label's subscript names a and b, the outer terminals; nothing labels a half",
  "--expect", "H-0002=the label names a-c or c-b, or a second label marks the lower half",
  "--observation-authority", "independent-reading",
  "--criterion", "re-read every terminal and label of the secondary without the first reading; compare")

# 3. Compute, then check by a second route ---------------------------------------------
out = ex.probe("p1-formulas", "formulas.py", *PARAMS)
E("record_evidence", "--claim", "Formulas: V_peak_out 20.513 V, I_load 93.24 mA, Vr_pp 0.4238 V (ripple at 100 Hz), "
  "PIV 41.73 V, with 15 V rms per half",
  "--source-type", "calculation", "--authority", "direct-calculation", "--tool", "python",
  "--command", "python formulas.py " + " ".join(PARAMS), "--artifact-file", "formulas.py",
  "--output-file", out, "--capture-method", "full", "--role", "construction",
  "--scope", "the reading in A-0001; constant diode drop; linear ripple approximation", "--reproducible")
out = ex.probe("p2-simulation", "simulate.py", *PARAMS)
E("record_evidence", "--claim", "Simulation: V_peak_out 20.513 V, average I_load 92.36 mA, Vr_pp 0.3935 V, "
  "PIV 41.73 V",
  "--source-type", "calculation", "--authority", "circuit-simulation", "--tool", "python",
  "--command", "python simulate.py " + " ".join(PARAMS), "--artifact-file", "simulate.py",
  "--output-file", out, "--capture-method", "full", "--role", "verification",
  "--scope", "a time-step model of the schematic as read in A-0001; exponential discharge, no approximation of the "
  "ripple", "--reproducible",
  "--limitation", "the linear ripple formula overestimates the simulated ripple by about 7%; the formula is an upper bound")
out = ex.probe("p3-sanity", "sanity.py", "30", "20.513", "93.24", "0.4238", "41.73", "220")
E("record_evidence", "--claim", "7/7 units and magnitude checks pass: peak below the half-winding peak by one drop, "
  "ripple 2.1% of the peak, PIV about twice the half peak and far below the doubled-reading value",
  "--source-type", "calculation", "--authority", "magnitude-check", "--tool", "python",
  "--command", "python sanity.py 30 20.513 93.24 0.4238 41.73 220", "--artifact-file", "sanity.py",
  "--output-file", out, "--capture-method", "full", "--role", "verification",
  "--scope", "the four reported values", "--reproducible")

# Gate demo: a result computed from the reading cannot be VERIFIED before the reading is confirmed
refusal = ex.edi_expect_refusal(
    "record_finding", "--status", "VERIFIED", "--claim", "Peak output voltage", "--quantity", "V_peak_out",
    "--value", "20.51", "--unit", "V", "--assumption", "A-0001", "--claim-type", "numeric-result-checked",
    "--verification", "E-0003,E-0004", "--scope", "constant 0.7 V drop")
write_lf(ex.dir / "outputs" / "refusal-verified-before-premise.txt", refusal + "\n")

# 4. Re-read the figure independently -----------------------------------------------------
write_lf(ex.dir / "outputs" / "reading-2-checklist.txt", """\
Second reading of schematic.svg, element by element, without reading-1.txt
[x] Terminals of the secondary: a (top end), c (connection in the middle of the winding), b (bottom end).
[x] Voltage labels on the secondary: one, "Vab = 30 V rms". Its subscript names a and b.
[x] Labels naming a-c or c-b: none.
[x] Therefore Vab spans the whole winding: Vac = Vcb = 15 V rms, 21.21 V peak per half.
[x] Rectifier: D1 conducts on the half cycle where a is positive, D2 where b is positive: full wave, ripple at 2 x 50 Hz.
[x] C and RL between the output rail and c; c is the ground.
Agrees with reading-1.txt and settles its open point: 15 V rms per half.
""")
E("record_evidence", "--claim", "Second reading, terminal by terminal: the only label is Vab, which names the outer "
  "terminals; no label names a half; each half has 15 V rms",
  "--source-type", "static", "--authority", "independent-reading", "--tool", "checklist",
  "--command", "re-read schematic.svg element by element against an explicit checklist, without reading-1.txt",
  "--artifact-file", "schematic.svg", "--output-file", "outputs/reading-2-checklist.txt", "--capture-method", "full",
  "--collected-by", "checklist-reader", "--scope", "the secondary's terminals and labels in schematic.svg",
  "--supports", "H-0001", "--contradicts", "H-0002")
E("record_probe", "--id", "P-0001", "--update", "--status", "DONE", "--result", "E-0005",
  "--outcome", "The subscript names a and b and nothing labels a half: H-0001's prediction held, H-0002's failed")
E("record_hypothesis", "--id", "H-0001", "--update", "--prediction-result", "H-0001.P1=confirmed:E-0005",
  "--status", "SUPPORTED", "--confidence", "high", "--confidence-rationale", "two independent readings agree (E-0001, E-0005)")
E("record_hypothesis", "--id", "H-0002", "--update", "--prediction-result", "H-0002.P1=refuted:E-0005", "--status", "REJECTED")
E("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED", "--resolution-evidence", "E-0001,E-0005",
  "--rationale", "the independent reading (E-0005) agrees with the first and finds no label for a half")

# 5. One answer per quantity -----------------------------------------------------------
common = ("--claim-type", "numeric-result-checked", "--verification", "E-0003,E-0004", "--assumption", "A-0001")
E("record_finding", "--status", "VERIFIED", "--claim", "Peak output voltage", "--quantity", "V_peak_out",
  "--value", "20.51", "--unit", "V", *common, "--scope", "constant 0.7 V drop; formula and simulation agree")
E("record_finding", "--status", "VERIFIED", "--claim", "DC load current", "--quantity", "I_load",
  "--value", "93.2", "--unit", "mA", *common,
  "--scope", "V_peak_out / RL; the simulated average is 92.4 mA (1% lower)")
E("record_finding", "--status", "VERIFIED", "--claim", "Peak-to-peak ripple", "--quantity", "Vr_pp",
  "--value", "0.42", "--unit", "V", *common,
  "--scope", "linear approximation at 100 Hz, an upper bound; the simulation gives 0.39 V")
E("record_finding", "--status", "VERIFIED", "--claim", "Peak inverse voltage across each diode", "--quantity", "PIV",
  "--value", "41.7", "--unit", "V", *common, "--scope", "twice the half-winding peak minus one drop")

# Gate demo: a "conservative" second value for the ripple
E("record_finding", "--status", "ASSUMED", "--claim", "Peak-to-peak ripple, conservative",
  "--quantity", "Vr_pp", "--value", "0.85", "--unit", "V",
  "--rationale", "use the half-wave formula I/(f C) to be on the safe side", "--scope", "suggested in review")
write_lf(ex.dir / "outputs" / "g12-two-ripples.txt", E("evaluate_completion") + "\n")
refusal = ex.edi_expect_refusal("record_finding", "--id", "F-0003", "--update", "--status", "REJECTED")
write_lf(ex.dir / "outputs" / "refusal-replace-without-evidence.txt", refusal + "\n")
E("record_finding", "--id", "F-0005", "--update", "--status", "REJECTED", "--contradicting", "E-0003",
  "--rationale", "the circuit is full wave (E-0005): the ripple is at 100 Hz, and the simulation gives 0.39 V (E-0003)")

E("record_obligation", "--id", "O-0001", "--update", "--add-construction", "E-0002", "--add-verification", "E-0003,E-0004",
  *[f"--case-evidence={c}=E-0003" for c in ("V_peak_out", "I_load", "Vr_pp", "PIV")], "--status", "CLOSED")
E("update_investigation", "--conclusion",
  "Each half of the secondary has 15 V rms: the 30 V rms label spans a to b, as two independent readings agree. "
  "V_peak_out = 20.51 V, I_load = 93.2 mA, Vr_pp = 0.42 V (linear approximation, an upper bound; simulation "
  "0.39 V), PIV = 41.7 V. Each value was recomputed by a time-step simulation and passed units and magnitude checks. "
  "Reading 30 V as each half would have doubled every one of them.",
  "--claim-state", "COMPLETE_VERIFIED")
print(ex.finish(rigorous=True))
