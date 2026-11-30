"""First draft: it works on the fixture, but the amount column is hard-coded."""

import csv
import re
import sys
from decimal import Decimal
from pathlib import Path

CC = re.compile(r"\bCC\s*(\d{4})\b")


def allocate(path):
    rows = list(csv.reader(open(path, encoding="utf-8")))[1:]
    totals = {}
    for row in rows:
        m = CC.search(row[2])
        if m:
            totals[m.group(1)] = totals.get(m.group(1), Decimal("0")) + Decimal(row[4])
    return totals


if __name__ == "__main__":
    print(allocate(Path(sys.argv[1])))
