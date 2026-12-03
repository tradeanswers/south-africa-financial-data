"""Prepare the Kaggle upload folder from this repository.

Usage: python3 scripts/kaggle_prepare.py [output_dir]      (default: kaggle_upload)

Writes every CSV into one flat folder (file names are already unique) and a
dataset-metadata.json with the title, subtitle, description, licence, keywords
and a description for every file and column, which is what Kaggle's usability
score looks for. Prints the hash of the data so the workflow can skip a new
Kaggle version when nothing changed.
"""
import hashlib, json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'kaggle_upload')
REPO = 'https://github.com/tradeanswers/south-africa-financial-data'
SITE = 'https://www.tradeanswers.co.za/'
DOI = '10.5281/zenodo.24361561'

pkg = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

h = hashlib.sha256()
resources, datasets = [], {}
for r in sorted(pkg['resources'], key=lambda r: r['path']):
    src = os.path.join(ROOT, r['path'])
    name = os.path.basename(r['path'])
    shutil.copyfile(src, os.path.join(OUT, name))
    h.update(name.encode() + open(src, 'rb').read())
    page = r['sources'][0]['path']
    datasets.setdefault(page, r['sources'][0]['title'])
    desc = '%s. Explained, with sources, at %s . Figures last checked %s. Same table as JSON: %s' % (
        r['title'], page, r.get('x-figures-current-at') or 'n/a', r.get('x-api-url', ''))
    fields = [{'name': f['name'], 'type': f['type'],
               'description': '%s (from the table "%s")' % (f['name'], r['title'].split(': ', 1)[-1])}
              for f in r['schema']['fields']]
    resources.append({'path': name, 'description': desc[:1000], 'schema': {'fields': fields}})

n_ds = len(datasets)
description = f'''[![DOI](https://zenodo.org/badge/DOI/{DOI}.svg)](https://doi.org/{DOI})

South African tax, interest rate, inflation, exchange rate, JSE, payments and financial regulation reference tables, compiled by [TradeAnswers]({SITE}) from official sources such as SARS, the South African Reserve Bank, the FSCA, National Treasury, Statistics South Africa and the JSE.

**{n_ds} datasets, {len(resources)} tables.** Each file starts with the name of the TradeAnswers page it comes from (for example `sarb-repo-rate-history__recent-decisions.csv`). That page explains the table, names its sources and shows the date its figures were last checked. The full list of tables, each linked to its page, is in the [catalogue]({REPO}/blob/main/CATALOG.md).

## What is inside

- **Tax:** SARS income tax tables, PAYE on common salaries, capital gains tax, dividends tax, VAT, TFSA and retirement limits, two-pot withdrawals, estate duty
- **Economy and rates:** SARB repo rate history and MPC calendar, CPI inflation, GDP growth, unemployment, the rand, credit ratings, fuel prices and levies, money market rates
- **JSE:** indices, sectors, ETFs, trading costs, settlement, trading hours and holidays
- **Banking and payments:** bank charges, payment rails, card and transfer costs, crypto exchange fees
- **Regulation:** FSCA licence categories, FICA, exchange control allowances, leverage limits, crypto regulation
- **Studies:** the annual cost of trading, CFD loss rates, forex statistics

## Updates

The data is rebuilt every night from the [TradeAnswers Open Data API]({SITE}open-data-api.html) on [GitHub]({REPO}), and this Kaggle dataset gets a new version when figures change. The [changelog]({REPO}/blob/main/CHANGELOG.md) lists every update.

## Licence and citation

CC BY 4.0, commercial use included. Please credit TradeAnswers and link to the source page of each table you use.

TradeAnswers (2026). *South African Financial, Tax and Market Reference Data*. Zenodo. https://doi.org/{DOI}

## Important

For education and reference. Rates, thresholds and fees change: check the date and the official source on the linked page before relying on a figure. Nothing here is financial, tax or legal advice.
'''
meta = {
    'title': 'South African Financial and Tax Reference Data',
    'id': 'tradeanswers/south-african-financial-and-tax-reference-data',
    'subtitle': 'SARS tax tables, SARB rates, CPI, the rand, JSE and FSCA rules, as CSV',
    'description': description,
    'isPrivate': False,
    'licenses': [{'name': 'CC-BY-4.0'}],
    'keywords': ['finance', 'investing', 'economics', 'banking'],
    'resources': resources,
}
json.dump(meta, open(os.path.join(OUT, 'dataset-metadata.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
digest = h.hexdigest()[:16]
print('files', len(resources), 'hash', digest)
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
        f.write('hash=%s\n' % digest)
