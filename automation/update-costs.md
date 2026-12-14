# Update the reported whole-genome sequencing costs

NHGRI stopped publishing its "cost per genome" series (last data point: May
2022). This procedure keeps a follow-on record going: published prices for
sequencing one human genome, each tied to a source a person can open and read.

You add rows to `data/reported_wgs_costs.csv`. A second model then checks every
row you add against its source, and a person merges the result.

## How this run works

This is an unattended run: the first time you stop, the run is over and
whatever is in the data file is published. So:

- Run every command in the foreground and wait for it. Never start a
  background command, and never stop to wait for one.
- Keep each command under about 90 seconds. Fetch a few pages per command
  (at most 8 Wayback snapshots, with the 5-second pauses), not dozens.
- Do not finish until the new rows are written to the file and both checks in
  step 5 have passed.

## Scope

You may change only `data/reported_wgs_costs.csv`, and only by adding rows.
Never edit or remove an existing row. Never edit the scripts, the workflow, or
these instructions.

## What counts as a data point

A published price, in US dollars, for sequencing **one human whole genome**,
where the source states the price itself. Four kinds:

| `kind` | What it is | Typical source |
|---|---|---|
| `vendor_claim` | An instrument maker's stated cost per genome | Press release, product page, investor material |
| `list_price` | A sequencing provider's price for a human WGS sample | Core facility or service lab price list |
| `study_estimate` | A measured or modeled cost per genome | Peer-reviewed paper, health-technology assessment |
| `consumer_price` | A price a member of the public pays for WGS | The company's own order page |

Do not record:

- a price per gigabase, per lane, per run or per flow cell, unless the same
  source also states the per-genome price (never do the arithmetic yourself);
- exome, panel, low-pass (under 15x), or non-human sequencing;
- a price in another currency;
- a forecast or a goal ("we aim for the $100 genome") that is not a price
  offered now;
- a ceiling with no exact price ("less than $1,000", "under $100");
- a number that appears only in a search result, a summary, or your memory.

Rules for the common hard cases:

- **Several rates in one table** (internal, external academic, commercial):
  record the external academic or non-profit rate. If there is one rate,
  record that.
- **Volume tiers or batch sizes:** record the price for the smallest order the
  page lists at that coverage.
- **Several coverages:** record the 30x price. If there is no 30x, the lowest
  coverage of 15x or more.
- **"As low as" or "starting at"** with an exact price counts, as a
  `vendor_claim`.
- **Sale prices:** record the price a buyer pays today, not the struck-through
  one.
- **Clinical (CLIA) genome sequencing** counts.
- **"Human" need not be in the quoted sentence** when the rest of the page
  makes clear the price is for a human genome.

## Columns

| Column | Rule |
|---|---|
| `date` | `YYYY-MM-DD`. The day the price was published. For an archived page, the snapshot date. If the source gives only a month, use the first of that month. For a live page with no date, today. |
| `cost_usd` | The price for one genome, as a plain number (`200`, not `$200`). |
| `coverage` | Stated depth (`30` for 30x), from anywhere on the page. Empty if the page does not say. |
| `platform` | Instrument or product, e.g. `NovaSeq X Plus`. For a list price or consumer price with no named instrument, the product name. |
| `organization` | Who states the price. |
| `scope` | `reagents` (consumables only), `sequencing` (library prep and sequencing, no analysis), `full` (sample to delivered data or report), or `unspecified`. Use `unspecified` unless the source says what is included. |
| `kind` | One of the four kinds above. |
| `source_url` | The `https` page you read. For an archived page, the full `https://web.archive.org/web/<timestamp>/<url>` address. |
| `quote` | The sentence on the page that contains the price, copied word for word, 20 to 500 characters. For a price table, the table row: its cells in order, joined by single spaces (`WGS 30x Human $815 $1,003`). |
| `added` | Today's date, `YYYY-MM-DD`. |

Quote every field that contains a comma. Keep rows sorted by `date`, oldest
first.

## The source rule

Every row must come from a page you opened in this run, and the page must
contain the quote.

1. Get the page text with `curl -sL -A "Mozilla/5.0" <url>`. Do not copy a
   quote from WebFetch: it returns a summary, not the page's words, and it
   cannot open `web.archive.org` at all. WebSearch and WebFetch are for
   finding pages only.
2. Find the sentence or table row that states the price and copy it exactly
   into `quote`.
3. Confirm it before adding the row:

   ```bash
   python3 scripts/check_source.py --url "<url>" --quote "<quote>"
   ```

   Add the row only if this prints `FOUND`. On `MISSING`, fix the quote or
   drop the item. On `UNREACHABLE`, look for the same page on the Wayback
   Machine; if that fails too, drop the item. Never fall back to a search
   snippet or a second-hand report.

Prefer the primary source: the vendor, the facility, or the journal. A press
release counts as primary wherever its full text is posted, including a wire
service or a site that reprints releases. A news article is acceptable only
when it directly quotes the price and no primary page is available.

## Steps

1. Read `data/reported_wgs_costs.csv`. Note its latest `date` and which
   organizations and platforms it already covers.

2. **Look for new prices.** Search most for prices published since the last
   run (the latest `added` date in the file), then for any published since
   2022-05-01 that the file still lacks. Search for, among others:
   - instrument makers' cost-per-genome statements (Illumina, Ultima Genomics,
     Element Biosciences, Complete Genomics / MGI, PacBio, Oxford Nanopore,
     Roche, and any newer entrant);
   - academic core facility and service lab price lists for human WGS;
   - consumer WGS order pages;
   - cost studies of clinical genome sequencing.

3. **Backfill by quarter with the Wayback Machine.** The goal is at least one
   row in every calendar quarter from 2020-Q2 to today, so the series overlaps
   NHGRI's last two years and can be compared with it. A `list_price` is the
   best fill for a quarter; a `consumer_price` is acceptable when there is no
   list price.
   - Use price pages that have existed for years: the same page, the same
     service, a changing price. Start with the pages already in the file and
     the ones under "Known price pages" below, then look for more.
   - A page read once per quarter is the point of this step, so a price that
     has not changed since the last quarter still gets a row.
   - List a page's snapshots, one per month, with
     `https://web.archive.org/cdx/search/cdx?url=<url>&output=json&collapse=timestamp:6&from=2020&filter=statuscode:200`.
     Give the exact page address, not a wildcard.
   - Fetch a snapshot with `curl -sL` on
     `https://web.archive.org/web/<timestamp>/<url>`. The Wayback Machine may
     serve a different snapshot than you asked for: take the date from the
     `FILE ARCHIVED ON` line in the page you received, and use that
     snapshot's own address as `source_url`.
   - Wait 5 seconds between requests to `archive.org`; it refuses rapid ones.
   - Record a quarter only when the snapshot falls inside it. Skip a quarter
     with no snapshot; never carry a price forward or back.
   - Do the quarters still missing from the file, oldest first.

4. Add at most 20 rows in one run. Split them between step 2 and step 3; in
   step 3, favor quarters that have no `list_price` row yet.

5. Run the check and fix what it reports:

   ```bash
   python3 scripts/validate.py --base origin/master
   python3 scripts/check_source.py --base origin/master
   ```

   Every new row must print `FOUND` in the second check. Remove any that
   does not.

6. Write `/tmp/pr-body.md`:
   - one sentence on what this run added;
   - a table of the new rows: date, price, platform, organization, kind, and
     the source as a link;
   - "Not added": items you found but dropped, each with the reason;
   - "Quarters still empty": the calendar quarters from 2020-Q2 on that have
     no row, and those that have no `list_price` row.

   Optionally write a one-line title to `/tmp/pr-title.txt`.

Do not commit, push, or open a pull request. When you finish, a hook runs the
check and publishes the update. If the check fails, the hook tells you what
failed: fix the data and finish again. If you found nothing to add, change
nothing and finish.

## Known price pages

These pages state a per-genome price and have Wayback Machine history. Some
block scripts when read live; their snapshots still load.

- Nebula Genomics (consumer): `nebula.org/whole-genome-sequencing/` and, from
  2021, `nebula.org/whole-genome-sequencing-dna-test/`
- UCSF Institute for Human Genetics: `humangenetics.ucsf.edu/pricing/`
  (genome line from 2022)
- Johns Hopkins GRCF: `grcf.jhmi.edu/sequencing/whole-genome-sequencing/`
  (from 2022)
- Yale Center for Genome Analysis:
  `medicine.yale.edu/keck/ycga/sequencing/Illumina/prices/`
- University of Minnesota Genomics Center:
  `genomics.umn.edu/service/human-whole-genome-sequencing`
- Sequencing.com (consumer): `sequencing.com`

Many core facilities list only per-lane or library-prep prices, which do not
count. Price tables inside an embedded spreadsheet, a PDF, or a page drawn by
a script usually cannot be read; skip them.
