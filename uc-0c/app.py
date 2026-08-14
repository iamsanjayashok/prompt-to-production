"""UC-0C app.py — per-ward per-category budget growth calculator.

Implements the load_dataset and compute_growth skills from skills.md within
the boundary and refusal rules of agents.md: one ward + one category at a
time, every null actual_spend row flagged with its notes-column reason before
any computation, the exact formula shown on every computed row, and refusal
(never a default guess) when --growth-type is missing or invalid.
"""
import argparse
import csv
import os
import sys

EXPECTED_COLUMNS = ["period", "ward", "category", "budgeted_amount", "actual_spend", "notes"]
GROWTH_TYPES = ("MoM", "YoY")


def load_dataset(path):
    """Read and validate the CSV. Returns (rows, null_report).

    rows: list of dicts, one per (period, ward, category) source row.
    null_report: list of (period, ward, category, notes) for every row whose
    actual_spend is blank — reported before any computation.
    """
    if not os.path.exists(path):
        raise SystemExit(f"error: input file not found: {path}")
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or list(reader.fieldnames) != EXPECTED_COLUMNS:
            raise SystemExit(
                f"error: expected columns {EXPECTED_COLUMNS} but got {reader.fieldnames}"
            )
        rows = list(reader)
    null_report = []
    for r in rows:
        if r["actual_spend"].strip() == "":
            null_report.append((r["period"], r["ward"], r["category"], r["notes"]))
        else:
            try:
                float(r["actual_spend"])
            except ValueError:
                raise SystemExit(
                    f"error: non-numeric actual_spend {r['actual_spend']!r} on row "
                    f"period={r['period']}, ward={r['ward']}, category={r['category']} "
                    "— refusing to proceed on corrupt data"
                )
    return rows, null_report


def _format_value(value):
    return "NULL" if value is None else round(value, 1)


def compute_growth(rows, ward, category, growth_type):
    """Per-period growth table for exactly one ward and one category.

    MoM compares to the previous month in the same series; YoY compares to
    the same month of the previous year. Rows are never inferred: a missing
    base yields a 'no_base' flag, never a guessed number.
    """
    series = [r for r in rows if r["ward"] == ward and r["category"] == category]
    if not series:
        raise SystemExit(f"error: no rows found for ward={ward!r} category={category!r}")
    series.sort(key=lambda r: r["period"])

    def _base_for(idx, current, out_row):
        if growth_type == "MoM":
            if idx == 0:
                return
            prev = series[idx - 1]
            if prev["actual_spend"].strip() == "":
                return
            out_row["compared_period"] = prev["period"]
            out_row["compared_value"] = round(float(prev["actual_spend"]), 1)
            return float(prev["actual_spend"])
        if growth_type == "YoY":
            year, month = current["period"].split("-")
            base_period = f"{int(year) - 1:04d}-{month}"
            for prev in series:
                if prev["period"] == base_period and prev["actual_spend"].strip() != "":
                    out_row["compared_period"] = base_period
                    out_row["compared_value"] = round(float(prev["actual_spend"]), 1)
                    return float(prev["actual_spend"])

    table = []
    for idx, r in enumerate(series):
        value = None if r["actual_spend"].strip() == "" else float(r["actual_spend"])
        row = {
            "period": r["period"],
            "ward": r["ward"],
            "category": r["category"],
            "actual_spend": _format_value(value),
            "growth_type": growth_type,
            "compared_period": "",
            "compared_value": "",
            "formula": "",
            "growth_value": "",
            "null_reason": r["notes"] if value is None else "",
            "status": "",
        }
        if value is None:
            row["status"] = "null_flagged"
            table.append(row)
            continue
        base = _base_for(idx, r, row)
        if base is None:
            row["status"] = "no_base"
            table.append(row)
            continue
        growth = (value - base) / base
        row["formula"] = f"({value:.1f}-{base:.1f})/{base:.1f}"
        row["growth_value"] = f"{growth * 100:+.1f}%"
        row["status"] = "computed"
        table.append(row)
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--input", default="../data/budget/ward_budget.csv")
    parser.add_argument("--ward", required=True)
    parser.add_argument("--category", required=True)
    parser.add_argument("--growth-type")
    parser.add_argument("--output", default="growth_output.csv")
    args = parser.parse_args(argv)

    if not args.growth_type or args.growth_type not in GROWTH_TYPES:
        print(
            f"Refusing: --growth-type must be one of MoM or YoY, got {args.growth_type!r}. "
            "Which formula should I use?",
            file=sys.stderr,
        )
        return 2

    rows, null_report = load_dataset(args.input)

    print(f"Dataset: {len(rows)} rows, {len(null_report)} null actual_spend row(s).")
    if null_report:
        print("Null rows — flagged before any computation (reason from notes column):")
        for period, ward, category, note in null_report:
            print(f"  {period} | {ward} | {category} | {note}")
        print()

    table = compute_growth(rows, args.ward, args.category, args.growth_type)

    fields = ["period", "ward", "category", "actual_spend", "growth_type",
              "compared_period", "compared_value", "formula", "growth_value",
              "null_reason", "status"]
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(table)
    print(f"Wrote {len(table)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
