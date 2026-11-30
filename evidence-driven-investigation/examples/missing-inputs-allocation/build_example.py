"""Build the missing-inputs-allocation example: a finance automation written before
the real input files exist.

The requester describes a monthly courier cost allocation but has not sent a
real invoice export. The example shows what the skill asks for in that case:
the values the code adopts are recorded as assumptions and marked in the code,
the code scan catches a draft that hard-codes one of them, the allocation is
tested and its amounts reconciled on a synthetic fixture, the program refuses a
final output, and the computed state is BLOCKED with a NOT_VALIDATED deliverable.

Run:  python build_example.py            (rebuilds the outputs in this folder)
      python build_example.py OUT_DIR    (builds a copy elsewhere; used by the tests)
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _example_runner import Example, write_lf  # noqa: E402

ex = Example(HERE, sys.argv[1] if len(sys.argv) > 1 else None)
E = ex.edi

# 1. Frame -------------------------------------------------------------------
E("init_investigation", "--id", "courier-allocation", "--title", "Courier cost allocation before the real exports exist",
  "--objective", "Automate the monthly allocation of the courier invoice to cost centers, as REQUIREMENTS.md describes",
  "--mode", "investigative", "--domain", "finance",
  "--scope-in", "the allocation rules in REQUIREMENTS.md", "--scope-in", "the code in work/",
  "--scope-out", "booking the amounts in the accounting system",
  "--criterion", "allocated amounts add up to every invoice line, every cost-center total and the invoice total",
  "--criterion", "the allocation follows the rules in REQUIREMENTS.md",
  "--criterion", "the automation allocates a real invoice export correctly",
  "--limitation", "No real invoice export was available; every test ran on a synthetic fixture built from REQUIREMENTS.md",
  "--limitation", "Tested with a single Python interpreter on one platform",
  "--code-path", "work")
E("record_evidence", "--claim", "REQUIREMENTS.md: the export is named by the invoice number; the cost center follows 'CC' "
  "in column C; the amount is in column E; shared lines are split by shipment count; allocated amounts must add up",
  "--source-type", "document", "--authority", "primary-source", "--source", "REQUIREMENTS.md, written by the requester",
  "--artifact-file", "REQUIREMENTS.md",
  "--scope", "what the requester wrote; says nothing about the layout of the real exports")
E("record_evidence", "--claim", "The requester has not provided a real invoice export yet",
  "--source-type", "user-observation", "--authority", "user-report", "--source", "the requester",
  "--scope", "availability of the inputs while this work was done")

# 2. What is not known ---------------------------------------------------------
E("record_unknown", "--question", "In a real export, which column holds the shipment amount, and is row 1 the only header row?",
  "--severity", "critical", "--domain", "input layout", "--required-authority", "data-schema-valid",
  "--requires-observation", "--environment", "a real monthly export",
  "--probe", "open one real export and record its header row and first data rows")
E("record_unknown", "--question", "Who absorbs the residual cents when a shared amount does not split evenly?",
  "--severity", "high", "--domain", "business rule", "--required-authority", "user-reported",
  "--probe", "ask the finance team")
E("record_unknown", "--id", "U-0001", "--update", "--status", "BLOCKED",
  "--blocked-reason", "no real export has been provided (E-0002); the layout cannot be observed")

# 3. Obligations from the criteria ---------------------------------------------
E("record_obligation", "--claim", "Allocated amounts add up to every invoice line, every cost-center total and the invoice "
  "total (tolerance 0.00)", "--kind", "behavior", "--required-authority", "amounts-conserved",
  "--case", "fixture invoice 40000001", "--owner", "work/allocate.py")
E("record_obligation", "--claim", "The allocation follows REQUIREMENTS.md", "--kind", "behavior", "--severity", "major",
  "--required-authority", "function-works", "--owner", "work/allocate.py",
  "--case", "direct line", "--case", "shared line split by shipment count",
  "--case", "shared line with no receiver", "--case", "export found by numeric name")
E("record_obligation", "--claim", "The automation allocates a real invoice export correctly", "--kind", "behavior",
  "--required-authority", "function-works", "--case", "a real monthly export", "--blocking-unknown", "U-0001",
  "--owner", "work/allocate.py")
E("record_obligation", "--id", "O-0003", "--update", "--status", "BLOCKED",
  "--rationale", "needs a real export, which has not been provided (U-0001 is BLOCKED)")

# 4. Competing hypotheses about the input --------------------------------------
E("record_hypothesis", "--kind", "primary",
  "--statement", "Real exports have the layout REQUIREMENTS.md describes: one header row, amount in column E",
  "--prior-basis", "REQUIREMENTS.md items 2 and 3 (E-0001)",
  "--prediction", "If true, row 1 of a real export is the header and column E holds the amounts")
E("record_hypothesis", "--kind", "alternative", "--alternative", "H-0001",
  "--statement", "Real exports differ from the description (a title row, extra columns or a decimal comma)",
  "--prior-basis", "exports from billing systems often carry title rows and local number formats; nothing observed yet",
  "--prediction", "If true, row 1 of a real export is not the header, or column E is not the amount")
E("record_probe", "--question", "Does a real export match the described layout?", "--discriminates", "H-0001,H-0002",
  "--expect", "H-0001=row 1 is the header and column E parses as amounts on every line",
  "--expect", "H-0002=row 1 is a title, or column E holds something else, or amounts use a decimal comma",
  "--observation-authority", "schema-validation",
  "--criterion", "record the header row and five data rows of one real export")

# 5. Declare what the code will adopt, before building ---------------------------
E("record_assumption", "--statement", "The shipment amount is in column E of the export", "--value", "column E",
  "--severity", "critical", "--unknown", "U-0001",
  "--basis", "REQUIREMENTS.md item 3 names column E; no real export has been seen", "--evidence", "E-0001",
  "--location", "work/config.py", "--pattern", r"\[4\]|[\"']E[\"']",
  "--required-authority", "data-schema-valid", "--requires-observation")
E("record_assumption", "--statement", "Residual cents of a shared line go to the cost centers with the largest remainders",
  "--value", "largest remainder", "--severity", "high", "--unknown", "U-0002",
  "--basis", "a guess: REQUIREMENTS.md does not say; largest remainder keeps every share within one cent of exact",
  "--location", "work/config.py", "--required-authority", "user-reported")

# 6. A first draft, and what the scan says about it ----------------------------
(ex.dir / "work").mkdir()
shutil.copy(ex.dir / "config.py", ex.dir / "work" / "config.py")
shutil.copy(ex.dir / "draft_allocate.py", ex.dir / "work" / "allocate.py")
write_lf(ex.dir / "outputs" / "g10-draft.txt", E("evaluate_completion") + "\n")

# The draft reads row[4] directly: column E answered silently. Rebuild around the config point.
for name in ("allocate.py", "test_allocation.py", "check_conservation.py"):
    shutil.copy(ex.dir / name, ex.dir / "work" / name)
out = ex.probe("p1-syntax", "syntax_check.py", "work/config.py", "work/allocate.py")
E("record_evidence", "--claim", "work/config.py holds every unconfirmed choice; work/allocate.py reads them from it; both compile",
  "--source-type", "static", "--authority", "compiler", "--tool", "py_compile",
  "--command", "python syntax_check.py work/config.py work/allocate.py", "--artifact-file", "work/allocate.py",
  "--output-file", out, "--capture-method", "full", "--role", "construction",
  "--scope", "syntax only; says nothing about behavior", "--reproducible")

# 7. Verify by separate routes ---------------------------------------------------
out = ex.probe("p2-tests", "work/test_allocation.py")
E("record_evidence", "--claim", "6/6 rule tests pass: direct lines, shared split with a residual cent, no receiver is an error, "
  "numeric file name, NOT VALIDATED label, final output refused",
  "--source-type", "test", "--authority", "unit-test", "--tool", "python", "--command", "python work/test_allocation.py",
  "--artifact-file", "work/allocate.py", "--output-file", out, "--capture-method", "full", "--role", "verification",
  "--scope", "synthetic inputs only; not a real export", "--reproducible")
out = ex.probe("p3-run", "work/allocate.py", "fixtures", "work/out")
E("record_evidence", "--claim", "On the fixture, allocate.py wrote 40000001_allocation_NOT_VALIDATED.csv: 9 parts, "
  "a NOT VALIDATED banner naming A-0001 and A-0002",
  "--source-type", "runtime", "--authority", "runtime-trace", "--tool", "python",
  "--command", "python work/allocate.py fixtures work/out",
  "--artifact-file", "work/out/40000001_allocation_NOT_VALIDATED.csv", "--output-file", out, "--capture-method", "full",
  "--role", "construction", "--scope", "the synthetic fixture only", "--reproducible")
out = ex.probe("p4-conservation", "work/check_conservation.py", "fixtures", "work/out")
E("record_evidence", "--claim", "Fixture 40000001: every line, every cost-center total and the invoice total match "
  "(95.85 in, 95.85 out, difference 0.00)",
  "--source-type", "test", "--authority", "reconciliation-check", "--tool", "python",
  "--command", "python work/check_conservation.py fixtures work/out",
  "--artifact-file", "work/out/40000001_allocation_NOT_VALIDATED.csv", "--output-file", out, "--capture-method", "full",
  "--role", "verification", "--scope", "the synthetic fixture only; a real export may differ (U-0001)", "--reproducible")
out = ex.probe("p5-guard", "work/allocate.py", "fixtures", "work/out", "--final")
E("record_evidence", "--claim", "allocate.py --final refuses to write while A-0001 and A-0002 are pending",
  "--source-type", "runtime", "--authority", "runtime-trace", "--tool", "python",
  "--command", "python work/allocate.py fixtures work/out --final", "--artifact-file", "work/allocate.py",
  "--output-file", out, "--capture-method", "full", "--scope", "the guard in work/allocate.py", "--reproducible")
E("record_obligation", "--id", "O-0001", "--update", "--add-construction", "E-0005", "--add-verification", "E-0006",
  "--case-evidence", "fixture invoice 40000001=E-0006", "--status", "CLOSED")
E("record_obligation", "--id", "O-0002", "--update", "--add-construction", "E-0003", "--add-verification", "E-0004",
  *[f"--case-evidence={c}=E-0004" for c in ("direct line", "shared line split by shipment count",
                                            "shared line with no receiver", "export found by numeric name")],
  "--status", "CLOSED")

# Gate demo: the requirement that suggested column E cannot confirm it
refusal = ex.edi_expect_refusal("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                                "--resolution-evidence", "E-0001", "--rationale", "REQUIREMENTS.md says column E")
write_lf(ex.dir / "outputs" / "refusal-confirm-with-basis.txt", refusal + "\n")

# 8. Findings, conclusion, evaluation ----------------------------------------------
E("record_finding", "--status", "VERIFIED", "--claim", "On the synthetic fixture the allocated amounts add up exactly",
  "--claim-type", "amounts-conserved", "--verification", "E-0006", "--scope", "fixture 40000001 only")
E("record_finding", "--status", "VERIFIED", "--claim", "The allocation rules of REQUIREMENTS.md are implemented as written",
  "--claim-type", "function-works", "--verification", "E-0004", "--scope", "six synthetic cases")
E("record_finding", "--status", "UNKNOWN", "--claim", "The automation allocates a real export correctly",
  "--unknown", "U-0001", "--scope", "real monthly exports")
E("update_investigation", "--conclusion",
  "A working prototype, NOT VALIDATED. On a synthetic fixture the rules are implemented and the amounts reconcile "
  "to the cent. Two values the code needs are assumptions: the amount column (A-0001, critical, from the requirement "
  "text only) and the residual-cent rule (A-0002, a guess). Both sit in work/config.py, marked; the program labels "
  "its output NOT VALIDATED and refuses --final. To finish: one real export (confirms or rejects A-0001) and the "
  "finance team's residual-cent rule (A-0002).",
  "--claim-state", "BLOCKED")
print(ex.finish(rigorous=True))
