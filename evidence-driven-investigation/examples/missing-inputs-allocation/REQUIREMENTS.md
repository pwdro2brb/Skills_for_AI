# Monthly courier cost allocation (synthetic example)

Written by the requester. The real invoice exports will be sent later.

1. The courier sends one invoice export per month as a CSV file. Its name is
   the invoice number only, digits, for example `40000001.csv`.
2. Each line is one shipment. Column C (sender) holds text such as
   `CC 4102 / Legal`; the four digits after `CC` are the cost center.
3. The amount of each shipment is in column E.
4. A shipment whose sender has no cost center (for example `MAILROOM`) is a
   shared cost. Split it among the cost centers of the same invoice in
   proportion to their number of shipments.
5. Produce one allocation file per invoice: one row per (invoice line, cost
   center) with the allocated amount, and a total per cost center.
6. The allocated amounts must add up to the invoice total.
