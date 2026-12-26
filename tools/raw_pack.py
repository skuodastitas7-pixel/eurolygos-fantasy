"""Sudeda box, pbp, adv, sched, teams, sofa (.json) iš katalogo į tools/raw/el2026.json.gz. python3 tools/raw_pack.py <katalogas>"""
import json, gzip, os, sys
E = sys.argv[1]; ROOT = os.path.dirname(os.path.abspath(__file__))
raw = {k: json.load(open(os.path.join(E, k + '.json'))) for k in ('box', 'pbp', 'adv', 'sched', 'teams', 'sofa')}
json.dump(raw, gzip.open(os.path.join(ROOT, 'raw', 'el2026.json.gz'), 'wt', compresslevel=9), separators=(',', ':'), ensure_ascii=False)
print({k: len(v) for k, v in raw.items()}, 'rungtynių', len(raw['box']['BX']), 'pbp', len(raw['pbp']['P']))
