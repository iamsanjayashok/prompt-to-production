"""
UC-0A — Complaint Classifier

Implements the skills defined in uc-0a/skills.md:
  - classify_complaint: one complaint row -> category + priority + reason + flag
  - batch_classify:     reads test_[city].csv, applies classify_complaint per row,
                        writes results_[city].csv

Enforcement (agents.md):
  - Category is exactly one of the 10 allowed strings
  - Priority is Urgent if any severity keyword is present
  - Every row gets a reason citing specific words from the description
  - Genuinely ambiguous complaints get flag NEEDS_REVIEW
"""
import argparse
import csv
import re

ALLOWED_CATEGORIES = [
    "Pothole",
    "Flooding",
    "Streetlight",
    "Waste",
    "Noise",
    "Road Damage",
    "Heritage Damage",
    "Heat Hazard",
    "Drain Blockage",
    "Other",
]

SEVERITY_KEYWORDS = [
    r"\binjur",
    r"\bchild",
    r"\bschool",
    r"\bhospital",
    r"\bambulance",
    r"\bfire",
    r"\bhazard",
    r"\bfell\b",
    r"\bcollaps",
]

CATEGORY_PATTERNS = [
    ("Pothole", [r"pothole"]),
    ("Flooding", [r"flood(?:s|ed|ing)?", r"water ?logged", r"water ?logging", r"standing water"]),
    ("Streetlight", [r"street ?lights?", r"lights? out", r"light out", r"light (?:is )?not working", r"street ?lamp"]),
    ("Waste", [r"garbage", r"rubbish", r"trash", r"bins?", r"waste", r"dumped", r"dumping", r"dead animal", r"litter"]),
    ("Noise", [r"noise", r"music", r"loud", r"\bdj\b"]),
    ("Road Damage", [r"road surface", r"cracked", r"sinking", r"footpath", r"pavement", r"tiles", r"\broad\b", r"road damage"]),
    ("Heritage Damage", [r"heritage"]),
    ("Heat Hazard", [r"heat(?:wave)?", r"\bhot\b"]),
    ("Drain Blockage", [r"drain(?:age)?", r"sewage", r"clogged"]),
]

_compiled_severity = [(re.compile(p, re.IGNORECASE), p) for p in SEVERITY_KEYWORDS]
_compiled_categories = [
    (cat, [(re.compile(p, re.IGNORECASE), p) for p in pats]) for cat, pats in CATEGORY_PATTERNS
]


def _match_count(desc, patterns):
    hits = []
    for rx, raw in patterns:
        m = rx.search(desc)
        if m:
            hits.append(m.group(0))
    return hits


def classify_complaint(row: dict) -> dict:
    description = (row.get("description") or "").strip()
    desc_lower = description.lower()

    scores = []
    for cat, patterns in _compiled_categories:
        hits = _match_count(desc_lower, patterns)
        if hits:
            scores.append((len(hits), cat, hits[0]))

    if not scores:
        sample = (description[:60] + "...") if len(description) > 60 else description
        return {
            "complaint_id": row.get("complaint_id", ""),
            "category": "Other",
            "priority": _priority(description),
            "reason": f"No category matched confidently; description: \"{sample}\".",
            "flag": "NEEDS_REVIEW",
        }

    max_score = max(s[0] for s in scores)
    leaders = [s for s in scores if s[0] == max_score]

    if len(leaders) > 1:
        leader = leaders[0]
        other_names = [s[1] for s in leaders[1:]]
        return {
            "complaint_id": row.get("complaint_id", ""),
            "category": leader[1],
            "priority": _priority(description),
            "reason": (
                f"Description matches both {leader[1]} and {', '.join(other_names)} "
                f"(\"{leader[2]}\"); needs review."
            ),
            "flag": "NEEDS_REVIEW",
        }

    _, cat, kw = leaders[0]
    return {
        "complaint_id": row.get("complaint_id", ""),
        "category": cat,
        "priority": _priority(description),
        "reason": f"Matched \"{kw}\" in description for category {cat}.",
        "flag": "",
    }


def _priority(description):
    desc_lower = description.lower()
    for rx, raw in _compiled_severity:
        m = rx.search(desc_lower)
        if m:
            return "Urgent"
    return "Standard"


def _read_rows(input_path):
    encodings = ["utf-8-sig", "cp1252", "latin-1"]
    for enc in encodings:
        try:
            with open(input_path, encoding=enc, newline="") as fh:
                return list(csv.DictReader(fh)), enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"Could not decode input file: {input_path}")


def batch_classify(input_path: str, output_path: str):
    rows, _ = _read_rows(input_path)
    if not rows:
        raise ValueError(f"No data rows found in {input_path}")

    output_rows = []
    for row in rows:
        try:
            result = classify_complaint(row)
        except Exception as exc:
            result = {
                "complaint_id": row.get("complaint_id", ""),
                "category": "Other",
                "priority": "Standard",
                "reason": f"Classification failed: {exc}",
                "flag": "NEEDS_REVIEW",
            }
        merged = dict(row)
        merged.update(result)
        output_rows.append(merged)

    fieldnames = list(rows[0].keys()) + ["category", "priority", "reason", "flag"]
    with open(output_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)
    print(f"Classified {len(output_rows)} complaints -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input", required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
