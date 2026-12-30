"""Turo užbaigimo bandymas: kitas turas imituojamas iš mūsų prognozių (BN įrašas, sudėtys, dvi kortos, protokolai), tada fin.py ir redo.py laikinoje kopijoje.
Du variantai: be gyvo įrašo ir su juo. Repo data.json nekeičiamas.  python3 tools/fin_test.py [greitai]   (greitai: be redo.py)"""
import json, os, random, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/tools'); import fin, el_live
F0 = open(ROOT + '/data.json', 'rb').read(); d0 = json.loads(F0); d0['specials'] = [s for s in d0['specials'] if not s.get('live')]; R = d0['rounds_played'] + 1; FAST = 'greitai' in sys.argv
CI = {'C': 'g-1', 'S': 'g-2', 'B6': 'b-1', 'B': 'b-2', 'I': 'i-1'}; N2 = {v: k for k, v in fin.BXC.items()}

def fake(d, seed=20):
    rnd = random.Random(seed); T = [m['id'] for m in d['managers']]; nm = {m['id']: m['team'] for m in d['managers']}; al = [p for v in d['rosters'].values() for p in v] + d['free_agents']; pts = {}
    for p in al: q = p.get('proj') or {}; pts[p['id']] = round(max(-3, rnd.gauss(q['x'] / q['p'], 9)) * 4) / 4 if q.get('p') and rnd.random() < q['p'] else None
    CARD = {next(t for t in T if d['advice'][t]['bb_free']): 'boost_bench', [t for t in T if d['advice'][t]['tc_free']][-1]: 'triple_points_captain'}; assert len(CARD) == 2
    who = lambda p: dict(firstName=p['full'].split(' ', 1)[0], middleName=None, lastName=p['full'].split(' ', 1)[-1], fantasy_pts=pts[p['id']]); lu = {}; a = []; b = []; gain = {}
    for t in T:
        w = CARD.get(t); s = 0; L = []
        for p in d['rosters'][t]:
            sl = d['advice'][t]['slots'][p['id']]; k = {'C': 3 if w == 'triple_points_captain' else 2, 'S': 1, 'B6': 1, 'B': 1 if w == 'boost_bench' else .5, 'I': 0}[sl]; v = pts[p['id']] or 0; s += round(v * k, 2)
            if w and sl == ('B' if w == 'boost_bench' else 'C'): gain[t] = gain.get(t, 0) + v * (.5 if sl == 'B' else 1)
            L.append(dict(cardIdentifier=CI[sl], captain=sl == 'C', player=dict(who(p), team=dict(team=dict(abbreviation=p['club'])))))
        lu['f' + t] = {'players': L}; ft = dict(id='f' + t, title=nm[t], wildcards=[dict(identifier=w, fantasyRound=R - 1)] if w else []); z = d['totals'][str(R - 1)][t]; a.append(dict(pointsTotal=z, fantasyTeam=ft)); b.append(dict(pointsTotal=round(z + s, 2), fantasyTeam=ft))
    row = lambda p: [p['full'].split(' ', 1)[-1] + ', ' + p['full'].split(' ', 1)[0], 'P', '%d:00' % max(5, round(p['proj'].get('min') or 12))] + [6] + [1] * 14
    bx = {str(10 * R - 9 + i): {'teams': [{'team': N2[c], 'tot': 90 - 5 * j + i, 'pl': [row(p) for p in al if p['club'] == c and pts[p['id']] is not None]} for j, c in enumerate(g[3:5])]} for i, g in enumerate(g for g in d['euroleague']['games'] if g[1] == R)}
    pl = [dict(who(p), a=(lambda v: sum(v) / len(v) if v else None)([x for x in p['pts'] + [pts[p['id']]] if x is not None])) for p in al]
    return {'sc': {str(R - 2): a, str(R - 1): b}, 'lu': lu, 'pl': pl, 'bx': bx}, CARD, gain

def left(d, t): return sum(not any(s['team'] == t and s['card'] == c and fin.half(s['round']) == h for s in d['specials']) for h in (1, 2) if h == 2 or d['rounds_played'] < 19 for c in ('Triple Captain', 'Bench Boost'))   # kaip svetainės cardsLeft

def run(live, W, raw, d):
    d = json.loads(json.dumps(d))
    if live:   # kaip live.cards
        for t, w in CARD.items(): nm, k = fin.CARD[w]; d['specials'].append(dict(round=R, team=t, card=nm, gain=5, live=True, note=f'{R} turas vyksta')); d['advice'][t][k + '_free'] = False
        d['live'] = {'round': R, 'teams': {}, 'games': [], 'pl': {}}
    json.dump(d, open(W + '/data.json', 'w'), ensure_ascii=False); json.dump(raw, open(W + '/raw.json', 'w'))
    return subprocess.run([sys.executable, 'tools/fin.py', str(R), 'raw.json', 'data.json'], cwd=W, capture_output=True, text=True)

raw, CARD, gain = fake(d0); W = tempfile.mkdtemp(prefix='fin_test'); shutil.copytree(ROOT + '/tools', W + '/tools', ignore=shutil.ignore_patterns('node_modules', '__pycache__', 'raw'))
for f in ('hist', 'hist.json', 'data-x.json', 'reviews.json'): os.symlink(f'{ROOT}/{f}', f'{W}/{f}')
try:
    for live in (0, 1):
        z = run(live, W, raw, d0); assert z.returncode == 0, z.stderr[-600:]; print('gyvas įrašas' if live else 'be gyvo įrašo', '|', z.stdout.strip().split('\n')[-1])
        if not FAST: z = subprocess.run([sys.executable, 'tools/redo.py'], cwd=W, capture_output=True, text=True); assert z.returncode == 0 and 'patikros: visos geros' in z.stdout, z.stdout[:300] + z.stderr[-600:]
        d = json.load(open(W + '/data.json')); new = [s for s in d['specials'] if s['round'] == R]; assert len(new) == 2 and len(d['specials']) == len(d0['specials']) + 2 and not any(s.get('live') for s in d['specials']), new
        for t in d['rosters']:
            used = [k for c, k in fin.CARD.values() if any(s['team'] == t and s['card'] == c and fin.half(s['round']) == fin.half(R + 1) for s in d['specials'])]
            for c, k in fin.CARD.values(): assert d['advice'][t][k + '_free'] == (k not in used), (t, k)
            if not FAST: assert all((d['cardplan'][t]['h2'][k] is None) == (k in used) for k in ('tc', 'bb')), (t, d['cardplan'][t]['h2'])
        for t, w in CARD.items(): s = next(s for s in new if s['team'] == t); assert s['card'] == fin.CARD[w][0] and abs(s['gain'] - gain[t]) < .01, (s, gain[t]); print('  ', t, s['card'], s['gain'], '| liko', left(d, t), 'iš 4'); assert left(d, t) == left(d0, t) - 1 or R == 19
        assert d['rounds_played'] == R and all(abs(sum(r['scores'][t] for r in d['rounds']) - d['totals'][str(R)][t]) < .01 for t in d['rosters']) and all(k['m'] == R for k in d['euroleague']['clubs'].values()) and d['live'] is None
        if not FAST: assert d['odds']['history'][-1]['before'] == R + 1 and all(len(a['per']) == 38 - R for a in d['advice'].values()) and all(len(h) == R for h in d['hindsight'].values())
    # sugadinti BN duomenys turi sustabdyti ir nepakeisti data.json
    def b1(r): r['sc'][str(R - 1)][0]['pointsTotal'] += 1
    def b2(r): next(iter(r['lu'].values()))['players'].pop()
    def b3(r): next(iter(r['bx'].values()))['teams'][0]['pl'].pop()
    def b4(r): r['bx'].popitem()
    def b5(r): x = next(q for q in r['pl'] if q['fantasy_pts'] is not None); x['fantasy_pts'] = None
    def b6(r): t = next(iter(CARD)); [x['fantasyTeam']['wildcards'].append(dict(identifier='xx', fantasyRound=R - 1)) for x in r['sc'][str(R - 1)] if x['fantasyTeam']['id'] == 'f' + t]
    def b7(r): p = next(iter(r['bx'].values()))['teams'][0]['pl'][0]; p[12] += p[14]; p[13] += p[15]
    for f, n in ((b1, 'taškai +1'), (b2, 'sudėtyje 12'), (b3, 'protokole trūksta žaidėjo'), (b4, 'trūksta protokolo'), (b5, 'trūksta BN taškų'), (b6, 'nežinoma korta'), (b7, 'dvitaškiuose įskaityti tritaškiai')):
        q = json.loads(json.dumps(raw)); f(q); z = run(0, W, q, d0); same = json.load(open(W + '/data.json')) == d0; assert z.returncode and same, ('nesustojo', n); print('  sustabdo:', n, '|', z.stderr.strip().split('\n')[-1][:110])
finally: shutil.rmtree(W)
assert open(ROOT + '/data.json', 'rb').read() == F0; print(f'{R} turo užbaigimas veikia')
