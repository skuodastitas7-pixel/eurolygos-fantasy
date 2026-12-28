"""Gyvo turo testas su 19 turu (jei nėra tų dviejų failų, ta dalis praleidžiama) (r19_final.json + data.json prieš 19 turą) ir tęstinumo testas 20 turui."""
import json, sys, os, copy; sys.path.insert(0, 'tools'); import live, redo
fin = json.load(open('data.json')); F19 = ('/home/claude/fix/r19_final.json', '/tmp/d18.json'); OK19 = all(map(os.path.exists, F19))
if OK19: raw0, d0 = (json.load(open(f)) for f in F19)
else: print('19 turo dalis PRALEISTA: nėra', [f for f in F19 if not os.path.exists(f)])
G = [g for g in fin['euroleague']['games'] if g[1] == 19]
import datetime
iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
act = [r for r in fin['rounds'] if r['round'] == 19][0]['scores']
def raw(k):
    gs = sorted(G, key=lambda g: g[2]); out = []
    for i, g in enumerate(gs): dn = i < k; out.append(dict(home=g[3], away=g[4], at=iso(g[2]), done=dn, hs=g[5] if dn else None, **{'as': g[6] if dn else None}))
    return dict(round=19, read='testas', sc={'prev': raw0['sc']['17'], 'cur': copy.deepcopy(raw0['sc']['18'])}, lu=raw0['lu'], games=out, pl=[])
b = live.build
for k in (10, 5) if OK19 else ():
    d = copy.deepcopy(d0); r = raw(k)
    if k < 10:   # BN tarpinio rezultato nėra: vietoj jo įrašoma sudėčių suma
        src = open('tools/live.py').read().replace("    assert not bad, bad\n", ""); ns = {'__file__': os.path.abspath('tools/live.py'), '__name__': 'x'}; exec(src, ns); sc = ns['build'](d, r)
    else: sc = b(d, r)
    print('sužaista', k, {t: (x['pts'], x['left']) for t, x in d['live']['teams'].items()})
    if k == 10: print('  sutampa su galutiniais:', all(abs(d['live']['teams'][t]['pts'] - act[t]) < .01 for t in act), 'kortos', [s for s in d['specials'] if s.get('live')])
    print('  laimės turą', {t: x['next'][0] for t, x in d['livetips']['odds']['teams'].items() if x['next'][0] > .005}, '| lygą', {t: x['win'][0] for t, x in d['livetips']['odds']['teams'].items() if x['win'][0] > .02})
# 20 turas dar neprasidėjęs: gyva linija turi sutapti su paskelbta
d = copy.deepcopy(fin); T = {m['id']: m for m in d['managers']}
lu = {}; ci = {'C': 'g-1', 'S': 'g-2', 'B6': 'b-1', 'B': 'b-2', 'I': 'i-1'}
for t, ros in d['rosters'].items():
    lu[t] = {'players': [{'cardIdentifier': ci[d['advice'][t]['slots'][p['id']]], 'captain': d['advice'][t]['slots'][p['id']] == 'C', 'player': {'firstName': p['full'].split(' ', 1)[0], 'middleName': None, 'lastName': p['full'].split(' ', 1)[-1], 'fantasy_pts': None}} for p in ros]}
sc = lambda: [{'pointsTotal': 0, 'fantasyTeam': {'id': t, 'title': T[t]['team'], 'wildcards': []}} for t in T]
r = dict(round=20, read='testas', sc={'prev': sc(), 'cur': sc()}, lu=lu, pl=[], games=[dict(home=g[3], away=g[4], at=iso(g[2]), done=False, hs=None, **{'as': None}) for g in d['euroleague']['games'] if g[1] == 20])
b(d, r); O = d['livetips']['odds']['teams']; H = fin['odds']['history'][-1]['teams']
print('20 t. prieš startą: gyva / paskelbta', {t: (O[t]['exp'], H[t]['exp'], O[t]['win'][0], H[t]['win'][0], O[t]['next'][0], H[t]['next'][0]) for t in H})
print('didžiausias skirtumas', max(abs(O[t][k][0] - H[t][k][0]) for t in H for k in ('win', 'next', 'top3')))
assert max(abs(O[t][k][0] - H[t][k][0]) for t in H for k in ('win', 'next', 'top3')) < .02
