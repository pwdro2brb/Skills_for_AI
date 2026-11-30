"""Assumptions, the code-consistency scan, domain requirements and the deliverable label.

These rules answer a failure seen in practice: an agent that called a value
UNKNOWN in its report and then hard-coded one answer to it in the code, and
shipped a file that looked final although the work was BLOCKED.
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_scripts import Base, core  # noqa: E402


class AssumptionBase(Base):
    def setUp(self):
        super().setUp()
        self.ws.init()
        self.ws.two_hypotheses()

    def requirement(self, text="The process description says the amount is in column E"):
        return self.ws.evidence(text, "user-report", "user-observation")

    def assume(self, *extra, severity="critical", evidence=None, ok=True):
        evidence = evidence if evidence is not None else self.requirement()
        args = ["--statement", "The amount is in column E", "--value", "column E", "--severity", severity,
                "--basis", "named in the process description; no real file seen"]
        if evidence:
            args += ["--evidence", evidence]
        return self.ws.run("record_assumption", *args, *extra, ok=ok)

    def gate(self, result, gid):
        return next(g for g in result["gates"] if g["id"] == gid)


class TestAssumptionRules(AssumptionBase):
    def test_provisional_critical_assumption_keeps_the_work_not_validated(self):
        self.ws.verified_obligation()
        self.assertEqual(self.ws.state()["deliverable"], "FINAL")
        self.assertEqual(self.assume().stdout.strip(), "A-0001")
        r = self.ws.state()
        self.assertEqual(r["state"], "PARTIALLY_VERIFIED")
        self.assertEqual(r["deliverable"], "NOT_VALIDATED")
        self.assertEqual(r["provisional_assumptions"], ["A-0001"])
        self.assertFalse(self.gate(r, "G9")["passed"])
        self.assertIn("DELIVERABLE: NOT_VALIDATED (provisional assumptions: A-0001)",
                      self.ws.run("evaluate_completion").stdout)

    def test_high_provisional_assumption_limits_the_state(self):
        self.ws.verified_obligation()
        self.assume(severity="high")
        r = self.ws.state()
        self.assertEqual(r["state"], "COMPLETE_WITH_LIMITATIONS")
        self.assertEqual(r["deliverable"], "FINAL_WITH_LIMITATIONS")
        self.assertIn("A-0001 (high) is PROVISIONAL", " ".join(r["reasons"]))

    def test_medium_or_low_provisional_assumption_is_only_reported(self):
        self.ws.verified_obligation()
        self.assume(severity="medium")
        r = self.ws.state()
        self.assertEqual((r["state"], r["provisional_assumptions"]), ("COMPLETE_VERIFIED", ["A-0001"]))

    def test_critical_assumption_must_cite_evidence(self):
        proc = self.assume(evidence="", ok=False)
        self.assertIn("A04", proc.stderr)
        proc = self.assume(severity="high", evidence="")
        self.assertIn("WARNING A04", proc.stderr)

    def test_new_assumptions_start_provisional(self):
        e = self.requirement()
        item = {"statement": "s", "adopted_value": "v", "basis": "b", "evidence": [e], "status": "CONFIRMED"}
        f = self.ws.file("a.json", json.dumps(item))
        self.assertIn("start PROVISIONAL", self.ws.run("record_assumption", "--input", f, ok=False).stderr)

    def test_confirmation_needs_new_evidence_of_the_required_authority(self):
        self.ws.verified_obligation()
        basis = self.requirement()
        self.assume("--required-authority", "schema-validation", "--requires-observation", evidence=basis)
        proc = self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                           "--resolution-evidence", basis, "--rationale", "the description says so", ok=False)
        self.assertIn("A02", proc.stderr)
        weak = self.ws.evidence("the user repeated that the amount is in E", "user-report", "user-observation")
        proc = self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                           "--resolution-evidence", weak, "--rationale", "asked again", ok=False)
        self.assertIn("A01", proc.stderr)
        seen = self.ws.evidence("header row of the real March file has 'Valor' in column E", "schema-validation", "test")
        self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                    "--resolution-evidence", seen, "--rationale", "observed on the real file")
        r = self.ws.state()
        self.assertEqual((r["state"], r["deliverable"]), ("COMPLETE_VERIFIED", "FINAL"))

    def test_rejection_needs_evidence_and_rationale(self):
        self.assume()
        proc = self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "REJECTED", ok=False)
        self.assertIn("A03", proc.stderr)

    def test_contradicting_evidence_is_linked_and_fails_g9(self):
        self.ws.verified_obligation()
        self.assume(severity="low")
        e = self.ws.evidence("the real file has the amount in column F", "schema-validation", "test",
                             extra=("--contradicts", "A-0001"))
        self.assertEqual(self.ws.data()["assumptions"][0]["contradicting_evidence"], [e])
        r = self.ws.state()
        self.assertNotIn(r["state"], ("COMPLETE_VERIFIED", "COMPLETE_WITH_LIMITATIONS"))
        self.assertIn(f"A-0001 is contradicted by {e}", " ".join(self.gate(r, "G9")["failures"]))

    def test_resolving_the_unknown_does_not_settle_the_assumption(self):
        self.ws.verified_obligation()
        self.ws.run("record_unknown", "--question", "Which column holds the amount?", "--severity", "high",
                    "--required-authority", "schema-validation")
        self.assume("--unknown", "U-0001", severity="low")
        seen = self.ws.evidence("real header row: amount in column E", "schema-validation", "test")
        proc = self.ws.run("record_unknown", "--id", "U-0001", "--update", "--status", "RESOLVED",
                           "--resolution-evidence", seen, "--rationale", "observed")
        self.assertIn("A06", proc.stderr)
        self.assertIn("still PROVISIONAL although U-0001 is RESOLVED", " ".join(self.gate(self.ws.state(), "G9")["failures"]))

    def test_invalidating_the_confirmation_reopens_the_assumption(self):
        self.assume()
        seen = self.ws.evidence("real header row: amount in column E", "schema-validation", "test")
        self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                    "--resolution-evidence", seen, "--rationale", "observed")
        proc = self.ws.run("record_evidence", "--invalidate", seen, "--reason", "it was last year's layout")
        self.assertIn("A-0001: CONFIRMED -> PROVISIONAL", proc.stdout)
        self.assertEqual(self.ws.data()["assumptions"][0]["status"], "PROVISIONAL")

    def test_invalid_pattern_and_absolute_location_are_refused(self):
        basis = self.requirement()
        self.assertIn("A05", self.assume("--pattern", "([", evidence=basis, ok=False).stderr)
        self.assertIn("A05", self.assume("--location", "/etc/passwd", evidence=basis, ok=False).stderr)
        self.assertIn("A05", self.assume("--location", "C:/data/x.py", evidence=basis, ok=False).stderr)

    def test_ledgers_from_1_0_without_assumptions_still_work(self):
        data = self.ws.data()
        del data["assumptions"]
        self.ws.ledger.write_text(json.dumps(data), encoding="utf-8")
        self.ws.run("validate_ledger")
        self.assume()
        self.assertEqual(len(self.ws.data()["assumptions"]), 1)


class TestCodeScan(AssumptionBase):
    def code(self, name, text):
        p = self.ws.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def g10(self):
        return self.gate(self.ws.state(), "G10")

    def test_declared_location_must_carry_the_marker(self):
        self.ws.verified_obligation()
        self.code("src/config.py", 'COLUMN_AMOUNT = "E"\n')
        self.assume("--location", "src/config.py", severity="low")
        g = self.g10()
        self.assertFalse(g["passed"])
        self.assertIn("no 'ASSUMPTION A-0001' marker is there", g["failures"][0])
        self.code("src/config.py", 'COLUMN_AMOUNT = "E"  # ASSUMPTION A-0001: not confirmed on a real file\n')
        r = self.ws.state()
        self.assertTrue(self.gate(r, "G10")["passed"])
        self.assertEqual(r["code_scan"]["markers"], {"A-0001": ["src/config.py:1"]})
        self.assertEqual(r["state"], "COMPLETE_VERIFIED")

    def test_unmarked_use_of_the_value_is_caught_by_the_pattern(self):
        self.code("src/config.py", '# ASSUMPTION A-0001\nCOLUMN_AMOUNT = "E"\n')
        self.code("src/rateio.py", 'from config import COLUMN_AMOUNT\nvalue = sheet["E2"].value\n')
        self.assume("--location", "src/config.py", "--pattern", r"[\"']E\d*[\"']")
        self.ws.run("update_investigation", "--add-code-path", "src")
        failures = self.g10()["failures"]
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("src/rateio.py:2: matches the pattern of A-0001 without", failures[0])
        self.code("src/rateio.py", 'from config import COLUMN_AMOUNT\nvalue = sheet[COLUMN_AMOUNT + "2"].value\n')
        self.assertTrue(self.g10()["passed"])

    def test_stray_and_rejected_markers(self):
        self.code("src/a.py", "x = 1  # ASSUMPTION A-0009\n")
        self.ws.run("update_investigation", "--add-code-path", "src")
        self.assertIn("names no assumption in the ledger", self.g10()["failures"][0])
        self.code("src/a.py", "x = 1  # ASSUMPTION A-0001\n")
        self.assume("--location", "src/a.py", severity="low")
        self.assertTrue(self.g10()["passed"])
        refuted = self.ws.evidence("the real file has the amount in column F", "schema-validation", "test")
        self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "REJECTED",
                    "--resolution-evidence", refuted, "--rationale", "observed column F")
        self.assertIn("still applies A-0001, which is REJECTED", self.g10()["failures"][0])
        self.code("src/a.py", "x = 1  # column F, observed in E-0004\n")
        self.assertTrue(self.g10()["passed"])
        (self.ws.dir / "src" / "a.py").unlink()  # removing the rejected code entirely is fine too
        self.code("src/b.py", "x = 2\n")
        self.assertTrue(self.g10()["passed"])

    def test_locations_can_be_moved(self):
        self.code("src/old.py", "COL = 'E'  # ASSUMPTION A-0001\n")
        self.assume("--location", "src/old.py", severity="low")
        (self.ws.dir / "src" / "old.py").rename(self.ws.dir / "src" / "config.py")
        self.assertIn("does not exist", self.g10()["failures"][0])
        self.ws.run("record_assumption", "--id", "A-0001", "--update", "--remove-location", "src/old.py",
                    "--location", "src/config.py")
        self.assertEqual(self.ws.data()["assumptions"][0]["locations"], ["src/config.py"])
        self.assertTrue(self.g10()["passed"])
        proc = self.ws.run("record_assumption", "--id", "A-0001", "--update", "--remove-location", "nope.py", ok=False)
        self.assertIn("has no location", proc.stderr)

    def test_missing_location_and_scan_without_the_ledger_path(self):
        self.assume("--location", "src/missing.py")
        self.assertIn("does not exist under the code root", self.g10()["failures"][0])
        result = core.evaluate(self.ws.data())
        g10 = next(g for g in result["gates"] if g["id"] == "G10")
        self.assertIn("code not scanned", g10["failures"][0])

    def test_code_root_is_stored_relative_to_the_ledger(self):
        self.code("proj/src/config.py", "COL = 'E'  # ASSUMPTION A-0001\n")
        ledger = self.ws.dir / "proj" / ".investigations" / "x" / "inv.json"
        self.ws.ledger = ledger
        self.ws.run("init_investigation", "--id", "x", "--title", "X", "--objective", "O", "--mode", "investigative",
                    "--code-root", "proj", "--code-path", "src")
        self.assertEqual(self.ws.data()["investigation"]["code_root"], "../..")
        self.assume("--location", "src/config.py", severity="low")
        r = self.ws.state()
        self.assertEqual(r["code_scan"]["markers"], {"A-0001": ["src/config.py:1"]})
        self.assertTrue(self.gate(r, "G10")["passed"])

    def test_claimed_state_is_checked_against_the_scan(self):
        self.ws.verified_obligation()
        self.code("src/config.py", 'COL = "E"\n')
        self.assume("--location", "src/config.py", severity="low")
        proc = self.ws.run("update_investigation", "--claim-state", "COMPLETE_VERIFIED", ok=False)
        self.assertIn("X01", proc.stderr)


class TestDomainAndReport(AssumptionBase):
    def test_finance_needs_a_conservation_obligation(self):
        self.ws.run("init_investigation", "--id", "t", "--title", "T", "--objective", "Allocate courier costs",
                    "--mode", "investigative", "--domain", "finance", "--limitation", "fixtures only", "--force")
        self.ws.two_hypotheses()
        self.ws.verified_obligation()
        r = self.ws.state()
        self.assertEqual(r["state"], "PARTIALLY_VERIFIED")
        self.assertIn("amounts-conserved", self.gate(r, "G11")["failures"][0])
        oid = self.ws.run("record_obligation", "--claim", "allocated parts add up to each invoice, tolerance 0.00",
                          "--kind", "behavior", "--required-authority", "amounts-conserved").stdout.strip()
        self.assertTrue(self.gate(self.ws.state(), "G11")["passed"])
        unit = self.ws.evidence("unit tests of the allocation pass", "unit-test", "test", role="verification")
        proc = self.ws.run("record_obligation", "--id", oid, "--update", "--add-verification", unit,
                           "--status", "CLOSED", ok=False)
        self.assertIn("amounts-conserved", proc.stderr)
        recon = self.ws.evidence("sum of parts equals each invoice total on 3 fixtures (diff 0.00)",
                                 "reconciliation-check", "test", role="verification")
        self.ws.run("record_obligation", "--id", oid, "--update", "--add-verification", recon, "--status", "CLOSED")
        self.assertEqual(self.ws.state()["state"], "COMPLETE_VERIFIED")

    def test_completion_needs_every_critical_unknown_and_required_case(self):
        self.ws.verified_obligation()
        self.ws.run("record_unknown", "--question", "Is PERC the first or second number?", "--severity", "critical")
        self.assertEqual(self.ws.state()["deliverable"], "NOT_VALIDATED")
        oid = self.ws.run("record_obligation", "--claim", "works on the real files", "--severity", "major",
                          "--required-authority", "function-works", "--case", "real March file").stdout.strip()
        v = self.ws.evidence("fixture tests pass", "unit-test", "test", role="verification")
        proc = self.ws.run("record_obligation", "--id", oid, "--update", "--add-verification", v,
                           "--status", "CLOSED", ok=False)
        self.assertIn("required case 'real March file' has no active evidence", proc.stderr)

    def test_reports_show_the_deliverable_and_the_assumptions(self):
        (self.ws.dir / "config.py").write_text("COL = 'E'  # ASSUMPTION A-0001\n", encoding="utf-8")
        self.assume("--location", "config.py")
        concise = self.ws.run("generate_report").stdout
        self.assertIn("**Deliverable:** `NOT_VALIDATED`", concise)
        self.assertIn("Provisional assumptions: A-0001.", concise)
        self.assertIn("## Assumptions the work depends on", concise)
        self.assertIn("config.py:1", concise)
        rigorous = self.ws.run("generate_report", "--format", "rigorous").stdout
        self.assertIn("## 11. Assumptions and code markers", rigorous)
        self.assertIn("| G10 | yes |", rigorous)
        self.assertNotIn("ASSUMPTION A-0001", concise + rigorous)  # a report never looks like a marker

    def test_reports_without_assumptions_stay_short(self):
        self.ws.verified_obligation()
        concise = self.ws.run("generate_report").stdout
        self.assertIn("**Deliverable:** `FINAL`", concise)
        self.assertNotIn("Assumptions the work depends on", concise)


if __name__ == "__main__":
    unittest.main()
