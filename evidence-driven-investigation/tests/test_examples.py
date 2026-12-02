"""Golden test: every example rebuilds byte-for-byte from its build_example.py.

This proves the committed example outputs are real script output, and that the
scripts are deterministic given EDI_FIXED_TIME.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ["software-debugging", "reverse-engineering", "mathematical-investigation", "data-analysis",
            "missing-inputs-allocation", "circuit-from-figure"]
GENERATED = ["investigation.json", "completion.json", "report.md", "report-rigorous.md"]


def files(folder: Path):
    out = {name: folder / name for name in GENERATED if (folder / name).exists()}
    for p in sorted((folder / "outputs").glob("*")):
        out[f"outputs/{p.name}"] = p
    return out


class TestExamples(unittest.TestCase):
    def test_examples_rebuild_identically(self):
        for name in EXAMPLES:
            with self.subTest(example=name), tempfile.TemporaryDirectory() as tmp:
                src = ROOT / "examples" / name
                dst = Path(tmp) / name
                proc = subprocess.run([sys.executable, str(src / "build_example.py"), str(dst)],
                                      capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                committed, rebuilt = files(src), files(dst)
                self.assertEqual(sorted(committed), sorted(rebuilt))
                for rel in committed:
                    self.assertEqual(committed[rel].read_bytes(), rebuilt[rel].read_bytes(), f"{name}/{rel} differs")

    def test_example_states(self):
        expected = {"software-debugging": "COMPLETE_VERIFIED", "reverse-engineering": "COMPLETE_VERIFIED",
                    "mathematical-investigation": "COMPLETE_WITH_LIMITATIONS",
                    "data-analysis": "COMPLETE_WITH_LIMITATIONS", "missing-inputs-allocation": "BLOCKED",
                    "circuit-from-figure": "COMPLETE_VERIFIED"}
        deliverable = {"COMPLETE_VERIFIED": "FINAL", "COMPLETE_WITH_LIMITATIONS": "FINAL_WITH_LIMITATIONS"}
        for name, state in expected.items():
            text = (ROOT / "examples" / name / "completion.json").read_text(encoding="utf-8")
            self.assertIn(f'"state": "{state}"', text, name)
            label = deliverable.get(state, "NOT_VALIDATED")
            self.assertIn(f'"deliverable": "{label}"', text, name)

    def test_circuit_example_shows_premise_first_and_one_answer_per_quantity(self):
        out = ROOT / "examples" / "circuit-from-figure" / "outputs"
        self.assertIn("F10", (out / "refusal-verified-before-premise.txt").read_text(encoding="utf-8"))
        self.assertIn("F08", (out / "refusal-replace-without-evidence.txt").read_text(encoding="utf-8"))
        two = (out / "g12-two-ripples.txt").read_text(encoding="utf-8")
        self.assertIn("[ ] G12", two)
        self.assertIn("Vr_pp has more than one answer", two)
        self.assertIn("7/7 checks pass", (out / "p3-sanity.txt").read_text(encoding="utf-8"))

    def test_missing_inputs_example_shows_the_scan_and_the_guard(self):
        out = ROOT / "examples" / "missing-inputs-allocation" / "outputs"
        draft = (out / "g10-draft.txt").read_text(encoding="utf-8")
        self.assertIn("[ ] G10", draft)
        self.assertIn("matches the pattern of A-0001 without", draft)
        self.assertIn("A02", (out / "refusal-confirm-with-basis.txt").read_text(encoding="utf-8"))
        self.assertIn("refusing to write a final allocation", (out / "p5-guard.txt").read_text(encoding="utf-8"))
        self.assertIn("CONSERVED (tolerance 0.00)", (out / "p4-conservation.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
