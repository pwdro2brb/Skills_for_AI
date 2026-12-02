#!/usr/bin/env python3
"""Add or update an assumption (A-0001, ...): a value or rule the work adopts
without confirmation, such as a column position, a file-name pattern or a
business rule nobody has confirmed yet.

Record one whenever the code (or any output) applies an answer to an open
question. Repeat its ID as a marker, 'ASSUMPTION A-0001', in every place the
work applies it: evaluate_completion.py scans those places (gate G10). A
PROVISIONAL critical assumption keeps the state below COMPLETE_*, so the
deliverable stays NOT_VALIDATED until evidence confirms the value; a
PROVISIONAL high one keeps the state below COMPLETE_VERIFIED.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger_core as core  # noqa: E402

EPILOG = """\
Examples:
  # The requirement says "the amount is in column E"; the real file has not been seen
  python scripts/record_assumption.py --ledger inv.json \\
      --statement "The amount to allocate is in column E of the courier sheet" \\
      --value "column E" --severity critical --unknown U-0001 \\
      --basis "The process description names column E; no real file was provided" --evidence E-0001 \\
      --location src/config.py --pattern "COLUMN_AMOUNT\\s*=" \\
      --required-authority schema-validation --requires-observation

  # In the code, wherever the value is applied:
  #   COLUMN_AMOUNT = "E"  # ASSUMPTION A-0001: not confirmed on a real file

  # Settle it with NEW evidence (the evidence the choice rested on cannot confirm it)
  python scripts/record_assumption.py --ledger inv.json --id A-0001 --update --status CONFIRMED \\
      --resolution-evidence E-0009 --rationale "E-0009: header row of the real March file has the amount in E"
  python scripts/record_assumption.py --ledger inv.json --id A-0002 --update --status REJECTED \\
      --resolution-evidence E-0010 --rationale "Finance answered: PERC uses the second number"

Statuses: PROVISIONAL, CONFIRMED, REJECTED. Severities: low, medium, high, critical.
A REJECTED assumption must disappear from the code: the scan fails while its marker
or its --pattern still appears. Locations and --pattern are checked by
evaluate_completion.py; paths are relative to the investigation's code root
(init_investigation.py --code-root).
"""


def main() -> int:
    p = core.base_parser("record_assumption.py", __doc__, EPILOG)
    p.add_argument("--id", help="Existing assumption to update (requires --update)")
    p.add_argument("--update", action="store_true")
    p.add_argument("--statement", help="What is assumed, stated so that evidence could confirm or refute it")
    p.add_argument("--value", help="The concrete value or rule the work applies")
    p.add_argument("--severity", choices=["low", "medium", "high", "critical"])
    p.add_argument("--unknown", action="append", default=[], help="Unknown IDs this assumption stands in for")
    p.add_argument("--basis", help="Why this value was chosen; say so when it is a guess")
    p.add_argument("--evidence", action="append", default=[], help="Evidence IDs the choice rests on")
    p.add_argument("--add-contradiction", action="append", default=[], help="Evidence IDs that contradict it")
    p.add_argument("--location", action="append", default=[],
                   help="File or folder (relative to the code root) that applies it and carries its marker")
    p.add_argument("--remove-location", action="append", default=[],
                   help="Location that no longer applies it (with --update; for example after a refactoring)")
    p.add_argument("--pattern", help="Regular expression for how the value looks in code; matches need the marker")
    p.add_argument("--required-authority", help="Claim type or authority tag that can confirm it")
    p.add_argument("--requires-observation", action="store_true", help="Only OBSERVED evidence can confirm it")
    p.add_argument("--status", choices=["PROVISIONAL", "CONFIRMED", "REJECTED"])
    p.add_argument("--resolution-evidence", action="append", default=[],
                   help="New evidence that confirmed or refuted it")
    p.add_argument("--rationale", help="Why the evidence settles it (with CONFIRMED or REJECTED)")
    p.add_argument("--input", type=Path, help="JSON object or list of new assumptions")
    args = p.parse_args()

    before, ledger = core.load_for_update(args.ledger)
    at = core.now_iso(args.timestamp)

    if args.id:
        core.require_update_flag(args)
        a = core.get_record(ledger, args.id, "assumptions")
        fields = {}
        for flag, field in (("statement", "statement"), ("value", "adopted_value"), ("severity", "severity"),
                            ("basis", "basis"), ("pattern", "code_pattern"),
                            ("required_authority", "required_authority"), ("status", "status"),
                            ("rationale", "resolution_rationale")):
            if getattr(args, flag) is not None:
                fields[field] = getattr(args, flag)
        if args.requires_observation:
            fields["requires_observation"] = True
        for flag, field in (("unknown", "unknowns"), ("evidence", "evidence"),
                            ("add_contradiction", "contradicting_evidence"),
                            ("resolution_evidence", "resolution_evidence")):
            vals = core.csv_list(getattr(args, flag))
            if vals:
                fields[field] = core.add_unique(a[field], vals)
        old_status = a["status"]
        if args.location or args.remove_location:
            missing = [loc for loc in args.remove_location if loc not in a["locations"]]
            if missing:
                raise core.LedgerError(f"{a['id']} has no location {missing[0]!r}; it has {a['locations']}", exit_code=1)
            kept = [loc for loc in a["locations"] if loc not in args.remove_location]
            fields["locations"] = core.add_unique(kept, args.location)
        core.update_record(a, fields, at)
        reopened = []
        if old_status == "CONFIRMED" and a["status"] != "CONFIRMED":
            reopened = core.reopen_findings_on_premise(ledger, a["id"], at, f"premise {a['id']} is now {a['status']}")
        core.commit(args.ledger, before, ledger)
        print(f"updated {a['id']} ({a['status']})")
        for line in reopened:
            print(line)
        return 0

    items = core.read_input(args.input)
    if not items:
        missing = [n for n in ("statement", "value", "basis") if not getattr(args, n)]
        if missing:
            p.error("new assumptions need " + ", ".join("--" + m for m in missing) + " (or --input)")
        items = [{
            "statement": args.statement, "adopted_value": args.value, "severity": args.severity or "critical",
            "unknowns": core.csv_list(args.unknown), "basis": args.basis,
            "evidence": core.csv_list(args.evidence),
            "contradicting_evidence": core.csv_list(args.add_contradiction),
            "locations": list(dict.fromkeys(args.location)), "code_pattern": args.pattern or "",
            "required_authority": args.required_authority, "requires_observation": args.requires_observation,
        }]
    created = []
    for item in items:
        if item.get("status") not in (None, "PROVISIONAL"):
            raise core.LedgerError("new assumptions start PROVISIONAL; confirm or reject them with --update "
                                   "once new evidence settles them")
        rec = core.make_record(ledger, "assumptions", at, item)
        created.append(rec["id"])
    core.commit(args.ledger, before, ledger)
    print(" ".join(created))
    if created:
        print("next: mark every place the work applies it with 'ASSUMPTION <id>' and keep outputs labelled "
              "NOT VALIDATED until it is confirmed", file=sys.stderr)
    return 0


if __name__ == "__main__":
    core.run(main)
