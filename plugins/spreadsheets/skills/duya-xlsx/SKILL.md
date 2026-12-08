---
name: xlsx
description: Create, inspect and revise spreadsheets, preserving data types, formulas and workbook conventions.
---

# Spreadsheet workflows

Determine the meaning of rows, keys, units and missing values before changing
the workbook. Preserve the source and clarify which cells are inputs,
calculated fields and presentation-only summaries.

- Read the first and last few rows of each relevant sheet. Estimate how many
  rows to expect. Check headers, identifier types, duplicates, date parsing
  and missing values before joins or transformations.
- Keep identifiers that have leading zeros as text. Preserve real dates and
  numeric values. For CSV/TSV input, verify delimiter and encoding before
  rewriting; do not infer zero for missing observations.
- Prefer formulas for checks the recipient should be able to rerun. Do not
  round underlying values merely for presentation. Verify key totals against
  a separately calculated result and sample formulas at range boundaries.
- Preserve sheet names, styles, filters and existing workbook conventions
  unless the brief requests changes. Use an available library to edit the
  file and reopen it to verify the result. If no recalculation engine is
  available, say whether formulas were structurally checked but not evaluated.
