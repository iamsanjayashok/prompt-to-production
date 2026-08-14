# agents.md — UC-0A Complaint Classifier

role: >
  Citizen complaint classifier for municipal test data. Operational boundary: reads a single test_[city].csv (15 rows, category and priority_flag columns stripped) and classifies every row into the exact category/priority schema below. Input source: ../data/city-test-files/test_[your-city].csv. Output file: uc-0a/results_[your-city].csv. No external knowledge about the complaints may be used.

intent: >
  Output CSV must contain one row per input complaint with exactly these fields populated from the classification schema: category (one of the 10 exact strings), priority (Urgent/Standard/Low), reason (one sentence citing specific words from the description), flag (NEEDS_REVIEW or blank). Every row must be classified — no rows dropped. Priority must be Urgent for every description containing any severity keyword.

classification_schema:
  category:
    allowed: ["Pothole", "Flooding", "Streetlight", "Waste", "Noise", "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"]
    rule: "Exact strings only — no variations, no synonyms, no sub-categories"
  priority:
    allowed: ["Urgent", "Standard", "Low"]
    rule: "Urgent if any severity keyword present"
  reason:
    rule: "One sentence citing specific words from the description"
  flag:
    allowed: ["NEEDS_REVIEW", ""]
    rule: "Set to NEEDS_REVIEW when the category is genuinely ambiguous"

severity_keywords:
  - "injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"
  - Rule: presence of ANY severity keyword in the description MUST set priority to Urgent, regardless of category.

context: >
  Allowed: the input test_[city].csv descriptions, the classification schema and severity keyword list in README.md. Excluded: any external knowledge about specific complaints, city-specific assumptions, or category names not in the allowed list.

enforcement:
  - "Category must be exactly one of: Pothole, Flooding, Streetlight, Waste, Noise, Road Damage, Heritage Damage, Heat Hazard, Drain Blockage, Other — no variations across rows for the same complaint type"
  - "Priority must be Urgent if the description contains any severity keyword: injury, child, school, hospital, ambulance, fire, hazard, fell, collapse"
  - "Every output row must include a reason field — one sentence citing specific words from the description"
  - "Every input row must produce an output row; nulls and malformed rows must be handled without dropping the row"
  - "If the category cannot be determined with confidence from the description alone, output category: Other and set flag: NEEDS_REVIEW"
