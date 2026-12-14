# Review a reported-cost update

This is the second layer of the scheduled cost update. Another model followed
`automation/update-costs.md`, added rows to `data/reported_wgs_costs.csv`, and
opened a pull request. Check every added row against its source yourself and
keep only the rows you can confirm. Be strict: a wrong price in this file gets
shown in lectures and papers, while a missed price is found again next quarter.

This is an unattended run: the first time you stop, the run is over and your
review is posted. Run every command in the foreground and wait for it; never
start a background command or stop to wait for one. If the source check would
take more than about 90 seconds, run it on a few rows at a time with `--url`
and `--quote`.

## Steps

1. Read `automation/update-costs.md` for the rules. See what was added:

   ```bash
   git diff origin/$PR_BASE -- data/reported_wgs_costs.csv
   ```

   Only added lines are allowed. If an existing row was changed or removed,
   restore it from `origin/$PR_BASE`.

2. Run the source check on the added rows:

   ```bash
   python3 scripts/check_source.py --base origin/$PR_BASE
   ```

   A row that prints `MISSING` or `WRONG DATE` fails. For `UNREACHABLE`, try
   the page yourself with `curl -sL -A "Mozilla/5.0"`; if you still cannot
   read it, the row fails.

3. For each remaining row, read the page text yourself with
   `curl -sL -A "Mozilla/5.0" <source_url>` (not WebFetch, which returns a
   summary and cannot open `web.archive.org`) and confirm all of these:
   - **The quote is on the page**, word for word apart from spacing. A table
     row is quoted as its cells joined by single spaces.
   - **The quote states `cost_usd`** as a price in US dollars.
   - **It is for one human whole genome**, not per gigabase, per run, an
     exome, a panel, or another species, and not a forecast, a goal, or a
     ceiling ("under $100"). The word "human" may come from the rest of the
     page.
   - **It is the right number from the page**: the external academic rate
     when a table gives several rates, the smallest order when there are
     volume tiers, the 30x price when there are several coverages, and the
     price paid today when there is a sale.
   - **`coverage`, `platform`, `organization`** match what the page says;
     `coverage` is empty when the page gives no depth.
   - **`scope`** is supported by the page, or is `unspecified`.
   - **`date`** is the page's publication date; for a `web.archive.org`
     address, the date in the snapshot timestamp; for a live page with no
     date, the day the row was added.
   - **`kind`** fits the source.

4. Fix what fails:
   - If a field is wrong but the page clearly gives the right value, correct
     that field.
   - If the page will not load, the quote is not there, or the price is not a
     per-genome price, delete the row.
   - Do not add rows the pull request did not propose.

5. Write `/tmp/review.md`: one summary sentence, then a table with each added
   row (date, price, platform, organization), keep / corrected / removed, and
   the reason.

When you finish, a hook re-runs `python3 scripts/validate.py --base
origin/$PR_BASE`, commits your changes, and posts your review on the pull
request. A person then merges it. If no row is left, the hook closes the pull
request. Never commit, push, comment on, merge, or close the pull request
yourself.
