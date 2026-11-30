# Freight invoice allocation

1. The carrier sends one invoice per month as a CSV export. The file name is
   the invoice number only, for example `77120345.csv`.
2. Columns: A date, B waybill, C department code (for example `D12`),
   D PERC, E weight in kg, F amount.
3. PERC holds two numbers, for example `40/60`. One of them is the share of
   the department in column C; the rest is charged to shared services (`D00`).
4. Produce one CSV per invoice with the amount allocated to each department.
5. The department totals must add up to the invoice total.
