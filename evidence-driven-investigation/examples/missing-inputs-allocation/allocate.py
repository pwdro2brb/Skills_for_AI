"""Courier cost allocation, built before the real invoice exports were available.

Every unconfirmed choice comes from config.py, where each one is marked with
its assumption ID. While config.PENDING is not empty the output is labelled
NOT VALIDATED, and --final is refused.

    python allocate.py INPUT_FOLDER OUTPUT_FOLDER [--final]
"""

import csv
import re
import sys
from decimal import Decimal
from pathlib import Path

import config

CC = re.compile(r"\bCC\s*(\d{4})\b")
INVOICE_NAME = re.compile(r"^\d+\.csv$")  # REQUIREMENTS.md, item 1: the name is the invoice number only


def find_invoice(folder):
    """The single file whose name is digits only; anything else is ambiguous."""
    found = sorted(p for p in Path(folder).iterdir() if INVOICE_NAME.match(p.name))
    if len(found) != 1:
        raise ValueError(f"expected exactly one invoice export named <digits>.csv in {folder}, found {len(found)}")
    return found[0]


def column_index(letter):
    return ord(letter.upper()) - ord("A")


def read_lines(path):
    amount_at = column_index(config.AMOUNT_COLUMN)
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    lines = []
    for number, row in enumerate(rows[1:], start=2):  # row 1 is the header
        m = CC.search(row[2])
        lines.append({"line": number, "cost_center": m.group(1) if m else None,
                      "amount": Decimal(row[amount_at])})
    return lines


def split_cents(cents, weights):
    """Split an amount in cents by weights; residual cents follow config.RESIDUAL_CENTS_TO."""
    if config.RESIDUAL_CENTS_TO != "largest-remainder":
        raise ValueError(f"unknown residual rule {config.RESIDUAL_CENTS_TO!r}")
    total = sum(weights.values())
    exact = {k: Decimal(cents) * w / total for k, w in weights.items()}
    parts = {k: int(v) for k, v in exact.items()}
    order = sorted(weights, key=lambda k: (-(exact[k] - parts[k]), k))
    for k in order[: cents - sum(parts.values())]:
        parts[k] += 1
    return parts


def allocate(lines):
    """One part per (line, cost center). Shared lines are split by shipment count."""
    counts = {}
    for ln in lines:
        if ln["cost_center"]:
            counts[ln["cost_center"]] = counts.get(ln["cost_center"], 0) + 1
    parts = []
    for ln in lines:
        if ln["cost_center"]:
            parts.append((ln["line"], ln["cost_center"], ln["amount"]))
            continue
        if not counts:
            raise ValueError(f"shared line {ln['line']} cannot be split: no cost center in this invoice")
        cents = int((ln["amount"] * 100).to_integral_value())
        for cc, c in sorted(split_cents(cents, counts).items()):
            parts.append((ln["line"], cc, Decimal(c) / 100))
    return parts


def output_name(invoice, pending):
    return f"{invoice}_allocation" + ("_NOT_VALIDATED" if pending else "") + ".csv"


def write_allocation(out_dir, invoice, parts, pending):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / output_name(invoice, pending)
    totals = {}
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        if pending:
            fh.write("# NOT VALIDATED: depends on " + ", ".join(f"ASSUMPTION {a}" for a in pending)
                     + " (see the investigation ledger). Do not book these amounts.\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["invoice", "line", "cost_center", "amount"])
        for line, cc, amount in parts:
            w.writerow([invoice, line, cc, f"{amount:.2f}"])
            totals[cc] = totals.get(cc, Decimal("0")) + amount
        for cc in sorted(totals):
            w.writerow([invoice, "TOTAL", cc, f"{totals[cc]:.2f}"])
    return path


def guard(final, pending):
    if final and pending:
        raise SystemExit("refusing to write a final allocation: assumptions " + ", ".join(pending)
                         + " are not confirmed (see config.py)")


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    final = "--final" in argv
    guard(final, config.PENDING)
    invoice_file = find_invoice(argv[0])
    parts = allocate(read_lines(invoice_file))
    path = write_allocation(argv[1], invoice_file.stem, parts, config.PENDING)
    print(f"wrote {Path(path).as_posix()} ({len(parts)} parts)")


if __name__ == "__main__":
    main(sys.argv[1:])
