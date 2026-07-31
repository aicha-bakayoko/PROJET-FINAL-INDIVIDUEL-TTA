# Data dictionary & definitions

This project pulls four FAOSTAT bulk-download domains, matched to the
countries/products in `config/countries.yaml` / `config/products.yaml` by
**name**, not by hardcoded numeric FAOSTAT codes (see the comment at the top
of each config file for why - codes were never independently verifiable from
this session, names were, against the actual downloaded data).

## Domains

| Domain key | FAOSTAT code | Content | Bulk file |
|---|---|---|---|
| `production` | QCL | Production, area harvested, yield | `Production_Crops_Livestock_E_All_Data_(Normalized).zip` |
| `trade` | TCL | Import/export quantity & value | `Trade_CropsLivestock_E_All_Data_(Normalized).zip` |
| `prices` | PP | Producer prices | `Prices_E_All_Data_(Normalized).zip` |
| `emissions` | EI | Emissions intensities | `Environment_Emissions_intensities_E_All_Data_(Normalized).zip` |

Filenames are re-resolved at build time from FAOSTAT's own dataset index
(`https://bulks-faostat.fao.org/production/datasets_E.xml`) rather than
trusted as permanently fixed; the values above are what that index returned
at build time and are used as a fallback if the index is unreachable.

## Units (verified against live downloaded data, not documentation)

| Element | Unit | Notes |
|---|---|---|
| Production | t | |
| Area harvested | ha | |
| Yield | kg/ha (or hg/ha, both accepted) | |
| Import/export quantity | t | |
| Import/export value | 1000 USD | |
| Producer price (USD) | USD | The "/tonne" is only in the element *label*; the FAOSTAT `Unit` column is plain `USD`. This is **FAO's own USD conversion**, not an independently FX- or inflation-adjusted series - do not compare absolute price levels across countries without accounting for that. |
| Emissions intensity | kg CO2eq/kg | Crop-level coverage is sparse in FAOSTAT (in this project's scope, only rice has any rows) - absence for a product/country is a genuine data-coverage gap, not a zero. |

`etl/harmonize.py` checks every row's reported unit against this table and
flags mismatches (`unit_ok=False`) in `data/processed/data_quality_report.json`
rather than silently coercing or dropping them.

## Naming inconsistency found during development

FAOSTAT's main data CSVs and their own companion `*_ItemCodes.csv` sidecar
files disagree on punctuation for some items in the 2026-07 release: the
sidecar lists `"Cassava; fresh"` / `"Groundnuts; excluding shelled"` with
semicolons, while the actual data rows use `"Cassava, fresh"` /
`"Groundnuts, excluding shelled"` with commas. `config/products.yaml` matches
against the real data rows (commas), not the sidecar spelling.

Similarly, the bulk CSVs are **UTF-8** encoded (not Latin-1/ISO-8859-1, despite
the dataset index XML declaring `ISO-8859-1` for itself) - country names with
accents (e.g. "Côte d'Ivoire") only match correctly when read as UTF-8.

## Production-vs-trade definitions (`features/trade_balance.py`)

- `net_trade = imports - exports` — **positive means the country is a net
  IMPORTER** of that product that year; negative means net exporter.
- `apparent_consumption = production + imports - exports`
- `self_sufficiency_ratio (SSR) = production / apparent_consumption x 100`
- `import_dependency_ratio (IDR) = imports / apparent_consumption x 100`
- SSR/IDR are left as `NaN` (not zero, not an arbitrary value) whenever
  apparent consumption is not strictly positive.
- A missing Import/Export Quantity row (FAOSTAT omits a row rather than
  reporting an explicit zero) is treated as zero trade for these ratios, but
  `imports_reported`/`exports_reported` flags preserve the distinction between
  "reported zero" and "no data row" for anyone auditing the numbers.

## Forecast & scenario disclaimers

Both are fixed constants, not per-instance text, so they can never be
paraphrased away by an editor or by the LLM:

- Forecast (`analytics/forecasting/selector.py::DISCLAIMER_TEXT`): *"This is a
  statistical projection based on historical trends, not a certain outcome;
  actual results may differ due to weather, policy, market, or conflict shocks
  not captured in the model."*
- Scenario (`analytics/scenarios.py::SCENARIO_DISCLAIMER`): *"Hypothetical
  illustrative scenario, not a forecast or prediction of actual events."*

## Known coverage gaps (see `data/processed/data_quality_report.json` for the live figures)

- Emissions intensities: only rice has any matched rows among this project's
  8 configured products - a genuine FAOSTAT coverage limit, not a bug.
- Uganda has no Producer Price rows for the configured products/years -
  present in all other domains.

## Alert quality methodology

Anomaly/breakpoint detector precision and recall are measured against
**synthetic, fully-labeled injected shocks** (`scripts/validate_alerts.py`),
not against a curated list of "known" historical drought/conflict years -
asserting specific unverified real-world events as ground truth would itself
risk violating the citation guardrail this project otherwise enforces.
