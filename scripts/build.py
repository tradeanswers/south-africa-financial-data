"""Rebuild this repository from the TradeAnswers Open Data API.

Usage:
    python3 scripts/build.py                                   # fetch from https://www.tradeanswers.co.za/api/v1/
    python3 scripts/build.py --source /path/to/api/v1/          # build from a local copy of the API

Writes data/<topic>/<dataset>__<table>.csv, json/<dataset>.json, CATALOG.md, README.md,
datapackage.json and, when anything changed, a dated entry in CHANGELOG.md.
Only the Python standard library is used, so it runs as is in GitHub Actions.
"""
import argparse, csv, datetime, hashlib, io, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.tradeanswers.co.za/'
API = SITE + 'api/v1/'
REPO = 'https://github.com/tradeanswers/south-africa-financial-data'
DOI = '10.5281/zenodo.24361561'
KAGGLE = 'https://www.kaggle.com/datasets/tradeanswers/south-african-financial-and-tax-reference-data'
TOPIC_NAMES = {
    'tax': 'Tax', 'regulation': 'Regulation', 'economy-and-rates': 'Economy and rates', 'jse': 'JSE',
    'banking-and-payments': 'Banking and payments', 'markets-and-studies': 'Markets and studies', 'other': 'Other'}
# The tables people look for most, shown first in the README: (dataset, words that pick the table)
FEATURED = [
    ('sarb-repo-rate-history', 'recent decisions', 'Repo and prime rate decisions'),
    ('south-african-inflation-cpi-history', 'recent headline', 'Headline CPI, latest months'),
    ('sars-income-tax-tables', 'brackets', 'Income tax brackets'),
    ('rand-exchange-rate-history', 'year-end', 'Rand exchange rates at each year end'),
    ('south-african-gdp-growth-history', 'growth by year', 'Real GDP growth by year'),
    ('south-african-credit-ratings-history', 'ratings over time', 'Sovereign credit ratings'),
    ('south-african-fuel-price-levies', 'made of', 'What the petrol price is made of'),
    ('tax-free-savings-account-limits', '', 'Tax-free savings account limits'),
]


def get(source, name):
    if source.startswith('http'):
        req = urllib.request.Request(source + name, headers={'User-Agent': 'tradeanswers-data-sync/1.1 (+' + REPO + ')'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    with open(os.path.join(source, name), encoding='utf-8') as f:
        return json.load(f)


STOP_END = {'a', 'an', 'and', 'at', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'from'}


def slugify(text, limit=100):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower().replace('&', ' and ').replace('%', ' percent ')).strip('-')
    if len(s) <= limit:
        return s
    words = s[:limit].split('-')[:-1]
    while words and (words[-1] in STOP_END or words[-1].isdigit()):
        words.pop()
    return '-'.join(words)


def table_name(t, i, used):
    if t.get('title'):
        # dates belong in figures_current_at, not in file names, so names stay stable between updates
        months = 'january|february|march|april|may|june|july|august|september|october|november|december'
        title = t['title'] if re.search(r'\bto\s+(\d{1,2}\s+)?(%s)\s+\d{4}\s*$' % months, t['title'], re.I) else re.sub(r',?\s*(checked|valued on|as at)?\s*(\d{1,2}\s+)?(%s)\s+\d{4}\s*$' % months, '', t['title'], flags=re.I)
        base = slugify(title.strip(' ,:') or t['title'])
    else:  # untitled table: name it after its first columns
        base = slugify('-'.join(c for c in t['columns'][:2] if c) or 'table-%d' % (i + 1), 50)
    name, n = base, 2
    while name in used:
        name, n = '%s-%d' % (base, n), n + 1
    used.add(name)
    return name


def col_type(values):
    vals = [v for v in values if v not in ('', None)]
    if vals and all(isinstance(v, (int, float)) for v in vals):
        return 'integer' if all(isinstance(v, int) for v in vals) else 'number'
    return 'string'


def md_escape(s):
    return str(s).replace('|', '\\|')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', default=API)
    args = ap.parse_args()
    src = args.source if args.source.endswith('/') else args.source + '/'

    topics = json.load(open(os.path.join(ROOT, 'scripts', 'topics.json')))
    state_path = os.path.join(ROOT, 'scripts', 'state.json')
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}

    index = get(src, 'index.json')
    datasets = []
    for entry in index['datasets']:
        doc = get(src, entry['dataset'] + '.json')
        doc['topic'] = topics.get(doc['dataset'], 'other')
        seen, tables, used = set(), [], set()
        for i, t in enumerate(doc['tables']):
            key = json.dumps([t['columns'], t['rows']], ensure_ascii=False)
            if not t['rows'] or key in seen:  # drop empty tables and exact duplicates
                continue
            seen.add(key)
            t['file'] = 'data/%s/%s__%s.csv' % (doc['topic'], doc['dataset'], table_name(t, i, used))
            tables.append(t)
        doc['tables'] = tables
        datasets.append(doc)
    datasets.sort(key=lambda d: d['title'].lower())

    # CSV and JSON files
    written = set()
    for d in datasets:
        for t in d['tables']:
            path = os.path.join(ROOT, t['file'])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator='\n')
            w.writerow(t['columns'])
            for r in t['rows']:
                w.writerow(['' if v is None else v for v in r])
            open(path, 'w', encoding='utf-8').write(buf.getvalue())
            written.add(os.path.normpath(path))
        os.makedirs(os.path.join(ROOT, 'json'), exist_ok=True)
        out = {k: v for k, v in d.items() if k != 'tables'}
        out['tables'] = [{'title': t.get('title'), 'file': t['file'], 'columns': t['columns'], 'rows': t['rows']} for t in d['tables']]
        out['api_url'] = API + d['dataset'] + '.json'
        jpath = os.path.join(ROOT, 'json', d['dataset'] + '.json')
        json.dump(out, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        written.add(os.path.normpath(jpath))
    removed = []
    for folder in ('data', 'json'):
        for dirpath, _, files in os.walk(os.path.join(ROOT, folder)):
            for f in files:
                p = os.path.normpath(os.path.join(dirpath, f))
                if p not in written:
                    os.remove(p)
                    removed.append(os.path.relpath(p, ROOT))
        for dirpath, dirs, files in sorted(os.walk(os.path.join(ROOT, folder)), reverse=True):
            if not dirs and not files and dirpath != os.path.join(ROOT, folder):
                os.rmdir(dirpath)

    n_tables = sum(len(d['tables']) for d in datasets)
    latest = max((d.get('figures_current_at') or '') for d in datasets)

    # What changed since the last run
    new_state, changed = {}, []
    for d in datasets:
        h = hashlib.sha256(json.dumps([d['title'], [(t['file'], t['columns'], t['rows']) for t in d['tables']]],
                                      ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
        new_state[d['dataset']] = h
        if state.get(d['dataset']) != h:
            changed.append(d)
    gone = [s for s in state if s not in new_state]

    # datapackage.json (Frictionless Data)
    resources = []
    for d in datasets:
        for t in d['tables']:
            fields = []
            for ci, c in enumerate(t['columns']):
                fields.append({'name': c or 'column_%d' % (ci + 1),
                               'type': col_type([r[ci] if ci < len(r) else '' for r in t['rows']])})
            resources.append({
                'name': os.path.basename(t['file'])[:-4].replace('__', '-').replace('_', '-'),
                'path': t['file'], 'title': d['title'] + (': ' + t['title'] if t.get('title') else ''),
                'description': d.get('description') or '', 'format': 'csv', 'mediatype': 'text/csv', 'encoding': 'utf-8',
                'sources': [{'title': d['title'], 'path': d['source_page']}],
                'x-figures-current-at': d.get('figures_current_at'), 'x-api-url': API + d['dataset'] + '.json',
                'schema': {'fields': fields}})
    pkg = {
        'name': 'tradeanswers-south-africa-financial-data',
        'title': 'South African Financial, Tax and Market Reference Data (TradeAnswers)',
        'description': 'Reference tables on South African tax, exchange control, interest rates, the JSE, payments and financial regulation, compiled by TradeAnswers from official sources.',
        'homepage': SITE + 'data-reference.html', 'id': 'https://doi.org/' + DOI,
        'licenses': [{'name': 'CC-BY-4.0', 'path': 'https://creativecommons.org/licenses/by/4.0/', 'title': 'Creative Commons Attribution 4.0'}],
        'contributors': [{'title': 'TradeAnswers', 'path': SITE, 'role': 'publisher'}, {'title': 'Guy Lavy', 'role': 'author'}],
        'keywords': ['South Africa', 'SARS', 'tax tables', 'South African Reserve Bank', 'repo rate', 'inflation', 'rand', 'JSE', 'FSCA', 'exchange control'],
        'x-figures-latest': latest, 'resources': resources}
    json.dump(pkg, open(os.path.join(ROOT, 'datapackage.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # CATALOG.md: every dataset and table
    by_topic = {}
    for d in datasets:
        by_topic.setdefault(d['topic'], []).append(d)
    cat = ['# Catalogue', '',
           '%d datasets, %d tables. Every table links to the TradeAnswers page that explains it, lists its sources and shows the date its figures were last checked. The same data is served as JSON by the [Open Data API](%sopen-data-api.html).' % (len(datasets), n_tables, SITE), '']
    for tp in sorted(by_topic, key=lambda x: TOPIC_NAMES.get(x, x)):
        cat.append('- [%s](#%s) (%d datasets)' % (TOPIC_NAMES.get(tp, tp), slugify(TOPIC_NAMES.get(tp, tp)), len(by_topic[tp])))
    cat.append('')
    for tp in sorted(by_topic, key=lambda x: TOPIC_NAMES.get(x, x)):
        cat += ['## ' + TOPIC_NAMES.get(tp, tp), '']
        for d in by_topic[tp]:
            cat += ['### [%s](%s)' % (d['title'], d['source_page']), '']
            if d.get('description'):
                cat += [d['description'], '']
            cat += ['Figures last checked: %s · JSON: [`json/%s.json`](json/%s.json) · API: `%s%s.json`' % (
                d.get('figures_current_at') or 'n/a', d['dataset'], d['dataset'], API, d['dataset']), '',
                '| File | Table | Rows |', '|---|---|---|']
            for t in d['tables']:
                cat.append('| [`%s`](%s) | %s | %d |' % (os.path.basename(t['file']), t['file'], md_escape(t.get('title') or 'Table'), len(t['rows'])))
            cat.append('')
    open(os.path.join(ROOT, 'CATALOG.md'), 'w', encoding='utf-8').write('\n'.join(cat))

    # README.md
    feat = []
    lookup = {d['dataset']: d for d in datasets}
    for slug, words, label in FEATURED:
        d = lookup.get(slug)
        if not d:
            continue
        t = next((t for t in d['tables'] if words and words in (t.get('title') or '').lower()), d['tables'][0])
        feat.append('| %s | [`%s`](%s) | %s | [page](%s) |' % (label, os.path.basename(t['file']), t['file'], d.get('figures_current_at') or 'n/a', d['source_page']))
    topic_rows = ['| [%s](CATALOG.md#%s) | %d | %d |' % (TOPIC_NAMES.get(tp, tp), slugify(TOPIC_NAMES.get(tp, tp)), len(v), sum(len(d['tables']) for d in v))
                  for tp, v in sorted(by_topic.items(), key=lambda x: -len(x[1]))]
    sample = FEATURED[0]
    sample_file = next(t['file'] for t in lookup[sample[0]]['tables'] if sample[1] in (t.get('title') or '').lower())
    raw = 'https://raw.githubusercontent.com/tradeanswers/south-africa-financial-data/main/' + sample_file
    readme = f'''# South African Financial, Tax and Market Reference Data

[![DOI](https://zenodo.org/badge/DOI/{DOI}.svg)](https://doi.org/{DOI})
[![Licence: CC BY 4.0](https://img.shields.io/badge/licence-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
![Datasets](https://img.shields.io/badge/datasets-{len(datasets)}-0E9F6E.svg)
![Tables](https://img.shields.io/badge/tables-{n_tables}-0E9F6E.svg)
![Figures checked](https://img.shields.io/badge/latest%20check-{latest.replace('-', '--')}-1A56DB.svg)

Reference tables on South African tax, exchange control, interest rates, inflation, the rand, the JSE, payments and financial regulation, compiled by [TradeAnswers](https://www.tradeanswers.co.za) from official sources such as SARS, the South African Reserve Bank, the FSCA, National Treasury, Statistics South Africa and the JSE.

Every table links to the TradeAnswers page that explains it, names its sources and shows the date its figures were last checked. This repository is rebuilt automatically from the [TradeAnswers Open Data API]({SITE}open-data-api.html), so it carries the same figures as the site.

- **{len(datasets)} datasets, {n_tables} tables**, as CSV (`data/`) and JSON (`json/`)
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), commercial use included, with attribution
- **Also on:** [Zenodo](https://doi.org/{DOI}) (versioned, with DOI) and [Kaggle]({KAGGLE})
- **Full list of tables:** [CATALOG.md](CATALOG.md) · **What changed:** [CHANGELOG.md](CHANGELOG.md)

## Most used tables

| Data | File | Figures checked | Explained on |
|---|---|---|---|
{chr(10).join(feat)}

## Quick start

Each CSV has one header row and is UTF-8 encoded. Read any file straight from GitHub:

**Python (pandas)**
```python
import pandas as pd
url = "{raw}"
df = pd.read_csv(url)
```

**R**
```r
df <- read.csv("{raw}", encoding = "UTF-8")
```

**JavaScript (Open Data API, CORS enabled)**
```js
const res = await fetch("{API}{sample[0]}.json");
const data = await res.json();
console.log(data.figures_current_at, data.tables[0].rows);
```

**Excel or Google Sheets:** Data, From Web (Excel) or `=IMPORTDATA("{raw}")` (Google Sheets).

**Everything at once:** clone the repository, or download the ZIP from the latest [release]({REPO}/releases).

## Open Data API

The same data, as JSON, with no key and no sign-up:

- Index of every dataset: `{API}index.json`
- One dataset: `{API}<dataset>.json`, for example `{API}{sample[0]}.json`

Each response carries the title, description, source page, the date the figures were checked, the licence and the tables. Documentation: [{SITE}open-data-api.html]({SITE}open-data-api.html).

## Topics

| Topic | Datasets | Tables |
|---|---|---|
{chr(10).join(topic_rows)}

## How to cite

TradeAnswers (2026). *South African Financial, Tax and Market Reference Data* (Version 1.1). Zenodo. https://doi.org/{DOI}

When you use a single table, please also link to its source page, listed in [CATALOG.md](CATALOG.md). GitHub's "Cite this repository" button gives the same reference in APA and BibTeX.

## Freshness and corrections

Figures are checked against their official sources and updated on the site when they change: SARB rate decisions, monthly CPI and fuel prices, quarterly GDP, the annual Budget and so on. A scheduled job then rebuilds this repository, and [CHANGELOG.md](CHANGELOG.md) lists every update. Found a figure that looks wrong? [Report it]({REPO}/issues/new?template=data-error.yml).

## Important

These tables are for education and reference. Rates, thresholds and fees change: check the date beside each table and the official source on the linked page before relying on a figure. Nothing here is financial, tax or legal advice.
'''
    open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write(readme)

    # CHANGELOG.md
    cl_path = os.path.join(ROOT, 'CHANGELOG.md')
    cl = open(cl_path, encoding='utf-8').read() if os.path.exists(cl_path) else '# Changelog\n\nData updates, newest first. Each line names the dataset and the page that explains the change.\n'
    if state and (changed or gone):
        today = datetime.date.today().isoformat()
        lines = ['', '## %s' % today, '']
        for d in changed:
            lines.append('- %s: [%s](%s) (figures checked %s)' % ('Added' if d['dataset'] not in state else 'Updated', d['title'], d['source_page'], d.get('figures_current_at') or 'n/a'))
        for s in gone:
            lines.append('- Removed: `%s`' % s)
        head, _, rest = cl.partition('\n## ')
        cl = head.rstrip('\n') + '\n' + '\n'.join(lines) + ('\n\n## ' + rest if rest else '\n')
        open(cl_path, 'w', encoding='utf-8').write(cl)
    elif not os.path.exists(cl_path):
        open(cl_path, 'w', encoding='utf-8').write(cl)
    json.dump(new_state, open(state_path, 'w'), indent=1, sort_keys=True)

    msg = '%d datasets, %d tables; %d changed, %d removed files' % (len(datasets), n_tables, len(changed) if state else 0, len(removed))
    print(msg)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write('summary=%s\n' % msg)


if __name__ == '__main__':
    main()
