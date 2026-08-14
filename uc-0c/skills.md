# skills.md

skills:
  - name: load_dataset
    description: Reads the ward_budget.csv, validates its schema, and reports the dataset state before any computation.
    input: A path to the CSV file (default ../data/budget/ward_budget.csv).
    output: A DataFrame with validated columns period, ward, category, budgeted_amount, actual_spend, notes; a report listing the null-count and the exact (period, ward, category) rows whose actual_spend is null.
    error_handling: If the file is missing or a column is absent/wrong-typed, raise an error with the file path and expected schema. If any row has an unexpected value type (e.g. non-numeric actual_spend that is not blank), treat it as data corruption and refuse to proceed.

  - name: compute_growth
    description: Computes a per-period growth table for exactly one ward and one category using an explicitly requested growth type, showing the formula per row.
    input: ward (string), category (string), growth_type (one of MoM or YoY), and the validated dataset from load_dataset.
    output: A per-period table with one row per (period, ward, category): the actual_spend value, the compared value (previous month for MoM, same month last year for YoY), the exact formula string (e.g. (19.7−14.8)/14.8), and the computed growth result.
    error_handling: Refuse without guessing when growth_type is missing, empty, or not one of MoM/YoY — ask the user which formula to use. Rows with null actual_spend are flagged with the verbatim notes reason and are never used as either the numerator or the base of a growth calculation.
