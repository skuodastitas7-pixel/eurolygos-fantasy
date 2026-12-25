"""Išsaugo traumų sąrašo nuotrauką (kiekvieno atnaujinimo metu), kad vėliau būtų galima patikrinti tikimybes žaisti.
d.injuries.snap = [{u: atnaujinta, r: kitas turas, e: [[id, status, kind, p]]}], ne daugiau 40 įrašų."""
import json, sys
f = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(f)); I = d['injuries']
P = {p['id']: p for p in [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']}
snap = {'u': I['updated'], 'r': d['rounds_played'] + 1,
        'e': [[e['id'], e['status'][0], e['kind'][0], (P.get(e['id'], {}).get('proj') or {}).get('p')] for e in I['entries'] if e.get('id')]}
S = I.setdefault('snap', [])
S[:] = [s for s in S if s['u'] != snap['u']] + [snap]
del S[:-40]
json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(S), len(snap['e']))
