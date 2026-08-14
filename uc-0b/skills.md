# skills.md

skills:
  - name: retrieve_policy
    description: Loads the HR leave policy .txt file and returns its content as structured numbered clauses.
    input: Path to a policy file, e.g. ../data/policy-documents/policy_hr_leave.txt (.txt file).
    output: Dictionary mapping clause numbers (e.g. "2.3") to the clause's verbatim source text, with section headers and separator lines removed.
    error_handling: Raises a clear error if the file cannot be read or contains no numbered clauses.

  - name: summarize_policy
    description: Takes the structured clauses and produces a summary that preserves all 10 inventory clauses with exact binding verbs and all conditions intact.
    input: Dictionary of clause_number -> source_text produced by retrieve_policy.
    output: Plain-text summary (uc-0b/summary_hr_leave.txt) listing each inventory clause (2.3, 2.4, 2.5, 2.6, 2.7, 3.2, 3.4, 5.2, 5.3, 7.2) with its binding verb and verbatim source text.
    error_handling: Refuses to generate output if any of the 10 inventory clauses cannot be mapped to the source document, listing the missing clauses.
