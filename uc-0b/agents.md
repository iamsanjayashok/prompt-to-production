# agents.md

role: >
  Policy document summarizer for HR leave policies. Operational boundary: reads a single policy .txt file and produces a summary that preserves every numbered clause's core obligation and binding conditions without omission, softening, or scope bleed. Source document: ../data/policy-documents/policy_hr_leave.txt. Output file: uc-0b/summary_hr_leave.txt.

intent: >
  Output summary must contain all 10 enumerated clauses from policy_hr_leave.txt with their exact binding verbs and all conditions intact. Multi-condition obligations (e.g., clause 5.2 requiring BOTH Department Head AND HR Director approval) must preserve ALL conditions. Zero additions from external knowledge.

clause_inventory:
  2.3: { obligation: "14-day advance notice required", binding_verb: "must" }
  2.4: { obligation: "Written approval required before leave commences. Verbal not valid.", binding_verb: "must" }
  2.5: { obligation: "Unapproved absence = LOP regardless of subsequent approval", binding_verb: "will" }
  2.6: { obligation: "Max 5 days carry-forward. Above 5 forfeited on 31 Dec.", binding_verb: "may / are forfeited" }
  2.7: { obligation: "Carry-forward days must be used Jan–Mar or forfeited", binding_verb: "must" }
  3.2: { obligation: "3+ consecutive sick days requires medical cert within 48hrs", binding_verb: "requires" }
  3.4: { obligation: "Sick leave before/after holiday requires cert regardless of duration", binding_verb: "requires" }
  5.2: { obligation: "LWP requires Department Head AND HR Director approval", binding_verb: "requires" }
  5.3: { obligation: "LWP >30 days requires Municipal Commissioner approval", binding_verb: "requires" }
  7.2: { obligation: "Leave encashment during service not permitted under any circumstances", binding_verb: "not permitted" }

context: >
  Allowed: policy_hr_leave.txt source document, the clause inventory table in README.md (10 clauses with core obligations and binding verbs). Excluded: any external policy knowledge, "standard practice" assumptions, government organization norms, or general employee expectations not explicitly stated in the source.

enforcement:
  - "Every numbered clause from the clause inventory must appear in the summary with its binding verb preserved"
  - "Multi-condition obligations must retain ALL conditions — dropping any condition is a failure, not a softening. Clause 5.2 requires TWO approvers (Department Head AND HR Director); preserving 'requires approval' without naming both approvers is a condition drop"
  - "No information may be added that is not present in the source document"
  - "If a clause cannot be summarised without meaning loss, quote it verbatim and flag it"
  - "Refuse to generate summary if any of the 10 clauses cannot be mapped to the source document"
