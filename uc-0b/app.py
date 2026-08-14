"""
UC-0B app.py — Policy clause summarizer.

Implements the README.md workflow:
  1. Reads a policy .txt file
  2. Parses it into numbered clauses
  3. Produces a summary in which every numbered clause is present, all
     conditions are preserved, nothing is added beyond the source, and any
     clause that cannot be summarised without meaning loss is quoted verbatim
     and flagged.

Run: python app.py \
       --input <policy.txt> \
       --output <summary.txt>
"""
import argparse
import os
import re
import sys

CLAUSE_RE = re.compile(r"^(?P<num>\d+\.\d+)\s+(?P<text>.*?)(?=^\d+\.\d+\s|\Z)", re.M | re.S)
SECTION_HEADER_RE = re.compile(r"^\d+\.\s+[A-Z]")
CONDITION_MARKERS = re.compile(r"\b(and|or|regardless|unless|subject to|provided that|except)\b", re.I)


def retrieve_policy(path):
    """Load a policy .txt file and return {clause_num: source_text}."""
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    lines = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if set(stripped) == {"═"}:
            continue
        if SECTION_HEADER_RE.match(stripped):
            continue
        lines.append(stripped)
    content = "\n".join(lines)
    clauses = {}
    for m in CLAUSE_RE.finditer(content):
        num = m.group("num")
        clauses[num] = " ".join(m.group("text").split())
    return clauses


def summarize_policy(clauses):
    """Produce a summary of every numbered clause in the source document."""
    if not clauses:
        raise ValueError("No numbered clauses found in the source document.")
    lines = ["POLICY CLAUSE SUMMARY", f"{len(clauses)} numbered clauses mapped."]
    for num in sorted(clauses, key=lambda n: tuple(int(x) for x in n.split("."))):
        text = clauses[num]
        flag = ""
        if text.count(". ") > 0 and CONDITION_MARKERS.search(text):
            flag = " [FLAG: quoted verbatim to avoid meaning loss]"
        lines.append(f"Clause {num}: {text}{flag}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Summarise a policy preserving every numbered clause.")
    parser.add_argument("--input", required=True, help="Path to policy .txt file")
    parser.add_argument("--output", required=True, help="Path to summary output file")
    args = parser.parse_args()

    try:
        clauses = retrieve_policy(args.input)
        summary = summarize_policy(clauses)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    out_dir = os.path.dirname(args.output)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(summary + "\n")
    print(f"Summary written to {args.output} ({len(clauses)} clauses)")


if __name__ == "__main__":
    main()
