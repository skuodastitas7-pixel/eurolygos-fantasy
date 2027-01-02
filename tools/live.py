"""Gyvo turo skaičiavimas (atkurta 2026-12-25).
1) naršyklėje (BN skirtukas) paleisti tools/live_pull.js, tekstą gabalais įrašyti į raw.txt;
2) python3 tools/live.py raw.txt [data.json]
raw = {round, read, sc:{prev:[{pointsTotal fantasyTeam{id title wildcards}}], cur:[...]}, lu:{fantasyTeamId:{players:[...]}},
       pl:[{firstName middleName lastName f a}], games:[{home, away, at, done, hs, as}] (klubų kodai kaip svetainėje)}
Turo taškai kiekvienai komandai privalo sutapti su BN (assert).
"""
import json, sys, os, random, statistics, unicodedata, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import redo
from lineup import opt
from el_live import el_update, ppd
ROOT = redo.ROOT
norm = lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace('.', '').replace("'", '').strip()

def parse(txt):
    """tools/live_pull.js tekstas → raw. H| eilutė yra viso teksto kontrolinė suma."""
    body, h = txt.rstrip('\n').rsplit('\nH|', 1); k = 0
    for c in body: k = (k * 31 + ord(c)) % 1000000007
    assert k == int(h), 'perrašant dingo ar pasikeitė simboliai'
    raw = {'sc': {'prev': [], 'cur': []}, 'lu': {}, 'pl': [], 'games': []}; num = lambda x: float(x) if x != '' else None
    def nm(x): a = x.split('~'); return {'firstName': a[0], 'middleName': a[1] or None, 'lastName': a[2]}
    T = []
    for l in body.split('\n'):
        c = l.split('|')
        if c[0] == 'R': raw['round'] = int(c[1]); raw['read'] = c[2]
        elif c[0] == 'T':
            ft = {'id': c[1], 'title': c[2], 'wildcards': [{'identifier': w, 'fantasyRound': raw['round'] - 1} for w in c[5].split(',') if w]}
            T.append(c[1]); raw['lu'][c[1]] = {'players': []}
            raw['sc']['cur'].append({'pointsTotal': float(c[3]), 'fantasyTeam': ft}); raw['sc']['prev'].append({'pointsTotal': float(c[4]), 'fantasyTeam': ft})
        elif c[0] == 'P': raw['lu'][T[int(c[1])]]['players'].append({'cardIdentifier': c[2], 'captain': c[3] == 'C', 'pci': (c + [''] * 2)[6] or None, 'pcap': (c + [''] * 2)[7] == 'C', 'player': dict(nm(c[4]), fantasy_pts=num(c[5]))})
        elif c[0] == 'A': raw['pl'].append(dict(nm(c[1]), f=num(c[2]), a=num(c[3])))
        elif c[0] == 'G': raw['games'].append({'home': c[1], 'away': c[2], 'at': c[3], 'done': c[4] == '1', 'hs': int(c[5]) if c[5] else None, 'as': int(c[6]) if c[6] else None})
    return raw

CI = {'C': 'g-1', 'S': 'g-2', 'B6': 'b-1', 'B': 'b-2', 'I': 'i-1'}
def suggested(d, t):   # sudėtis dar nepateikta: laikinai imama mūsų siūloma
    S = d['advice'][t]['slots']
    return [{'cardIdentifier': CI[S[p['id']]], 'captain': S[p['id']] == 'C', 'player': {'firstName': p['full'].split(' ', 1)[0], 'middleName': None, 'lastName': p['full'].split(' ', 1)[-1], 'fantasy_pts': None}} for p in d['rosters'][t]]

def matcher(d):
    allp = [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']
    by = {norm(p['full']): p for p in allp}
    def f(bp):
        full = ' '.join(x for x in (bp['firstName'], bp.get('middleName'), bp['lastName']) if x)
        for nm in (full, bp['firstName'] + ' ' + bp['lastName']):
            if norm(nm) in by: return by[norm(nm)]
        ln = norm(bp['lastName']); c = [p for p in allp if norm(p['full']).endswith(' ' + ln) and norm(p['full'])[0] == norm(bp['firstName'])[0]]
        return c[0] if len(c) == 1 else None
    return f, allp

def slot_of(ci, cap, tc):
    if ci.startswith('i'): return 'I'
    if ci == 'b-1': return 'B6'
    if ci.startswith('b'): return 'B'
    return ('T' if tc else 'C') if cap else 'S'

def mult(slot, bb): return {'T': 3, 'C': 2, 'S': 1, 'B6': 1, 'B': 1 if bb else 0.5, 'I': 0}[slot]

def build(d, raw):
    R = raw['round']; assert R == d['rounds_played'] + 1, (R, d['rounds_played'])
    site, allp = matcher(d); t2i = {m['team']: m['id'] for m in d['managers']}
    prev = {x['fantasyTeam']['title']: x['pointsTotal'] for x in raw['sc']['prev']}
    tid = {}; WC = {}; score = {}
    for x in raw['sc']['cur']:
        ft = x['fantasyTeam']; t = t2i[ft['title']]; tid[ft['id']] = t
        WC[t] = [w['identifier'] for w in ft['wildcards'] if w['fantasyRound'] == R - 1]
        score[t] = round(x['pointsTotal'] - prev[ft['title']], 2) if x['pointsTotal'] else 0.0   # kol turas neprasidėjo, BN grąžina 0, ne sezono sumą
    PP = {c for c, r in ppd(d) if r == R}; raw = dict(raw, games=[g for g in raw['games'] if g['home'] not in PP])   # nukeltos rungtynės šiame ture nevyks: žaidėjai gauna vidurkį, kurį BN įrašo kaip turo taškus
    played = {c for g in raw['games'] if g['done'] for c in (g['home'], g['away'])}
    byclub = {c: g for g in raw['games'] for c in (g['home'], g['away'])}
    teams = {}; pl = {}; ids = {}; bad = {}; own = {p['id']: t for t in d['rosters'] for p in d['rosters'][t]}
    for ftid, L in raw['lu'].items():
        t = tid[ftid]; tc = 'triple_points_captain' in WC[t]; bb = 'boost_bench' in WC[t]; rows = []; part = 0; going = False; bn = 0   # bn: BN suma pagal vietas žaidžiant, rows: pagal dabartinę sudėtį (ji lems galutinį rezultatą)
        if not L['players']: print('sudėtis dar nepateikta:', t)
        for x in L['players'] or suggested(d, t):
            p = site(x['player']); assert p, x['player']
            sl = slot_of(x['cardIdentifier'], x['captain'], tc); psl = slot_of(x['pci'], x['pcap'], tc) if x.get('pci') else sl; pts = x['player']['fantasy_pts']; done = p['club'] in played or p['club'] in PP and bool(pts)
            if own.get(p['id']) != t: print('PERSPĖJIMAS: BN sudėtyje', t, 'yra', p['name'], '(svetainėje', (own.get(p['id']) or 'laisvasis agentas') + '): pirma atnaujinti sudėtis')
            if p['club'] in PP and not done: pts = None   # vidurkis dar neskirtas
            if not done:   # rungtynės vyksta: BN komandos suma jau su daliniais taškais, svetainė juos ima tik pasibaigus
                part += round((pts or 0) * mult(psl, bb), 2); going = going or pts is not None; pts = None
            r = {'name': p['name'], 'club': p['club'], 'slot': 'C' if sl == 'T' else sl, 'pts': pts, 'counted': round((pts or 0) * mult(sl, bb), 2), 'played': done}
            if p['club'] in PP: r['ppd'] = 1
            rows.append(r); ids[(t, p['id'])] = (r, sl); bn += round((pts or 0) * mult(psl, bb), 2)
            if done and p['club'] not in PP: pl[p['id']] = [pts, t, r['slot']]
        rows.sort(key=lambda r: 'CSB6BI'.index(r['slot'][0]) + (0.5 if r['slot'] == 'B' else 0))
        cur = round(sum(r['counted'] for r in rows), 2); s = round(bn, 2)
        df = abs(s + part - score[t])
        if going and .02 < df <= 15: print('PERSPĖJIMAS: rungtynės vyksta, BN suma ir sudėtis perskaitytos ne tuo pačiu metu:', t, round(s + part, 2), score[t])
        elif df > .02: bad[t] = (round(s + part, 2), score[t])
        teams[t] = {'pts': s, 'left': sum(1 for r in rows if not r['played'] and r['slot'] != 'I' and r['club'] in byclub), 'rows': rows}
        if abs(cur - s) > .005: teams[t]['cur'] = cur   # sudėtis pakeista po žaidimo dienos: tiek jau žaidusių taškų liks galutiniame rezultate
        if tc: teams[t]['tc'] = True
        if bb: teams[t]['bb'] = True
    assert not bad, bad
    for bp in raw.get('pl', []):
        p = site(bp)
        if p and p['club'] in played and p['id'] not in pl: pl[p['id']] = [bp.get('f'), None, None]
        if p and bp.get('a') is not None and p['club'] in played: p['avg'] = round(bp['a'], 2)
    d['live'] = {'round': R, 'read': raw['read'], 'games': raw['games'], 'teams': teams, 'pl': pl}
    cards(d, WC, ids); live_odds(d, ids, WC)
    return score

def cards(d, WC, ids):
    R = d['live']['round']
    for s in d['specials']:   # ankstesnio skaitymo korta galėjo būti atšaukta: įrašoma iš naujo tik jei tebenaudojama
        if s.get('live'): d['advice'][s['team']][{'Triple Captain': 'tc', 'Bench Boost': 'bb'}[s['card']] + '_free'] = True
    d['specials'] = [s for s in d['specials'] if not s.get('live')]
    for t, w in WC.items():
        for ident, name, key in (('triple_points_captain', 'Triple Captain', 'tc'), ('boost_bench', 'Bench Boost', 'bb')):
            if ident not in w: continue
            rs = [(r, sl) for (u, _), (r, sl) in ids.items() if u == t]
            hit = [r for r, sl in rs if sl == ('T' if key == 'tc' else 'B')]
            gain = round(sum((r['pts'] or 0) * (1 if key == 'tc' else 0.5) for r in hit), 2); left = sum(1 for r in hit if not r['played'] and not r.get('ppd'))
            f = lambda v: ('%g' % v).replace('.', ',')
            d['specials'].append({'round': R, 'team': t, 'card': name, 'gain': gain, 'live': True,
                                  'note': f"{R} turas vyksta: kol kas +{f(gain)} FPTS" + (f', dar žais {left}.' if left else '.')})
            d['advice'][t][key + '_free'] = False

def live_odds(d, ids, WC, N=20000):
    """Turo likutis: sudėtys lieka tokios, kokios yra; išsibarstymas proporcingas likusiai prognozės daliai.
    Sezono likutis: kaip redo.odds (SDE, SDP, kortų planas). Prieš turą sutampa su linija prieš turą, po turo su linija po turo."""
    L = d['live']; R = L['round']; T = list(L['teams']); A = d['advice']; NREM = 38 - R
    P = {p['id']: p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}
    tot = d['totals'][str(R - 1)]; rnd = random.Random(R); W0 = [r['winner'] for r in d['rounds']]
    mean = {}; frac = {}; now = {t: L['teams'][t].get('cur', L['teams'][t]['pts']) for t in T}
    cur = d['odds']['history'][-1]['teams']
    for t in T:
        rest = 0; full = 0; wait = 0; bb = 'boost_bench' in WC[t]
        for (u, pid), (r, sl) in ids.items():
            if u != t: continue
            q = (P.get(pid) or {}).get('proj') or {}; e = (q.get('x') or 0) * mult(sl, bb); full += e
            if not r['played']:
                if r.get('ppd'): wait += e   # skirtas vidurkis žinomas: be sklaidos ir be kalibravimo
                else: rest += e
        rest *= redo.SC
        frac[t] = min(1.0, rest / max(1e-9, full * redo.SC)); mean[t] = now[t] + rest + wait
        if wait: L['teams'][t]['ppd'] = round(wait, 2)
        if not any(r['played'] for r in L['teams'][t]['rows']): mean[t] = max(mean[t], cur[t]['exp'])   # dar niekas nežaidė: sudėtį dar galima keisti
    cv = d['odds'].get('cardv', {}); win = dict.fromkeys(T, 0); top = dict.fromkeys(T, 0); nx = dict.fromkeys(T, 0); h2 = {a: {b: 0 for b in T if b != a} for a in T}
    for _ in range(N):
        u = {t: rnd.gauss(0, redo.SDP) for t in T}
        sc = {t: mean[t] + u[t] * frac[t] + rnd.gauss(0, redo.SDE) * frac[t] ** 0.5 for t in T}
        nx[max(T, key=lambda t: sc[t])] += 1; f = {}
        for t in T:
            v = tot[t] + sc[t] + sum(A[t]['per'][1:]) + u[t] * NREM + rnd.gauss(0, redo.SDE) * NREM ** 0.5
            c = cv.get(t, [redo.TC_BONUS, redo.BB_BONUS])
            f[t] = v + (c[0] if A[t].get('tc_free') else 0) + (c[1] if A[t].get('bb_free') else 0)
        o = sorted(T, key=lambda t: -f[t]); win[o[0]] += 1
        for t in o[:3]: top[t] += 1
        for i, a in enumerate(o):
            for b in o[i + 1:]: h2[a][b] += 1
    z = lambda n: [round(n / N, 4), redo.odd(n / N)]
    O = {'round': R, 'read': L['read'], 'sims': N, 'teams': {t: {'exp': round(mean[t], 1), 'next': z(nx[t]), 'win': z(win[t]), 'top3': z(top[t])} for t in T},
         'h2h': {a: {b: z(h2[a][b]) for b in h2[a]} for a in T}}
    d['livetips'] = {'round': str(R), 'odds': O}   # round tekstas: pilnas patarėjas (teams, tips) išjungtas, rodoma tik linija
    return O

def el_sim(d):
    """Eurolygos lentelės prognozė, atvirų klubų lažybų poros (sim pairs) ir klubų forma su jau įrašytais turo rezultatais. Kviesti po el_update. x5.lines (linijos prieš turą) nekeičiamos.
    Pratęsimai iš x5.otg; vykstančio turo pratęsimo protokole dar nėra, iki turo užbaigimo jo skirtumas imamas visas."""
    import el_stats
    o = {tuple(z[:3]) for z in d['x5']['otg']}; ot = {g[0] for g in d['euroleague']['games'] if (g[1], g[3], g[4]) in o}
    el_stats.clubs5(d)   # kelionės ir rezultatai po pergalės, pralaimėjimo, ilgos kelionės: iš tų pačių rungtynių kaip pergalių stulpelis
    d['x5']['sim'] = el_stats.sim(d, ot)[0]

def run(d, raw):
    """Visas gyvo turo skaičiavimas; tą patį kviečia ir tools/live_state_test.py."""
    sc = build(d, raw); n = el_update(d, {(g['home'], g['away']): (g['hs'], g['as']) for g in raw['games'] if g['done']}, raw['round'])
    if n: el_sim(d)
    redo.owners(d)   # sudėties vidurkis iš tų pačių (jau su šiuo turu) žaidėjų vidurkių
    return sc, n

if __name__ == '__main__':
    txt = open(sys.argv[1]).read(); raw = parse(txt) if txt.startswith('R|') else json.loads(txt); f = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'data.json')
    d = json.load(open(f)); sc, n = run(d, raw)
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('sutampa su BN:', sc, '| Eurolygos rezultatų įrašyta', n)
    for t, x in sorted(d['livetips']['odds']['teams'].items(), key=lambda q: -q[1]['win'][0]): print(t, d['live']['teams'][t]['pts'], x)
