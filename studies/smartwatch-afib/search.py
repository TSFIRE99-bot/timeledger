"""Run the Europe PMC search and save every record. Usage: python3 search.py OUTDIR"""
import csv, datetime, json, sys, urllib.parse, urllib.request
out = sys.argv[1]
device = ['smartwatch', 'smartwatches', '"smart watch"', '"smart watches"', '"Apple Watch"',
          '"Galaxy Watch"', 'ScanWatch', 'Fitbit', 'KardiaBand', '"Kardia Band"', 'Withings',
          'Amazfit', '"smart device"', '"smart devices"', 'wearable', 'wearables', 'wrist-worn']
measure = ['sensitivity', 'specificity', 'accuracy', 'validation', 'inconclusive', 'unclassified']
f = lambda xs: '(' + ' OR '.join(f'TITLE_ABS:{x}' for x in xs) + ')'
query = f'{f(device)} AND (TITLE_ABS:"atrial fibrillation" OR TITLE_ABS:"AFib") AND {f(measure)}'
rows, cur = [], '*'
while True:
    q = urllib.parse.urlencode(dict(query=query, format='json', resultType='core',
                                    pageSize=200, cursorMark=cur))
    d = json.load(urllib.request.urlopen(
        'https://www.ebi.ac.uk/europepmc/webservices/rest/search?' + q, timeout=60))
    rows += d['resultList']['result']
    nxt = d.get('nextCursorMark')
    if not d['resultList']['result'] or not nxt or nxt == cur:
        break
    cur = nxt
json.dump(dict(source='Europe PMC', date=str(datetime.date.today()), query=query,
               records=len(rows)), open(f'{out}/search.json', 'w'), indent=1)
with open(f'{out}/records.csv', 'w', newline='') as h:
    w = csv.writer(h)
    w.writerow(['id', 'source', 'pmcid', 'doi', 'year', 'journal', 'open_access', 'pub_type', 'title'])
    for r in sorted(rows, key=lambda r: (r['source'], r['id'])):
        w.writerow([r['id'], r['source'], r.get('pmcid', ''), r.get('doi', ''), r.get('pubYear', ''),
                    (r.get('journalInfo') or {}).get('journal', {}).get('title', ''),
                    r.get('isOpenAccess', ''),
                    '; '.join((r.get('pubTypeList') or {}).get('pubType', [])), r['title']])
json.dump(rows, open(sys.argv[2], 'w')) if len(sys.argv) > 2 else None
print(len(rows), 'records')
