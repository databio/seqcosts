# SeqCosts

This [GitHub repository](https://github.com/databio/seqcosts) provides data and visualizations of the cost of sequencing a human genome over time, and of the growth of the Sequence Read Archive. You can see the plots at [dev.databio.org/seqcosts](https://dev.databio.org/seqcosts/).

## Motivation

I like to use these plots showing the rapid decrease in sequencing costs in lectures and presentations, or the rapid growth of available sequences, but it was a challenge to keep the plots up-to-date. The plots and data here update themselves, so you can just embed them.

## Data sources

The plots draw on three data files:

- **NHGRI cost per genome**: the classic series from [NHGRI DNA sequencing costs](https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data). NHGRI stopped adding data in May 2022. A script in [databio/everyday-genomics](https://github.com/databio/everyday-genomics) pulls it each month, in case NHGRI starts again.
- **Reported prices**: published prices for sequencing one human genome, which continue the record after NHGRI stopped. These live in this repository, in [data/reported_wgs_costs.csv](data/reported_wgs_costs.csv).
- **SRA size**: the total bytes stored in the [Sequence Read Archive](https://www.ncbi.nlm.nih.gov/sra/docs/sragrowth/), also pulled by a script in everyday-genomics.

The reported prices are not the same kind of number as the NHGRI series. NHGRI measured what its own sequencing centers actually spent. A reported price is what a vendor, a sequencing facility or a study *says* a genome costs, so vendor claims in particular run lower than real costs. The plot shows the two as separate series for that reason.

## Using the data

You can get the raw CSV data at these URLs:

- Reported prices: [https://dev.databio.org/seqcosts/data/reported_wgs_costs.csv](https://dev.databio.org/seqcosts/data/reported_wgs_costs.csv)
- NHGRI cost per genome: [https://dev.databio.org/everyday-genomics/data/sequencing_cost_per_genome.csv](https://dev.databio.org/everyday-genomics/data/sequencing_cost_per_genome.csv)
- NHGRI cost per megabase: [https://dev.databio.org/everyday-genomics/data/sequencing_cost_per_mb.csv](https://dev.databio.org/everyday-genomics/data/sequencing_cost_per_mb.csv)
- SRA bytes: [https://dev.databio.org/everyday-genomics/data/sra_bytes.csv](https://dev.databio.org/everyday-genomics/data/sra_bytes.csv)

Each row of the reported prices file is one published price, with these columns:

- `date`: the day the price was published, or the snapshot date for an archived page.
- `cost_usd`: the price for one genome, in US dollars.
- `coverage`: the sequencing depth the source states, such as `30` for 30x.
- `platform` and `organization`: the instrument or product, and who states the price.
- `scope`: what the price includes. It is `reagents` (consumables only), `sequencing` (library prep and sequencing), `full` (sample to delivered data) or `unspecified`.
- `kind`: `vendor_claim`, `list_price`, `study_estimate` or `consumer_price`.
- `source_url` and `quote`: the page the price comes from, and the sentence on that page that states it.
- `added`: the day the row was added.

## Viewing the plots

You can view full-page vega-lite visualizations at these URLs:

- Costs: [https://dev.databio.org/seqcosts/cost.html](https://dev.databio.org/seqcosts/cost.html)
- SRA data: [https://dev.databio.org/seqcosts/sra.html](https://dev.databio.org/seqcosts/sra.html)

## Embedding a plot

If you want to use a plot in a presentation or web page, you have two options.

### Use javascript directly

You can look at how I embedded it in the html pages above and do something similar. First load the scripts inside `<head>`, then add a holding `<div>` and call the plot function on it, like this:

```html
<script src="https://dev.databio.org/seqcosts/plot.js"></script>
<script src="https://cdn.jsdelivr.net/npm/vega@5.20.2"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@5.1.1"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@6.18.2"></script>

<div id="vis"></div>
<script>
  plotSequenceCosts('vis')   // or plotSRAStats('vis')
</script>
```

### Use an iframe

You can embed the HTML page using an `<iframe>` like this:

```html
<iframe src="https://dev.databio.org/seqcosts/sra.html" width="950" height="550"></iframe>
<a style="font-size:0.6em" href="https://dev.databio.org/seqcosts">dev.databio.org/seqcosts</a>
```

## How the reported prices are updated

Four times a year, a GitHub Action ([scheduled-cost-update.yml](.github/workflows/scheduled-cost-update.yml)) asks an AI model to search for newly published prices and to fill empty quarters from the Wayback Machine. It follows the written procedure in [automation/update-costs.md](automation/update-costs.md). Every row has to quote the sentence on the source page that states the price.

A second model then opens each new source and removes any row it cannot confirm, following [automation/review-costs.md](automation/review-costs.md). The result arrives as a pull request, and nothing is added until a person merges it.

You can check the data file yourself. The first command checks the format of every row, and the second opens each source page and looks for its quote:

```console
python3 scripts/validate.py
python3 scripts/check_source.py
```

If you know of a published price that is missing, you can just add a row to `data/reported_wgs_costs.csv` via pull request.
