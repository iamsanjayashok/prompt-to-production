# skills.md — UC-0A Complaint Classifier

skills:
  - name: classify_complaint
    description: Classifies one citizen complaint row into category + priority + reason + flag per the schema.
    input: One complaint row as a dict of the test_[city].csv columns (complaint_id, description, location, etc.).
    output: Dict with keys complaint_id, category (one of the 10 exact strings), priority (Urgent/Standard/Low), reason (one sentence citing description words), flag (NEEDS_REVIEW or blank).
    error_handling: Never returns a category outside the allowed list; sets priority Urgent if any severity keyword is present; sets flag NEEDS_REVIEW when the category is genuinely ambiguous.

  - name: batch_classify
    description: Reads an input test_[city].csv, applies classify_complaint to every row, and writes the results CSV.
    input: Path to input CSV (../data/city-test-files/test_[your-city].csv) and output path (results_[your-city].csv).
    output: results_[your-city].csv with one output row per input row (category, priority, reason, flag populated).
    error_handling: Handles null/malformed rows without dropping them, flags ambiguous rows, and still produces output even if some rows fail.
