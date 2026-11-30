"""Tests of the allocation rules on synthetic inputs (no pytest needed).

    python test_allocation.py
"""

import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import allocate
import config

RESULTS = []


def case(name):
    def wrap(fn):
        try:
            fn()
            RESULTS.append((name, "PASS", ""))
        except Exception as exc:  # report every failure, keep going
            RESULTS.append((name, "FAIL", f"{type(exc).__name__}: {exc}"))
        return fn
    return wrap


def line(n, cc, amount):
    return {"line": n, "cost_center": cc, "amount": Decimal(amount)}


@case("direct lines go to their cost center")
def _():
    parts = allocate.allocate([line(2, "4102", "18.40"), line(3, "5310", "22.70")])
    assert parts == [(2, "4102", Decimal("18.40")), (3, "5310", Decimal("22.70"))], parts


@case("shared line is split by shipment count and the cents add up")
def _():
    lines = [line(2, "4102", "1"), line(3, "4102", "1"), line(4, "5310", "1"),
             line(5, "6020", "1"), line(6, "6020", "1"), line(7, "6020", "1"), line(8, None, "10.00")]
    shared = [(cc, a) for n, cc, a in allocate.allocate(lines) if n == 8]
    assert shared == [("4102", Decimal("3.33")), ("5310", Decimal("1.67")), ("6020", Decimal("5.00"))], shared
    assert sum(a for _, a in shared) == Decimal("10.00")


@case("a shared line with no cost center to receive it is an error, not a guess")
def _():
    try:
        allocate.allocate([line(2, None, "5.00")])
    except ValueError as exc:
        assert "cannot be split" in str(exc)
    else:
        raise AssertionError("no error")


@case("the invoice export is found by its numeric name only")
def _():
    with tempfile.TemporaryDirectory() as d:
        for name in ("40000001.csv", "CORREIO.csv", "40000001_old.csv", "notes.txt"):
            (Path(d) / name).write_text("x", encoding="utf-8")
        assert allocate.find_invoice(d).name == "40000001.csv"


@case("output is labelled NOT VALIDATED while assumptions are pending")
def _():
    assert config.PENDING, "this test expects pending assumptions"
    assert allocate.output_name("40000001", config.PENDING) == "40000001_allocation_NOT_VALIDATED.csv"
    with tempfile.TemporaryDirectory() as d:
        path = allocate.write_allocation(d, "1", [(2, "4102", Decimal("1.00"))], config.PENDING)
        first = path.read_text(encoding="utf-8").splitlines()[0]
        assert first.startswith("# NOT VALIDATED") and "A-0001" in first, first


@case("a final allocation is refused while assumptions are pending")
def _():
    try:
        allocate.guard(True, config.PENDING)
    except SystemExit as exc:
        assert "refusing" in str(exc)
    else:
        raise AssertionError("not refused")


for name, status, detail in RESULTS:
    print(f"{status} {name}" + (f" -- {detail}" if detail else ""))
failed = sum(s == "FAIL" for _, s, _ in RESULTS)
print(f"{len(RESULTS) - failed} passed, {failed} failed")
sys.exit(1 if failed else 0)
