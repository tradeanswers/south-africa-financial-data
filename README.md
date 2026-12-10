# South African Financial, Tax and Market Reference Data

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24361561.svg)](https://doi.org/10.5281/zenodo.24361561)
[![Licence: CC BY 4.0](https://img.shields.io/badge/licence-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
![Datasets](https://img.shields.io/badge/datasets-76-0E9F6E.svg)
![Tables](https://img.shields.io/badge/tables-249-0E9F6E.svg)
![Figures checked](https://img.shields.io/badge/latest%20check-2026--12--09-1A56DB.svg)

Reference tables on South African tax, exchange control, interest rates, inflation, the rand, the JSE, payments and financial regulation, compiled by [TradeAnswers](https://www.tradeanswers.co.za) from official sources such as SARS, the South African Reserve Bank, the FSCA, National Treasury, Statistics South Africa and the JSE.

Every table links to the TradeAnswers page that explains it, names its sources and shows the date its figures were last checked. This repository is rebuilt automatically from the [TradeAnswers Open Data API](https://www.tradeanswers.co.za/open-data-api.html), so it carries the same figures as the site.

- **76 datasets, 249 tables**, as CSV (`data/`) and JSON (`json/`)
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), commercial use included, with attribution
- **Also on:** [Zenodo](https://doi.org/10.5281/zenodo.24361561) (versioned, with DOI) and [Kaggle](https://www.kaggle.com/datasets/tradeanswers/south-african-financial-and-tax-reference-data)
- **Full list of tables:** [CATALOG.md](CATALOG.md) · **What changed:** [CHANGELOG.md](CHANGELOG.md)

## Most used tables

| Data | File | Figures checked | Explained on |
|---|---|---|---|
| Repo and prime rate decisions | [`sarb-repo-rate-history__recent-decisions.csv`](data/economy-and-rates/sarb-repo-rate-history__recent-decisions.csv) | 2026-11-19 | [page](https://www.tradeanswers.co.za/sarb-repo-rate-history.html) |
| Headline CPI, latest months | [`south-african-inflation-cpi-history__recent-headline-cpi.csv`](data/economy-and-rates/south-african-inflation-cpi-history__recent-headline-cpi.csv) | 2026-11-19 | [page](https://www.tradeanswers.co.za/south-african-inflation-cpi-history.html) |
| Income tax brackets | [`sars-income-tax-tables__2026-27-brackets-1-march-2026-to-28-february-2027.csv`](data/tax/sars-income-tax-tables__2026-27-brackets-1-march-2026-to-28-february-2027.csv) | 2026-11-19 | [page](https://www.tradeanswers.co.za/sars-income-tax-tables.html) |
| Rand exchange rates at each year end | [`rand-exchange-rate-history__year-end-rates.csv`](data/economy-and-rates/rand-exchange-rate-history__year-end-rates.csv) | 2026-11-19 | [page](https://www.tradeanswers.co.za/rand-exchange-rate-history.html) |
| Real GDP growth by year | [`south-african-gdp-growth-history__real-gdp-growth-by-year.csv`](data/economy-and-rates/south-african-gdp-growth-history__real-gdp-growth-by-year.csv) | 2026-12-02 | [page](https://www.tradeanswers.co.za/south-african-gdp-growth-history.html) |
| Sovereign credit ratings | [`south-african-credit-ratings-history__foreign-currency-ratings-over-time.csv`](data/economy-and-rates/south-african-credit-ratings-history__foreign-currency-ratings-over-time.csv) | 2026-11-29 | [page](https://www.tradeanswers.co.za/south-african-credit-ratings-history.html) |
| What the petrol price is made of | [`south-african-fuel-price-levies__what-the-pump-price-is-made-of-95-petrol-inland.csv`](data/economy-and-rates/south-african-fuel-price-levies__what-the-pump-price-is-made-of-95-petrol-inland.csv) | 2026-12-02 | [page](https://www.tradeanswers.co.za/south-african-fuel-price-levies.html) |
| Tax-free savings account limits | [`tax-free-savings-account-limits__the-limits.csv`](data/tax/tax-free-savings-account-limits__the-limits.csv) | 2026-11-19 | [page](https://www.tradeanswers.co.za/tax-free-savings-account-limits.html) |

## Quick start

Each CSV has one header row and is UTF-8 encoded. Read any file straight from GitHub:

**Python (pandas)**
```python
import pandas as pd
url = "https://raw.githubusercontent.com/tradeanswers/south-africa-financial-data/main/data/economy-and-rates/sarb-repo-rate-history__recent-decisions.csv"
df = pd.read_csv(url)
```

**R**
```r
df <- read.csv("https://raw.githubusercontent.com/tradeanswers/south-africa-financial-data/main/data/economy-and-rates/sarb-repo-rate-history__recent-decisions.csv", encoding = "UTF-8")
```

**JavaScript (Open Data API, CORS enabled)**
```js
const res = await fetch("https://www.tradeanswers.co.za/api/v1/sarb-repo-rate-history.json");
const data = await res.json();
console.log(data.figures_current_at, data.tables[0].rows);
```

**Excel or Google Sheets:** Data, From Web (Excel) or `=IMPORTDATA("https://raw.githubusercontent.com/tradeanswers/south-africa-financial-data/main/data/economy-and-rates/sarb-repo-rate-history__recent-decisions.csv")` (Google Sheets).

**Everything at once:** clone the repository, or download the ZIP from the latest [release](https://github.com/tradeanswers/south-africa-financial-data/releases).

## Open Data API

The same data, as JSON, with no key and no sign-up:

- Index of every dataset: `https://www.tradeanswers.co.za/api/v1/index.json`
- One dataset: `https://www.tradeanswers.co.za/api/v1/<dataset>.json`, for example `https://www.tradeanswers.co.za/api/v1/sarb-repo-rate-history.json`

Each response carries the title, description, source page, the date the figures were checked, the licence and the tables. Documentation: [https://www.tradeanswers.co.za/open-data-api.html](https://www.tradeanswers.co.za/open-data-api.html).

## Topics

| Topic | Datasets | Tables |
|---|---|---|
| [Tax](CATALOG.md#tax) | 22 | 75 |
| [Regulation](CATALOG.md#regulation) | 15 | 50 |
| [Economy and rates](CATALOG.md#economy-and-rates) | 12 | 48 |
| [JSE](CATALOG.md#jse) | 11 | 33 |
| [Banking and payments](CATALOG.md#banking-and-payments) | 10 | 30 |
| [Markets and studies](CATALOG.md#markets-and-studies) | 4 | 11 |
| [Other](CATALOG.md#other) | 2 | 2 |

## How to cite

TradeAnswers (2026). *South African Financial, Tax and Market Reference Data* (Version 1.1). Zenodo. https://doi.org/10.5281/zenodo.24361561

When you use a single table, please also link to its source page, listed in [CATALOG.md](CATALOG.md). GitHub's "Cite this repository" button gives the same reference in APA and BibTeX.

## Freshness and corrections

Figures are checked against their official sources and updated on the site when they change: SARB rate decisions, monthly CPI and fuel prices, quarterly GDP, the annual Budget and so on. A scheduled job then rebuilds this repository, and [CHANGELOG.md](CHANGELOG.md) lists every update. Found a figure that looks wrong? [Report it](https://github.com/tradeanswers/south-africa-financial-data/issues/new?template=data-error.yml).

## Important

These tables are for education and reference. Rates, thresholds and fees change: check the date beside each table and the official source on the linked page before relying on a figure. Nothing here is financial, tax or legal advice.
