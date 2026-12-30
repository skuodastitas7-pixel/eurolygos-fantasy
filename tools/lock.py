"""Turo eigoje: kai dalis klubų jau žaidė, jų turo prognozė užrakinama (kaip prieš rungtynes), o vėlesni turai skaičiuojami žinant, ar žaidėjas žaidė.
  python3 tools/lock.py raw.txt box.txt [data.json]
raw.txt = live_pull.js tekstas; box.txt eilutės: B|klubas|PAVARDĖ, VARDAS|sekundės|taškai (Eurolygos feed players, stats.timePlayed).
Įrašo d.injuries.lock, atšaukia įrašytą gyvą turą (live, livetips, rezultatus). Toliau: traumų įrašai, redo.py --be-linijos, live.py raw.txt.
Anksčiau užrakinti žaidėjai nebekeičiami. Naudoja model3.project; kitam turui užraktas nebegalioja pats (r)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fin, live
from el_live import el_update

def lock(d, raw, box):
    R = raw['round']; al = [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]; done = {c for g in raw['games'] if g['done'] for c in (g['home'], g['away'])}; mn = {}
    for c, n, t in box:
        la, fi = [x.strip() for x in n.split(',', 1)]; q = [p for p in al if p['club'] == c and fin.norm(p['full']).endswith(fin.norm(la))]
        if len(q) > 1: q = [p for p in q if fin.norm(p['full'])[0] == fin.norm(fi)[0]]
        if len(q) == 1: mn[q[0]['id']] = t
        elif t: print('protokole, bet ne svetainėje:', c, n)
    assert {b[0] for b in box} == done, ('protokolai ir baigtos rungtynės nesutampa', done ^ {b[0] for b in box})
    old = d['injuries'].get('lock') or {}; L = {p['id']: [p['proj']['p'], p['proj']['x'], p['proj'].get('sc', 1.0), int(mn.get(p['id'], 0) > 0)] for p in al if p['club'] in done and p.get('proj')}
    if old.get('r') == R: L.update(old['p'])
    d['injuries']['lock'] = {'r': R, 'p': L}; d['live'] = d['livetips'] = None; el_update(d, {}, R)
    for e in d['injuries']['entries']:
        if L.get(e.get('id'), [0] * 4)[3]: print('žaidė, traumų įrašą pašalinti ar pakeisti:', e['name'], e['status'])
    return L

if __name__ == '__main__':
    f = sys.argv[3] if len(sys.argv) > 3 else os.path.join(live.ROOT, 'data.json'); d = json.load(open(f)); raw = live.parse(open(sys.argv[1]).read())
    print(len(lock(d, raw, [(c, n, int(float(t))) for _, c, n, t, *_ in (l.split('|') for l in open(sys.argv[2]).read().strip().split('\n'))])), 'užrakinta')
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
