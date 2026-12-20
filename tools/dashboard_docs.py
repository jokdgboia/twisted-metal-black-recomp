#!/usr/bin/env python3
"""Build the dashboard's store documents from recomp/dashboard/: the page (index.html)
and one dataset per data file, pointing at the uploaded copies named in assets.json
({"layers.json": "/_blob/<id>", ...}; upload_asset gives the addresses).

Run from anywhere:  python3 tools/dashboard_docs.py
Writes recomp/dashboard/store/<collection>__<id>.json, one document each, for
db_write_files (path = <collection>/<id>). The store folder is git-ignored.
"""
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASH = os.path.join(ROOT, 'recomp', 'dashboard')
STORE = os.path.join(DASH, 'store')

DATASETS = {
    'layers': ('Bring-up layers', 'The bring-up layers in the order of NEW_GAME.md, with status, date and detail, kept by hand.'),
    'current': ('Current task and its steps', 'The task under way, why, and its sub-steps with status, kept by hand.'),
    'changes': ('Change log', 'Dated changes to the game repo, the engine and the game override, newest first, kept by hand.'),
    'speed': ('Speed per test run', 'One row per test run from its log: median and slowest 2-second speed, drawing mode, rear view.'),
    'trace': ('Newest match run, every 2 seconds', 'The 2-second windows of the newest run that reached a match: speed, vsync and VIF1/VU1 load.'),
}

with open(os.path.join(DASH, 'assets.json')) as f:
    assets = json.load(f)
with open(os.path.join(DASH, 'index.html')) as f:
    page = f.read()
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

docs = {
    'dash/meta': {'title': 'Twisted Metal: Black recomp progress'},
    'files/index.html': {'text': page},
}
for key, (title, description) in DATASETS.items():
    docs[f'datasets/{key}'] = {
        'title': title,
        'description': description,
        'source': {'kind': 'file', 'url': assets[f'{key}.json'], 'name': f'{key}.json', 'format': 'json'},
        'updated': {'at': now, 'by': 'Claude, tools/dashboard_stats.py'},
        'schedule': 'Made again with tools/dashboard_stats.py and uploaded after each verified step.',
        'fixed': True,
    }

os.makedirs(STORE, exist_ok=True)
for path, doc in docs.items():
    with open(os.path.join(STORE, path.replace('/', '__') + '.json'), 'w') as f:
        json.dump(doc, f, indent=1)
print('\n'.join(sorted(docs)))
