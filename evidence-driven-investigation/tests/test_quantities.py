"""Numerical answers: one answer per quantity, premises checked first, a second route per result.

These rules answer failures seen in a comparison on electronics exercises: a
center-tapped secondary read as if each half had the full voltage (every later
step consistent, every result doubled), and a computed capacitance replaced by
a "conservative" value twice as large without new evidence.
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_scripts import Base  # noqa: E402


class QuantityBase(Base):
    domain = "software"

    def setUp(self):
        super().setUp()
        self.ws.run("init_investigation", "--id", "t", "--title", "T", "--objective", "Solve the circuit",
                    "--mode", "investigative", "--domain", self.domain, "--limitation", "fixture")
        self.ws.two_hypotheses()
        self.ws.verified_obligation()

    def gate(self, gid):
        return next(g for g in self.ws.state()["gates"] if g["id"] == gid)

    def checked(self, tag):
        """Two verification records that together meet numeric-result-checked."""
        a = self.ws.evidence(f"recomputed {tag} by a second formula", "independent-calculation", "calculation",
                             role="verification")
        b = self.ws.evidence(f"units of {tag} balance at every step", "dimensional-analysis", "calculation",
                             role="verification")
        return f"{a},{b}"

    def finding(self, *args, ok=True):
        return self.ws.run("record_finding", *args, ok=ok)


class TestOneAnswerPerQuantity(QuantityBase):
    def test_two_values_for_one_quantity_fail_g12_until_one_is_rejected(self):
        self.finding("--status", "INFERRED", "--claim", "minimum capacitance", "--evidence", self.checked("C"),
                     "--quantity", "circuit-2.C_min", "--value", "214", "--unit", "uF", "--scope", "s")
        self.assertEqual(self.ws.state()["state"], "COMPLETE_VERIFIED")
        self.finding("--status", "INFERRED", "--claim", "minimum capacitance, conservative",
                     "--hypothesis", "H-0001", "--quantity", "circuit-2.C_min", "--value", "428", "--unit", "uF",
                     "--scope", "s")
        g = self.gate("G12")
        self.assertFalse(g["passed"])
        self.assertIn("circuit-2.C_min has more than one answer", g["failures"][0])
        self.assertNotIn(self.ws.state()["state"], ("COMPLETE_VERIFIED", "COMPLETE_WITH_LIMITATIONS"))
        proc = self.finding("--id", "F-0002", "--update", "--status", "REJECTED", ok=False)
        self.assertIn("F08", proc.stderr)  # replacing a value needs evidence against it
        e = self.ws.evidence("ripple formula with 2f gives 214 uF; 428 uF used f instead of 2f",
                             "independent-calculation", "calculation")
        self.finding("--id", "F-0002", "--update", "--status", "REJECTED", "--contradicting", e)
        self.assertTrue(self.gate("G12")["passed"])

    def test_rounding_within_tolerance_is_one_answer_but_units_must_match(self):
        self.finding("--status", "INFERRED", "--claim", "load current", "--hypothesis", "H-0001",
                     "--quantity", "IL", "--value", "21.1", "--unit", "mA", "--scope", "s")
        self.finding("--status", "INFERRED", "--claim", "load current again", "--hypothesis", "H-0001",
                     "--quantity", "IL", "--value", "21.12", "--unit", "mA", "--scope", "s")
        self.assertTrue(self.gate("G12")["passed"])
        self.finding("--status", "INFERRED", "--claim", "load current in amperes", "--hypothesis", "H-0001",
                     "--quantity", "IL", "--value", "0.0211", "--unit", "A", "--scope", "s")
        self.assertFalse(self.gate("G12")["passed"])

    def test_quantity_and_value_go_together_and_comma_is_converted(self):
        proc = self.finding("--status", "INFERRED", "--claim", "x", "--hypothesis", "H-0001",
                            "--quantity", "V", "--scope", "s", ok=False)
        self.assertIn("F11", proc.stderr)
        self.finding("--status", "INFERRED", "--claim", "x", "--hypothesis", "H-0001",
                     "--quantity", "V", "--value", "14,97", "--unit", "V", "--scope", "s")
        self.assertEqual(self.ws.data()["findings"][0]["value"], "14.97")
        self.assertIn("(V = 14.97 V)", self.ws.run("generate_report").stdout)


class TestPremiseFirst(QuantityBase):
    domain = "engineering"

    def reading(self):
        self.ws.run("record_evidence", "--claim", "Schematic: Vab = 24 V rms spans terminals a and b; c is the tap",
                    "--source-type", "static", "--authority", "figure-reading", "--tool", "reading",
                    "--command", "read circuit-1.svg", "--artifact-kind", "file", "--artifact-value", "circuit-1.svg",
                    "--scope", "the figure as read")
        self.ws.run("record_assumption", "--statement", "24 V rms is the whole secondary; each half has 12 V rms",
                    "--value", "12 V rms per half", "--basis", "the arrow spans a to b", "--evidence", "E-0003",
                    "--required-authority", "diagram-reading-confirmed", "--severity", "critical")

    def confirm(self):
        e = self.ws.run("record_evidence", "--claim", "Second reading, terminal by terminal: Vab is end to end",
                        "--source-type", "static", "--authority", "independent-reading", "--tool", "checklist",
                        "--command", "re-read circuit-1.svg element by element", "--artifact-kind", "file",
                        "--artifact-value", "circuit-1.svg", "--scope", "the figure", "--collected-by", "critic"
                        ).stdout.strip()
        self.ws.run("record_assumption", "--id", "A-0001", "--update", "--status", "CONFIRMED",
                    "--resolution-evidence", f"E-0003,{e}", "--rationale", "two readings agree")
        return e

    def test_result_cannot_be_verified_before_its_premise(self):
        self.reading()
        ver = self.checked("V_peak")
        args = ("--status", "VERIFIED", "--claim", "peak output", "--quantity", "c1.V_peak", "--value", "16.27",
                "--unit", "V", "--assumption", "A-0001", "--claim-type", "numeric-result-checked",
                "--verification", ver, "--scope", "0.7 V drop")
        self.assertIn("F10", self.finding(*args, ok=False).stderr)
        g11 = self.gate("G11")["failures"]
        self.assertTrue(any("never re-read independently" in f for f in g11), g11)
        self.confirm()
        self.finding(*args)
        r = self.ws.state()
        self.assertEqual(r["state"], "COMPLETE_VERIFIED", r["reasons"])

    def test_rejecting_or_invalidating_the_premise_reopens_the_result(self):
        self.reading()
        e = self.confirm()
        self.finding("--status", "VERIFIED", "--claim", "peak output", "--quantity", "c1.V_peak", "--value", "16.27",
                     "--unit", "V", "--assumption", "A-0001", "--claim-type", "numeric-result-checked",
                     "--verification", self.checked("V_peak"), "--scope", "s")
        proc = self.ws.run("record_evidence", "--invalidate", e, "--reason", "the critic read the wrong figure")
        self.assertIn("A-0001: CONFIRMED -> PROVISIONAL", proc.stdout)
        self.assertIn("F-0001: VERIFIED -> UNKNOWN (premise A-0001", proc.stdout)
        self.assertEqual(self.ws.data()["findings"][0]["epistemic_status"], "UNKNOWN")

    def test_numerical_answers_need_a_second_route_in_engineering(self):
        self.finding("--status", "INFERRED", "--claim", "ripple", "--hypothesis", "H-0001",
                     "--quantity", "c1.Vr", "--value", "0.41", "--unit", "V", "--scope", "s")
        self.assertIn("numeric-result-checked", self.gate("G11")["failures"][0])
        only = self.ws.evidence("recomputed the ripple", "independent-calculation", "calculation", role="verification")
        proc = self.finding("--id", "F-0001", "--update", "--status", "VERIFIED", "--claim-type",
                            "numeric-result-checked", "--verification", only, ok=False)
        self.assertIn("dimensional-analysis|magnitude-check", proc.stderr)
        mag = self.ws.evidence("ripple is 2.5% of the peak, below the 10% a working filter allows", "magnitude-check",
                               "calculation", role="verification")
        self.finding("--id", "F-0001", "--update", "--status", "VERIFIED", "--claim-type", "numeric-result-checked",
                     "--verification", f"{only},{mag}")
        self.assertTrue(self.gate("G11")["passed"])
        self.assertEqual(self.ws.state()["state"], "COMPLETE_VERIFIED")

    def test_ledgers_without_quantities_are_unaffected(self):
        data = self.ws.data()
        self.assertNotIn("quantity", json.dumps(data["findings"]))
        self.assertTrue(self.gate("G12")["passed"])
        self.assertTrue(self.gate("G11")["passed"])


if __name__ == "__main__":
    unittest.main()
