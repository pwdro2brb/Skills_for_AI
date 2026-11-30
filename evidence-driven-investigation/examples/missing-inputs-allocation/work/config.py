"""Every value the allocation adopts without confirmation lives here.

Each one is an assumption in the investigation ledger. Empty PENDING only when
the ledger shows the assumptions CONFIRMED; until then the program refuses to
write a final allocation and labels its output NOT VALIDATED.
"""

AMOUNT_COLUMN = "E"  # ASSUMPTION A-0001: from REQUIREMENTS.md; not seen in a real export
RESIDUAL_CENTS_TO = "largest-remainder"  # ASSUMPTION A-0002: nobody has said who absorbs residual cents

PENDING = ("A-0001", "A-0002")
