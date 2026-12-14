// Data lives in two places, both served from GitHub Pages:
//   NHGRI cost series and SRA size: databio/everyday-genomics (script-updated)
//   reported prices since NHGRI stopped: this repo (AI-researched, each row sourced)
var EVERYDAY_GENOMICS_DATA = "https://dev.databio.org/everyday-genomics/data/"
var SEQCOSTS_DATA = "https://dev.databio.org/seqcosts/data/"

var seqcostsConfig = {
  "axis": {
    "titleFont": "Arial",
    "titleFontWeight": 400,
    "titleFontSize": 16,
    "titlePadding": 5,
    "labelFont": "Arial",
    "labelFontSize": 12,
    "grid": false
   },
  "legend": {"labelFont": "Arial", "titleFont": "Arial"},
  "header": {"labelFont": "Arial", "titleFont": "Arial"},
  "mark": {"font": "Arial"},
  "title": {
    "font": "Arial",
    "subtitleFont": "Arial",
    "fontWeight": 400,
    "fontSize": 20,
  },
}

var plotSequenceCosts = async (plotElement, width=500, height=300) => {
  var linePlot = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "config": seqcostsConfig,
    "title": "Cost to sequence a human genome",
    "width": width,
    "height": height,
    "layer": [
      {
        "data": {"url": EVERYDAY_GENOMICS_DATA + "sequencing_cost_per_genome.csv"},
        "transform": [{"calculate": "'NHGRI (ended 2022)'", "as": "series"}],
        "mark": "line",
        "encoding": {
          "x": {"field": "date", "type": "temporal", "axis": {"title": "Date", "labelAngle": -90}},
          "y": {"field": "value", "type": "quantitative", "scale": {"type": "log"},
                "axis": {"title": "Cost per genome ($)", "format": "~s"}},
          "color": {"field": "series", "type": "nominal", "title": null}
        }
      },
      {
        "data": {"url": SEQCOSTS_DATA + "reported_wgs_costs.csv"},
        "transform": [{"calculate": "'Reported price: ' + replace(datum.kind, '_', ' ')", "as": "series"}],
        "mark": {"type": "point", "filled": true, "size": 40, "opacity": 0.8},
        "encoding": {
          "x": {"field": "date", "type": "temporal"},
          "y": {"field": "cost_usd", "type": "quantitative"},
          "color": {"field": "series", "type": "nominal", "title": null},
          "href": {"field": "source_url"},
          "tooltip": [
            {"field": "date", "type": "temporal", "format": "%Y-%m-%d"},
            {"field": "cost_usd", "type": "quantitative", "title": "US dollars", "format": ","},
            {"field": "coverage"},
            {"field": "platform"},
            {"field": "organization"},
            {"field": "scope"},
            {"field": "kind"}
          ]
        }
      }
    ]
  }

  vegaEmbed('#'+plotElement, linePlot, {"renderer": "svg", "scaleFactor": 0.6})
}

var plotSRAStats = async (plotElement, width=800, height=300) => {
  var linePlot = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "data": {"url": EVERYDAY_GENOMICS_DATA + "sra_bytes.csv"},
    "config": seqcostsConfig,
    "title": "Sequence Read Archive growth",
    "mark": "line",
    "width": width,
    "height": height,
    "transform": [
      { 
        "calculate": "datum.value / 1000000000000",
        "as": "terabytes"
      }
    ],
    "encoding": {
      "y": {
        "field": "terabytes",
        "type": "quantitative",
        "scale": {"type": "log"},
        "axis": {
          "title": "Terabytes in SRA",
          "format": "~s"
        }
      },
      "x": {
        "field": "date",
        "type": "temporal",
        "axis": {
          "title": "Date",
          "labelAngle": -90 
        }
      }
    }
  }

  vegaEmbed('#'+plotElement, linePlot, {"renderer": "svg", "scaleFactor": 0.6})
}
