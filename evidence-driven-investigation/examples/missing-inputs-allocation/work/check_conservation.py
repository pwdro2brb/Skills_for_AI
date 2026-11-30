"""Independent conservation check: recompute totals from the input and the output.

Does not import allocate.py. Reads the invoice export (amount column from
config.py, the layout assumption both share) and every allocation file in the
output folder, then compares per input line, per cost center and overall.

    python check_conservation.py INPUT_FOLDER OUTPUT_FOLDER
"""

import csv
import re
import sys
from decimal import Decimal
from pathlib import Path

import config


def main(inp, out):
    invoice = next(p for p in sorted(Path(inp).iterdir()) if re.match(r"^\d+\.csv$", p.name))
    at = ord(config.AMOUNT_COLUMN) - ord("A")
    with open(invoice, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))[1:]
    original = {str(n): Decimal(r[at]) for n, r in enumerate(rows, start=2)}
    alloc = next(Path(out).glob(f"{invoice.stem}_allocation*.csv"))
    with open(alloc, encoding="utf-8") as fh:
        data = [r for r in csv.reader(line for line in fh if not line.startswith("#"))][1:]
    parts, totals = {}, {}
    for _, line, cc, amount in data:
        if line == "TOTAL":
            totals[cc] = Decimal(amount)
        else:
            parts.setdefault(line, []).append((cc, Decimal(amount)))
    problems = 0
    print(f"input {invoice.name}: {len(original)} lines; output {alloc.name}: {sum(map(len, parts.values()))} parts")
    for line in sorted(original, key=int):
        got = sum((a for _, a in parts.get(line, [])), Decimal("0"))
        diff = got - original[line]
        problems += diff != 0
        print(f"line {line}: original {original[line]:.2f} allocated {got:.2f} diff {diff:.2f}")
    extra = sorted(set(parts) - set(original))
    problems += len(extra)
    by_cc = {}
    for items in parts.values():
        for cc, a in items:
            by_cc[cc] = by_cc.get(cc, Decimal("0")) + a
    for cc in sorted(by_cc):
        ok = totals.get(cc) == by_cc[cc]
        problems += not ok
        print(f"cost center {cc}: parts {by_cc[cc]:.2f} TOTAL row {totals.get(cc, Decimal('0')):.2f}"
              + ("" if ok else " MISMATCH"))
    total_in, total_out = sum(original.values()), sum(by_cc.values())
    problems += total_in != total_out
    print(f"overall: input {total_in:.2f} output {total_out:.2f} diff {total_out - total_in:.2f}")
    print(f"lines without allocation source: {extra or 'none'}")
    print("CONSERVED (tolerance 0.00)" if not problems else f"NOT CONSERVED: {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
