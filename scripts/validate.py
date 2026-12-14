#!/usr/bin/env python3
"""Check data/reported_wgs_costs.csv.

    python3 scripts/validate.py                    # check the file
    python3 scripts/validate.py --base origin/master   # also: rows on the base branch are untouched

The scheduled update may only add rows. Fixing or removing an existing row is a
separate change made by a person.
"""
import argparse
import csv
import io
import re
import subprocess
import sys
from datetime import date

PATH = "data/reported_wgs_costs.csv"
FIELDS = ["date", "cost_usd", "coverage", "platform", "organization", "scope",
          "kind", "source_url", "quote", "added"]
SCOPES = {"reagents", "sequencing", "full", "unspecified"}
KINDS = {"vendor_claim", "list_price", "study_estimate", "consumer_price"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_date(s):
    if not DATE.match(s):
        return None
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def number_in_quote(cost, quote):
    """The quote must state the cost itself, e.g. 200 -> "$200" or "$200.00",
    1000 -> "1,000"."""
    n = float(cost)
    forms = {f"{n:,.2f}", f"{n:.2f}"}
    if n == int(n):
        forms |= {f"{n:,.0f}", f"{n:.0f}"}
    else:
        forms.add(f"{n:g}")
    return any(re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d]|[.,]\d)", quote) for f in forms)


def check(rows):
    errors = []
    seen = set()
    prev = None
    for i, r in enumerate(rows, start=2):
        def err(msg):
            errors.append(f"line {i}: {msg}")
        d = parse_date(r["date"])
        if not d or not date(2001, 1, 1) <= d <= date.today():
            err(f"date {r['date']!r} must be YYYY-MM-DD, not in the future")
        elif prev and d < prev:
            err("rows must be sorted by date, oldest first")
        prev = d or prev
        try:
            cost = float(r["cost_usd"])
            if not 1 <= cost <= 100000:
                err(f"cost_usd {cost} is outside 1 to 100000")
            elif not number_in_quote(cost, r["quote"]):
                err(f"quote does not contain the cost {r['cost_usd']}")
        except ValueError:
            err(f"cost_usd {r['cost_usd']!r} is not a number")
        if r["coverage"]:
            try:
                if not 1 <= float(r["coverage"]) <= 200:
                    err("coverage must be between 1 and 200, or empty")
            except ValueError:
                err(f"coverage {r['coverage']!r} is not a number")
        for f in ("platform", "organization"):
            if not r[f].strip():
                err(f"{f} is empty")
        if r["scope"] not in SCOPES:
            err(f"scope {r['scope']!r} must be one of {sorted(SCOPES)}")
        if r["kind"] not in KINDS:
            err(f"kind {r['kind']!r} must be one of {sorted(KINDS)}")
        if not re.match(r"^https://\S+$", r["source_url"]):
            err("source_url must be an https URL")
        if not 20 <= len(r["quote"]) <= 500:
            err("quote must be 20 to 500 characters")
        if "\n" in r["quote"]:
            err("quote must be on one line")
        if not parse_date(r["added"]):
            err("added must be YYYY-MM-DD")
        key = (r["source_url"], r["platform"], r["cost_usd"])
        if key in seen:
            err("duplicate of an earlier row (same source_url, platform, cost_usd)")
        seen.add(key)
    return errors


def read(text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != FIELDS:
        sys.exit(f"{PATH}: header must be exactly {','.join(FIELDS)}")
    rows = list(reader)
    for i, r in enumerate(rows, start=2):
        if None in r or None in r.values():
            sys.exit(f"{PATH} line {i}: wrong number of columns")
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", help="git ref whose rows must all still be present, unchanged")
    args = p.parse_args()

    rows = read(open(PATH, newline="").read())
    errors = check(rows)

    if args.base:
        old = subprocess.run(["git", "show", f"{args.base}:{PATH}"],
                             capture_output=True, text=True)
        if old.returncode == 0:
            now = {tuple(r.values()) for r in rows}
            for r in read(old.stdout):
                if tuple(r.values()) not in now:
                    errors.append(f"existing row changed or removed: {r['date']} "
                                  f"{r['platform']} {r['cost_usd']}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    print(f"{PATH}: {len(rows)} rows OK")


if __name__ == "__main__":
    main()
