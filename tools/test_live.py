"""Gyvo turo skaičiavimo (tools/live.py) testas su imituotu BasketNews tekstu, be naršyklės, ~40 s. data.json nekeičiamas.
Tikrina: nepateiktos sudėtys, vykstančios rungtynės su daliniais taškais, laisvasis agentas sudėtyje, kortos ir jų atšaukimas, pakartotinis paleidimas, pataisytas rezultatas, klaidingi BN taškai."""
import contextlib, copy, datetime, io, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import live, redo
D = json.load(open('data.json')); NR = D['rounds_played'] + 1; T = list(D['rosters']); TM = {m['id']: m['team'] for m in D['managers']}; bad = n = 0
assert not D.get('live'), 'paleisti su duomenimis be gyvo turo'
G = sorted([g for g in D['euroleague']['games'] if g[1] == NR], key=lambda g: g[2]); P = [p for v in D['rosters'].values() for p in v] + D['free_agents']; rnd = random.Random(7)
PTS = {p['id']: None if rnd.random() < .12 else round(max(-5, rnd.gauss(p['avg'] or 5, 9)) * 4) / 4 for p in P}; RES = {(g[3], g[4]): (80 + i, 70 + 3 * i + (i == 5)) for i, g in enumerate(G)}
CI = {'C': ['g-1'], 'S': ['g-2', 'f-1', 'f-2', 'c-1'], 'B6': ['b-1'], 'B': ['b-2', 'b-3', 'b-4', 'b-5'], 'I': ['i-1', 'i-2', 'i-3']}
nm = lambda p: p['full'].split(' ', 1)[0] + '~~' + p['full'].split(' ', 1)[1]
def text(done, going=0, cards={}, nolu=(), swap={}, add={}, res=RES):
    """live_pull.js formatas: done baigtų rungtynių, going vykstančių (BN jau duoda pusę taškų)"""
    fin = {c for g in G[:done] for c in g[3:5]}; now = {c for g in G[done:done + going] for c in g[3:5]}; L = [f'R|{NR}|testas']; PL = []; A = []
    val = lambda p: PTS[p['id']] if p['club'] in fin else round(PTS[p['id']] / 2, 2) if p['club'] in now and PTS[p['id']] is not None else None
    for i, t in enumerate(T):
        s = 0; cnt = {}; cd = cards.get(t, '')
        for p in D['rosters'][t]:
            sl = D['advice'][t]['slots'][p['id']]; k = cnt.get(sl, 0); cnt[sl] = k + 1; q = swap.get(p['id'], p); v = val(q)
            s += round((v or 0) * {'C': 3 if cd == 'triple_points_captain' else 2, 'S': 1, 'B6': 1, 'B': 1 if cd == 'boost_bench' else .5, 'I': 0}[sl], 2)
            if t not in nolu: PL.append(f"P|{i}|{CI[sl][k]}|{'C' if sl == 'C' else ''}|{nm(q)}|{'' if v is None else v}")
        b = D['totals'][str(NR - 1)][t]; L.append(f"T|f{t}|{TM[t]}|{round(b + s + add.get(t, 0), 2) if done + going else 0}|{b}|{cd}")
    for p in P:
        v = val(p)
        if v is not None: A.append(f"A|{nm(p)}|{v}|{((p['total'] or 0) + v) / ((p['gp'] or 0) + 1):.4f}")
    iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    L += PL + A + ['G|%s|%s|%s|%s' % (g[3], g[4], iso(g[2]), '1|%d|%d' % res[g[3], g[4]] if i < done else '0||') for i, g in enumerate(G)]; t = '\n'.join(L); h = 0
    for c in t: h = (h * 31 + ord(c)) % 1000000007
    return t + f'\nH|{h}'
def go(*txt, d=None):
    """paleidžia iš eilės; grąžina (duomenys kaip iš failo, spausdinta)"""
    d = copy.deepcopy(D) if d is None else d; o = io.StringIO()
    with contextlib.redirect_stdout(o):
        for t in txt: live.run(d, live.parse(t)); d = json.loads(json.dumps(d))
    return d, o.getvalue()
def ck(ok, *a):
    global bad, n; n += 1
    if not ok: bad += 1; print('  BLOGAI', *a)
def same(a, b, *a2):
    q = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]; ck(not q, *a2, 'skiriasi', q, [x for k in q if isinstance(a.get(k), dict) for x in a[k] if a[k][x] != (b.get(k) or {}).get(x)][:6])
def stops(txt, *a):
    try: go(txt)
    except AssertionError: return ck(True)
    ck(False, *a, 'turėjo sustoti')
O = lambda d: d['livetips']['odds']['teams']; H = D['odds']['history'][-1]['teams']; TC, BB = 'triple_points_captain', 'boost_bench'
# prieš startą, ir kai sudėtys dar nepateiktos: gyva linija = paskelbta
for nl in ((), T):
    d, _ = go(text(0, nolu=nl)); w = max(abs(O(d)[t][k][0] - H[t][k][0]) for t in T for k in ('win', 'next', 'top3')); ck(w < .02 and all(abs(O(d)[t]['exp'] - H[t]['exp']) < .06 for t in T), 'prieš startą nesutampa su paskelbta', bool(nl), w)
# taškai, likę žaidėjai, turo nugalėtojas
d10, _ = go(text(10)); act = {t: round(sum(round((PTS[p['id']] or 0) * live.mult(D['advice'][t]['slots'][p['id']], False), 2) for p in D['rosters'][t]), 2) for t in T}; L = d10['live']['teams']
ck(all(abs(L[t]['pts'] - act[t]) < .01 and L[t]['left'] == 0 and abs(O(d10)[t]['exp'] - act[t]) < .06 for t in T), 'turo taškai'); ck(O(d10)[max(T, key=act.get)]['next'][0] == 1 and abs(sum(x['win'][0] for x in O(d10).values()) - 1) < .001, 'turo nugalėtojas')
ck(d10['x5']['sim']['left'] == sum(g[5] is None for g in d10['euroleague']['games']) and d10['x5']['lines'] == D['x5']['lines'], 'Eurolygos lentelės prognozė pasenusi')
# vykstančios rungtynės: daliniai taškai nesustabdo ir neįskaitomi
a, w = go(text(1, 2)); b, _ = go(text(1)); same(a, b, 'vyksta 2 rungtynės = tik 1 baigta'); ck('PERSPĖJIMAS' not in w, w); ck(any(PTS[p['id']] is not None and p['club'] in G[1][3:5] for v in D['rosters'].values() for p in v), 'testas be dalinių taškų')
a, w = go(text(1, 2, add={'titas': 2})); ck('ne tuo pačiu metu: titas' in w, 'skirtingu metu perskaityta suma: turi perspėti', w); same(a, b, 'skirtingu metu perskaityta suma')
stops(text(1, 2, add={'titas': 30}), 'klaidinga suma vykstant'); stops(text(10, add={'titas': 1}), 'klaidinga suma baigus')
# laisvasis agentas (ar svetimas žaidėjas) BN sudėtyje
S = D['advice']['titas']['slots']; out = next(p for p in D['rosters']['titas'] if S[p['id']] == 'S'); fa = max(D['free_agents'], key=lambda p: (p.get('proj') or {}).get('x') or 0); a, w = go(text(0, swap={out['id']: fa})); b, _ = go(text(0))
u, _ = go(text(1, swap={out['id']: fa})); v, _ = go(text(1)); C1 = set(G[0][3:5]); df = redo.SC * ((0 if fa['club'] in C1 else fa['proj']['x']) - (0 if out['club'] in C1 else out['proj']['x'])) + sum(s * (PTS[p['id']] or 0) for s, p in ((1, fa), (-1, out)) if p['club'] in C1)
ck('PERSPĖJIMAS' in w and fa['name'] in w, 'laisvasis agentas: nėra perspėjimo'); ck(abs(O(u)['titas']['exp'] - O(v)['titas']['exp'] - df) < .11, 'laisvojo agento prognozė', O(u)['titas']['exp'], O(v)['titas']['exp'], df)
# kortos ir jų atšaukimas
CD = {'titas': TC, 'emilis': BB}; d, _ = go(text(10, cards=CD)); cap = next(p['id'] for p in D['rosters']['titas'] if S[p['id']] == 'C'); g = {s['team']: s['gain'] for s in d['specials'] if s.get('live')}
ck(g == {'titas': PTS[cap] or 0, 'emilis': round(sum((PTS[p['id']] or 0) * .5 for p in D['rosters']['emilis'] if D['advice']['emilis']['slots'][p['id']] == 'B'), 2)}, 'kortų taškai', g); ck(d['advice']['titas']['tc_free'] is False and d['advice']['emilis']['bb_free'] is False, 'panaudota korta')
a, _ = go(text(0, cards=CD), text(0)); same(a, b, 'korta atšaukta')
# paleista kelis kartus ar dalimis = paleista vieną kartą
a, _ = go(text(1), text(1, 2), text(5), text(5), text(10), text(10)); same(a, d10, 'dalimis ir pakartotinai')
# BN ar Eurolyga pataisė rezultatą; rezultatas atšauktas
k0 = tuple(G[0][3:5]); R2 = {**RES, k0: RES[k0][::-1]}; a, _ = go(text(5), text(5, res=R2)); b, _ = go(text(5, res=R2)); same(a, b, 'pataisytas rezultatas'); ck(a['euroleague'] != go(text(5))[0]['euroleague'], 'pataisytas rezultatas neįrašytas')
a, _ = go(text(5), text(4)); b, _ = go(text(4)); ck(a['x5'] == b['x5'], 'atšauktas rezultatas: prognozė')
for x in (a, b):   # palankumas perskaičiuojamas iš suapvalintų dydžių, todėl gali skirtis 0,0001
    for k in x['euroleague']['clubs'].values(): k['next'] = [z[:3] for z in k['next']]; k['ease3'] = k['ease5'] = 0
same(a['euroleague'], b['euroleague'], 'atšauktas rezultatas')
print('patikrinta', n, 'blogų', bad); sys.exit(bad > 0)
