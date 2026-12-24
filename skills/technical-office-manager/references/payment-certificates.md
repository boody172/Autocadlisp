# Payment certificates (مستخلصات / Interim Payment Certificates)

Money changes hands on these. Treat every cell as audited.

## Contents
1. Intake checklist
2. The standard structure
3. Running (جاري) certificates: the carry-forward rule
4. Mandatory checks
5. Common traps found in real templates
6. Deliverable format

## 1. Intake checklist
Ask for everything missing, in one message:
1. The contractor or subcontractor's legal name, exactly as on their trade licence or contract.
2. The certificate type and number:
   - **First certificate** (مستخلص أول)
   - **Running certificate** (جاري No. n)
   - **Final certificate** (ختامي)
3. The certificate date (default: today) and the period it covers.
4. The template or previous certificate: the actual Excel file. If the user has a house template, use it exactly, and change only what must change.
5. The items: description, unit, contract rate, and for this period the quantity executed (or the units / villas / floors done).
6. **The rate for every item.** Confirm with the user every time: they may raise or lower a rate for this certificate.
7. The completion percentage per stage if the rate is paid in stages, for example 30% on first fix and 70% on completion. Ask; don't assume a split.
8. The deductions, each one confirmed with its basis:
   - retention %
   - advance-payment recovery %
   - penalties or back-charges
   - materials on site
   - previous payments
9. Tax: whether VAT applies, at what rate, and whether it's calculated on the gross or the net. Rates differ by country and change. Confirm with the user. Typical current rates are in `codes-regions.md`, marked to-verify.
10. The approval chain or signatures to print. For example: project manager, technical office, contractor, site engineer, accounts.

## 2. The standard structure
Whatever the template looks like, every certificate reduces to this per item:

| Field | Meaning | Formula |
|---|---|---|
| Rate | contract rate per unit | input |
| % due | stage completion factor | input (1.0 if no staging) |
| Prev qty | cumulative quantity up to the last certificate | carried from the last certificate's cumulative quantity |
| Curr qty | quantity this period | input |
| Cum qty | cumulative to date | Prev qty + Curr qty |
| Prev value | | Prev qty × Rate × % |
| Cum value | | Cum qty × Rate × % |
| Curr value | | Cum value − Prev value (= Curr qty × Rate × %) |

Then the totals:
- **Gross cumulative** = Σ Cum value
- **Deductions**, each shown as its own line with its basis
- **Net cumulative** = Gross cumulative − Deductions
- **Less previously certified**
- **Net this certificate**
- **VAT**, if it applies
- **Amount due**, plus the amount in words (التفقيط) if the template has it

Keep the formulas live in Excel: don't paste values. A reviewer must be able to click a cell and see the formula.

When the quantity is a list of unit numbers (villas, apartments, rooms), store the list as text with a single separator, for example `110-111-112`. Count it with a formula that can't silently miss items (see the traps below). Always show the count next to the list.

## 3. Running (جاري) certificates: the carry-forward rule
1. For each item, this period's **current** list or quantity is moved into **previous**, merged with the old previous.
2. The new current is filled only with what the user says was executed this period.
3. Only these change:
   - the contractor (if different)
   - the date
   - the certificate number, and the number in the title
   - the current quantities
   - any rate the user explicitly changed
4. Everything else stays: formulas, layout, percentages, deductions basis.

## 4. Mandatory checks (block delivery if any fails)
1. **Carry-forward check, per item:**
   - New *Prev qty* = old *Cum qty*.
   - New *Prev value* = old *Cum value*.
2. **Carry-forward check, total:**
   - New total *Prev value* = old total *Cum value*, **before** deductions and tax.
   - Compare against the gross cumulative, not the net. Comparing against the net is a classic error that hides the deductions.
3. Recompute every row and total independently. Use `scripts/check_certificate.py`, or a second calculation path, and compare to the last unit.
4. Deductions: each one has a stated basis and recomputes from it.
5. Tax applied once, at the confirmed rate, on the confirmed base.
6. The amount in words matches the figure.
7. No leftover names, dates or numbers from the template's original contractor.

If any check fails, **don't deliver.** Tell the user exactly which item and which figure differ, and by how much.

## 5. Common traps found in real templates
Look for these in every template the user gives you, and report any you find:
- **Counting ranges too short.** For example, a `SEARCH`/`ROW($A$1:$A$259)` construct that only counts unit numbers up to 259. A unit numbered 1013 is then silently dropped once it moves to "previous". Use one large fixed range for both columns, or a split-and-count approach.
- **Separators.** Only one separator character may be used. A comma, slash or space inside the list breaks the count without showing any error.
- **Duplicates.** A unit listed twice may count once, or twice, depending on the formula. Decide which is intended, and flag duplicates.
- **Old sheets with different logic.** For example, the current value computed from the previous quantity, or a percentage missing on one column. Never copy logic from an old sheet without checking it against the standard structure.
- **Hidden helper cells.** Cells outside the print area may feed totals, or may look like they do. Trace every total's precedents.
- **Tax inactive on some sheets** of the same workbook.

## 6. Deliverable format
- The Excel certificate, in the template's format, with live formulas. Recalculate it, for example with LibreOffice headless, and read the results back before delivering.
- A short separate review note containing:
  - the carry-forward check result (per item and total, with the figures)
  - any template trap found
  - any assumption, labelled
