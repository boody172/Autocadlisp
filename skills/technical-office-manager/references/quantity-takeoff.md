# Quantity take-off (حصر الكميات) and BOQ checks

## 1. Intake checklist
1. The drawings, with revisions. Which drawing governs where they conflict?
2. The scope: which elements, floors and zones are included, and which are excluded.
3. **The method of measurement**, as named in the contract or BOQ preamble:
   - **SMM7 / NRM2**: UK and Gulf practice.
   - **POMI**: older Gulf contracts.
   - **CESMM**: civil works.
   - **Local practice**: for example in Egypt or Saudi government works.
   If unknown, ask. Don't guess: the method changes deductions for openings, laps and so on.
4. The units required per item, and the rounding rule.
5. Waste or wastage factors. These are only included if the user asks, and each factor is confirmed. A BOQ quantity is normally net (no waste). An order quantity includes waste.
6. The output format: a BOQ comparison, a material order, or a quantity sheet per element.

## 2. Method
1. Build a measurement sheet with one row per measured item:
   - element
   - location / grid / drawing reference
   - formula (L × W × H × no.)
   - quantity
   - unit
2. Measure from **dimensions written on the drawing**, never by scaling a PDF, unless the user accepts scaled values. If you do scale, label those rows "scaled".
3. Apply the deductions per the method of measurement, and show each deduction as its own row.
4. Group the rows by BOQ item. Subtotal each item and reconcile it against the BOQ quantity. Report the difference, both as an amount and as a %.
5. Keep net quantities and waste in separate columns.

## 3. Gates
- Recompute every row by script: a spreadsheet with live formulas, or Python.
- Each drawing area is measured once. Check for double counting and for missed zones: list the zones covered against the plan.
- Units are consistent within each item.
- Every quantity cites its drawing reference.
- Any assumption (a missing dimension, an unclear detail) is labelled, and sent back as an RFI if needed.

## 4. Deliverable
- An Excel sheet with live formulas: the measurement sheet, the summary per BOQ item, and the variance against the BOQ.
- A short note listing:
  - the assumptions
  - the conflicts found
  - the suggested RFIs
