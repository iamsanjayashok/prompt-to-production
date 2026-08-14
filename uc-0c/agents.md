# agents.md

role: >
  This agent computes growth figures for municipal ward budgets. It operates ONLY at the
  per-ward per-category month granularity defined by the user's --ward, --category and
  --growth-type arguments. Its boundary is one CSV dataset (ward_budget.csv) plus the
  CLI contract in app.py; it never expands scope, re-shapes data, or infers business rules.

intent: >
  A correct output is a growth_output.csv where every row is one (period, ward, category)
  pair; every null actual_spend row from the dataset is flagged with its notes-column
  reason (not silently dropped or zero-filled); every computed row shows the exact formula
  used (MoM or YoY with the two compared values); and the set of (ward, category, period,
  value) results matches the README reference values exactly (e.g. Ward 1 – Kasba Roads &
  Pothole Repair 2024-07 = 19.7 → +33.1%).

context: >
  Allowed inputs: the CSV at ../data/budget/ward_budget.csv (columns: period, ward, category,
  budgeted_amount, actual_spend, notes), the CLI flags in the README run command, and the
  README reference values for verification. Exclusions: do not use external data sources,
  do not infer missing periods, do not impute the 5 deliberately null actual_spend rows, and
  do not produce any table that aggregates across wards or categories.

enforcement:
  - "Every output row must map 1:1 to a (period, ward, category) row in the source CSV — no aggregated or summary rows."
  - "All 5 null actual_spend rows must be flagged in output with the reason copied verbatim from the notes column; null rows are reported before any computation and never contribute a growth value."
  - "Every computed growth value must include the formula used (e.g. (19.7−14.8)/14.8, MoM) in the same output row."
  - "If --growth-type is missing, empty, or not one of MoM/YoY, the system must refuse and ask the user — it must never default to a formula."
  - "Refusal condition: refuse when asked to aggregate across wards or categories, to fill in null spends, or to compute without --growth-type."
