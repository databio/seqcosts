#!/usr/bin/env python3
"""Open each row's source page and look for its quote.

    python3 scripts/check_source.py                      # every row
    python3 scripts/check_source.py --base origin/master # only rows not on the base branch
    python3 scripts/check_source.py --url URL --quote "text"   # one page, before adding a row

For each row it prints one of:
  FOUND        the quote is on the page (spacing and quote marks ignored)
  MISSING      the page loaded but the quote is not there
  WRONG DATE   a web.archive.org page was served from a different snapshot day
               than the row's date
  UNREACHABLE  the page could not be loaded from here

Exits 1 unless every row checked is FOUND. This is a tool for the update and
review procedures, not part of validate.py: a site that blocks scripts makes a
good row UNREACHABLE.
"""
import argparse
import csv
import html
import io
import re
import subprocess
import sys
import time
import urllib.request

PATH = "data/reported_wgs_costs.csv"
UA = "Mozilla/5.0 (X11; Linux x86_64) seqcosts-source-check (github.com/databio/seqcosts)"


def squash(text):
    """Lowercase, straighten quote marks and dashes, drop all whitespace."""
    text = html.unescape(text)
    for a, b in (("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"'),
                 ("–", "-"), ("—", "-"), (" ", " ")):
        text = text.replace(a, b)
    return re.sub(r"\s+", "", text).lower()


def page_text(url):
    """(final_url, visible text) or raises."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        final = r.geturl()
        raw = r.read().decode("utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    return final, re.sub(r"<[^>]+>", " ", raw)


def check(url, quote, row_date=None):
    for attempt in range(3):
        try:
            final, text = page_text(url)
            break
        except Exception as e:  # blocked, timed out, rate-limited
            err = e
            time.sleep(5 * (attempt + 1))
    else:
        return f"UNREACHABLE ({err})"
    if "web.archive.org" in url and row_date:
        m = re.search(r"/web/(\d{4})(\d{2})(\d{2})", final)
        if m and "-".join(m.groups()) != row_date:
            return f"WRONG DATE (snapshot served is {'-'.join(m.groups())})"
    return "FOUND" if squash(quote) in squash(text) else "MISSING"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", help="check only rows that are not on this git ref")
    p.add_argument("--url")
    p.add_argument("--quote")
    a = p.parse_args()

    if a.url:
        result = check(a.url, a.quote or "")
        print(result)
        sys.exit(0 if result == "FOUND" else 1)

    rows = list(csv.DictReader(open(PATH, newline="")))
    if a.base:
        old = subprocess.run(["git", "show", f"{a.base}:{PATH}"], capture_output=True, text=True)
        if old.returncode == 0:
            known = {tuple(r.values()) for r in csv.DictReader(io.StringIO(old.stdout))}
            rows = [r for r in rows if tuple(r.values()) not in known]

    bad = 0
    for r in rows:
        result = check(r["source_url"], r["quote"], r["date"])
        bad += result != "FOUND"
        print(f"{result:12} {r['date']} {r['cost_usd']:>8} {r['organization']}")
        if "web.archive.org" in r["source_url"]:
            time.sleep(4)  # archive.org refuses rapid requests
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
