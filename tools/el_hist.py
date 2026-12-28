"""Eurolygos istorijos sezonų lentelės, rekordai, karjeros rekordai, legendos ir klubų pergalės iš hist/g/*.json (kviečia el_stats.history, todėl atsinaujina po kiekvieno turo).
Sofascore lieka tik reitingas, pozicija, ūgis, gimimo data ir nuotrauka: jo sezono sumose trūko rungtynių (00/01, 04/05, 06/07).
H = hist.json, E = data-x.json elhist, H26 = hist/g/2026.json (gali būti dar neįrašytas). hist/pg žurnalai baigiasi 2026-27 m. 13 turu: šio sezono eilutes svetainė ima iš hist/g."""
import json, math, os, re, statistics as st, unicodedata, datetime
from collections import defaultdict, Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Y1 = 2026
# klubai, kurių protokolo kodas buvo nesusietas ar susietas su kitu klubu; patikrinta ranka: pavadinimas ir reguliariojo sezono taškai sutampa tiksliai
TMN = {(2004, 'AEK'): 3502, (2004, 'EST'): 3550, (2004, 'PES'): 3567, (2005, 'AEK'): 3502, (2006, 'DYN'): 6664, (2006, 'COL'): 3522, (2006, 'PAU'): 3533, (2006, 'FOR'): 5625}
FILL = (2002, 2003, 2005, 2006, 2007)   # Sofascore lentelės nebuvo (0-0) arba trūko Top 16; 21/22 anuliuotų rezultatų neliesti
# tas pats žmogus kitu vardu (perraša, slapyvardis): protokolo raktas -> Sofascore id. Patikrinta ranka: sutampa gimimo data ir to paties klubo tų pačių sezonų
# rungtynių skaičius (arba žaidė skirtingais metais). Eilutės pabaigoje 4, kurių gimimo datos nėra arba ji skiriasi, bet vardas, klubas ir rungtynės sutampa.
# Pagal vien panašų vardą ir datą nejungti: Lavrinovičiai, Harrisonai, Kalaitzakiai yra dvyniai.
ALIAS = {'eAGK': '2870086', 'eADG': '2356313', 'eADJ': '2354379', 'e010444': '846895', 'eAIH': '2867751', 'eAKX': '817110', 'eAIP': '2869780', 'eAKN': '2870462', 'eAGT': '2870066',
         'eAGV': '2870228', 'eAYI': '2870260', 'eBGV': '861743', 'eJPD': '1462526', 'e000709': '816968', 'e000110': '817209', 'e001351': '861851', 'eJJS': '861877', 'e000956': '871366',
         'e004175': '1585283', 'e005093': '1185738', 'e001097': '1650357', 'e006399': '861563', 'e001430': '1586245', 'e005909': '861829', 'e007869': '903023', 'e011396': '1183941',
         'e008163': '1637806', 'e011626': '1557859', 'e014120': '1185774',
         '2869284': '1643510', '2869287': '1681338', '2867815': '2867681', '905929': '1566502', '1067753': '846895', '1636851': '846928', '1132145': '1640546',   # tas pats žaidėjas Sofascore dviem profiliais
         'en821119': '1178843', 'en059511': '1178648', 'en865033': '2484524', 'en213676': '2186967', 'en236183': '1180496', 'en731790': '1181226', 'en335688': '1178185', 'en502051': '1433931',   # laikini 2026 m. kodai
         'eAHA': '2354317', 'eACU': '2870256', 'eACV': '2870054', 'eAQN': '2870270'}
RF = ('sec', 'pts', 'm2', 'a2', 'm3', 'a3', 'fm', 'fa', 'drb', 'orb', 'ast', 'stl', 'tov', 'blk', 'blka', 'pf', 'fd', 'val')   # hist/g eilutės laukai nuo 1
rnd = lambda x, k=1: round(float(x) + 0.0, k)
nm = lambda s: ' '.join(sorted(re.sub(r"[.'-]", ' ', unicodedata.normalize('NFKD', s.replace('đ', 'd')).encode('ascii', 'ignore').decode().lower()).split()))
played = lambda r: r[1] > 0 or any(r[2:19])

def clubs(H, E, G):
    for (y, c), i in TMN.items(): H['gl']['tmn'][str(y)][c][1] = i
    s = H['seasons']['06/07']; s['tm'].pop('190287', None)   # „Pompea Napoli“ ir „Napoli“: tas pats klubas
    for g in s['groups']: g[1] = [266195 if i == 190287 else i for i in g[1]]
    for y in FILL + (2022,):
        lab = H['years'][y - 2000]; tm = H['seasons'][lab]['tm']; W = defaultdict(lambda: [0, 0, 0, 0])
        for g in G[y]['g']:
            if g[2] not in ('RS', 'TS'): continue
            for c, a, b in ((g[4], g[6], g[7]), (g[5], g[7], g[6])):
                w = W[str(H['gl']['tmn'][str(y)][c][1])]; w[a < b] += 1; w[2] += a; w[3] += b
        assert set(W) == set(tm), (lab, set(W) ^ set(tm))
        if y == 2022: tm['3508'][1:3] = W['3508'][:2]; continue   # Panathinaikos: Sofascore 9-23 per 32 rungtynes, tikra 11-23
        for i, w in W.items(): tm[i][1:] = w
        z = next(q for q in E['seasons'] if q['y'] == lab); b = max(tm, key=lambda i: (tm[i][1] / (tm[i][1] + tm[i][2]), tm[i][3] - tm[i][4]))
        z.update(teams=len(tm), best=[tm[b][0] or H['teams'][b][0], tm[b][1], tm[b][2]], ppg=round(sum(v[3] for v in tm.values()) / sum(v[1] + v[2] for v in tm.values()), 1))
    for S in H['seasons'].values():
        for i, t in S['tm'].items(): H['teams'].setdefault(i, [t[0], None])   # klubai be Sofascore profilio

def season_row(k, team, L, rating):
    """Žaidėjo sezono eilutė (40 stulpelių, hist.json seasons.rows) iš jo rungtynių L = [{**RF, f, win}]."""
    n = len(L); t = {q: sum(z[q] for z in L) for q in RF}; f = sum(z['f'] for z in L); dd = td = 0
    for z in L:
        q = sum(v >= 10 for v in (z['pts'], z['drb'] + z['orb'], z['ast'], z['stl'], z['blk'])); dd += q == 2; td += q >= 3
    a = lambda v: rnd(v / n, 2); I = lambda q: int(t[q])
    return [k, team, n, a(f), rnd(f), None, rating, 1, n, I('sec'), I('pts'), I('m2'), I('a2'), I('m3'), I('a3'), I('fm'), I('fa'), int(t['m2'] + t['m3']), int(t['a2'] + t['a3']), I('drb'), I('orb'), int(t['drb'] + t['orb']),
            I('ast'), I('stl'), I('blk'), I('tov'), I('pf'), I('val'), dd, td, a(t['pts']), a(t['drb'] + 1.5 * t['orb']), a(1.5 * t['ast']), a(1.5 * t['stl']), a(t['blk']), a(t['fd']),
            a(-(t['a2'] - t['m2']) - (t['a3'] - t['m3']) - (t['fa'] - t['fm']) - .5 * t['blka']), a(-1.5 * t['tov'] - 5 * sum(z['pf'] >= 5 for z in L)), a(10 * dd + 30 * td), a(sum(1.5 if z['win'] else -1.5 for z in L))]

def rank(rows, g):
    """Vieta sezone: tarp sužaidusių bent 60 % sezono rungtynių; grąžina surikiuotus."""
    q = sorted((r for r in rows if r[2] >= math.ceil(.6 * g)), key=lambda r: -r[3])
    for r in rows: r[5] = None
    for i, r in enumerate(q): r[5] = i + 1
    return q

# sezonų top 20 žaidėjai, kurių pozicijos šaltinyje nėra (įrašyta ranka)
POSX = {'eAKK': 'C', 'eAEE': 'F', 'eAFS': 'G', 'eAFD': 'F', 'eJJQ': 'C', '2264364': 'G', 'eLGX': 'F', '2867804': 'G', '2865861': 'F'}

def leaders(H, q):
    """Sezono top 20, tobula sudėtis, MVP, PIR ir reitingo lyderiai iš surikiuotų eilučių q."""
    for k, v in POSX.items():
        if k in H['players'] and not H['players'][k][1]: H['players'][k][1] = v
    P = lambda k: H['players'][str(k)]; per = lambda v, r: rnd(v / r[2]); five = []; lim = {'G': 2, 'F': 2, 'C': 1}
    for r in q:
        p = (P(r[0])[1] or '?')[0]
        if lim.get(p): lim[p] -= 1; five.append(r[0])
    top = [dict(id=r[0], n=P(r[0])[0], pos=(P(r[0])[1] or '?')[0], t=H['teams'][str(r[1])][0], g=r[2], min=rnd(r[9] / 60 / r[2]), f=r[3], ft=r[4], pts=per(r[10], r), reb=per(r[21], r), ast=per(r[22], r), stl=per(r[23], r),
                blk=per(r[24], r), tov=per(r[25], r), pir=per(r[27], r), rt=r[6], dd=r[28] + r[29], fpm=round(r[4] / (r[9] / 60), 3), rk=r[5]) for r in q[:20]]
    b = max(q, key=lambda r: r[27] / r[2]); t = max((r for r in q if r[6]), key=lambda r: r[6], default=None)
    return dict(top=top, five=five, mvp=q[0][0], pirl=[b[0], P(b[0])[0], per(b[27], b)], rtl=t and [t[0], P(t[0])[0], t[6]], top10avg=rnd(st.mean(r[3] for r in q[:10])))

def tables(H, E, G, K, same):
    """2000–2025 m. sezonų lentelės iš protokolų (reguliarusis sezonas ir Top 16): eilutės, vietos, lyderiai, žaidėjų karjeros, geriausi sezonai."""
    P = H['players']; N = H['gl']['names']; best = []; days = lambda a: (datetime.date.fromisoformat(a) - datetime.date(1970, 1, 1)).days * 86400; pid = lambda k: int(k) if k.isdigit() else k
    for a, b in same.items():   # antras to paties žaidėjo profilis: nuotrauka lieka, jei pagrindinis jos neturi
        q = P.pop(a, None)
        if q and len(P[b]) > 7 and P[b][7] is None: P[b][7] = q[7]
    for y in range(2000, Y1):
        lab = H['years'][y - 2000]; S = H['seasons'][lab]; rat = {same.get(str(r[0]), str(r[0])): r[6] for r in S['rows'] if r[6] is not None}; L = defaultdict(list); tm = {}
        for g in sorted(G[y]['g'], key=lambda g: (g[1], g[0])):
            if g[2] not in ('RS', 'TS'): continue
            for s in (0, 1):
                for r in g[10 + s]:
                    if played(r): k = K[(y, r[0])]; L[k].append(dict(zip(RF, r[1:19]), f=r[21], win=g[6 + s] > g[7 - s])); tm[k] = H['gl']['tmn'][str(y)][g[4 + s]][1]   # paskutinis klubas
        for k in L:
            if k not in P: n = N[k]; P[k] = [n[0], n[5] or '', n[1], n[2], n[3], days(n[4]) if n[4] else None, [], None]
        S['rows'] = [season_row(pid(k), tm[k], v, rat.get(k)) for k, v in L.items()]; q = rank(S['rows'], S['g']); assert {str(r[1]) for r in S['rows']} == set(S['tm']), lab
        Z = next(z for z in E['seasons'] if z['y'] == lab); Z.update(leaders(H, q), exact=True); Z.pop('cb', None)
        best += [[lab, r[0], P[str(r[0])][0], H['teams'][str(r[1])][0], (P[str(r[0])][1] or '?')[0], r[2], r[3], rnd(r[10] / r[2]), rnd(r[21] / r[2]), rnd(r[22] / r[2]), rnd(r[27] / r[2])] for r in q]
    E['best'] = sorted(best, key=lambda b: -b[6])[:30]; car = defaultdict(list)
    for lab in H['years']:
        for r in H['seasons'][lab]['rows']: car[str(r[0])].append([lab, r[1], r[2], r[3], r[5]])
    for k, p in list(P.items()):
        p[6] = car.get(k, [])
        if not p[6] and k not in H['gl']['agg']: del P[k]   # Sofascore paraiškoje buvęs, bet Eurolygoje nežaidęs
    for i, s in H['site'].items():
        c = car.get(str(s))
        if c and (i in E['site'] or c[0][0] != H['years'][-1]): E['site'][i] = [s, [[z[0], H['teams'][str(z[1])][0], *z[2:]] for z in c]]

def keys(H, G):
    """(metai, protokolo kodas) -> žaidėjo raktas (Sofascore id arba 'e' + kodas); same: panaikintas raktas -> Sofascore id, kai sutampa vardas ir gimimo data (arba ALIAS)."""
    N = H['gl']['names']; P = H['players']; K = {}; same = {}; code = {}
    for y in range(2000, Y1):
        for c, p in G[y]['pl'].items(): K[(y, c)] = code[c] = str(p[1]) if p[1] else 'e' + c
    q = G[Y1]; use = {r[0] for g in q['g'] for r in g[10] + g[11] if played(r)}; site = q['site']; by = defaultdict(set)
    def born(e, s):   # 'e' rakto ir Sofascore profilio gimimo data
        a, b = (N.get(e) or [None] * 5)[4], (P.get(s) or [None] * 6)[5]
        return None if not a or not b else abs((datetime.date.fromisoformat(a) - datetime.date(1970, 1, 1)).days * 86400 - b) < 86400 * 3
    for c in use:
        p = q['pl'][c]; s = str(H['site'].get(site.get(c, ''), '')); e = code.get(c, 'e' + c); k = str(p[1]) if len(p) > 1 and p[1] else e
        if k[0] == 'e' and s in P:
            t = born(k, s)
            if t or t is None and nm(p[0]) and set(nm(p[0]).split()) & set(nm(P[s][0]).split()):
                k = s
        by[(site.get(c) or nm(p[0]))].add(k); K[(Y1, c)] = k
    for c in use:   # laikini kodai (n...) sujungiami su tikru to paties žaidėjo kodu
        v = by[(site.get(c) or nm(q['pl'][c][0]))]; k = K[(Y1, c)]
        if len(v) > 1: K[(Y1, c)] = min(v, key=lambda k: (k[0] == 'e', k.startswith('en'), k))
    for (y, c), k in K.items():
        if y == Y1 and 'e' + c != k and 'e' + c in N: same['e' + c] = k
    names = defaultdict(list)   # visi sezonai: tas pats vardas ir gimimo data
    for s, p in P.items():
        if s.isdigit() and s not in ALIAS: names[nm(p[0])].append(s)
    for k in set(K.values()):
        if k[0] == 'e' and k not in ALIAS and k not in same and k in N:
            v = [s for s in names[nm(N[k][0])] if born(k, s)]; assert len(v) < 2, (k, v)
            if v: same[k] = v[0]
    same.update(ALIAS)
    for a in same:   # grandinės nėra: raktas veda tiesiai į galutinį
        while same[a] in same: same[a] = same[same[a]]
    day = defaultdict(set)   # klaidingas sujungimas: tą pačią dieną dviejose rungtynėse
    for y, q in G.items():
        for g in q['g']:
            for s in (0, 1):
                for r in g[10 + s]:
                    if played(r): k = K[(y, r[0])]; day[(same.get(k, k), g[1])].add((y, g[0], s))
    bad = [(k, v) for k, v in day.items() if len(v) > 1]; assert not bad, ('tą pačią dieną dviejose rungtynėse', bad[:5])
    return {i: same.get(k, k) for i, k in K.items()}, same

def records(H, E, H26):
    G = {y: json.load(open(f'{ROOT}/hist/g/{y}.json')) for y in range(2000, Y1)}; G[Y1] = H26; gl = H['gl']; clubs(H, E, G); K, same = keys(H, G)
    B = defaultdict(list); top = []
    for y, q in G.items():
        for g in q['g']:
            for s in (0, 1):
                for r in g[10 + s]:
                    if not played(r): continue
                    k = K[(y, r[0])]; B[k].append((r[21], y, g[0], r)); top.append([r[21], str(y), g[0], k, g[4 + s], g[5 - s], 1 - s, r[1], r[2], r[9] + r[10], r[11]])
                    if k not in H['players'] and k not in gl['names']: gl['names'][k] = [q['pl'][r[0]][0], '', '', None, None, None]
    top.sort(key=lambda t: (-t[0], int(t[1]), t[2])); gl['top'] = top[:100]; gl['stop'] = {str(y): [t for t in top if t[1] == str(y)][:15] for y in G}; gl['agg'] = {}
    for k, L in B.items():
        f = [z[0] for z in L]; m = max(L, key=lambda z: (z[0], -z[1], -z[2])); dd = sum(sum(v >= 10 for v in (r[2], r[9] + r[10], r[11], r[12], r[14])) >= 2 for *_, r in L)
        gl['agg'][k] = [len(L), round(sum(f), 2), sum(x >= 30 for x in f), sum(x >= 40 for x in f), sum(x >= 50 for x in f), dd, [m[0], str(m[1]), m[2]]]
    gl['same'] = same; gl['last'] = max(g[3] for g in H26['g'])
    gl['codes'] = {c: k for (y, c), k in K.items() if y == Y1 and k != str((H26['pl'][c] + [''])[1] or 'e' + c)}   # šio sezono kodai, kurių raktas kitoks nei protokole
    tables(H, E, G, K, same)
    # legendos: visi žaidėjo profilio sezonai (tas pats kaip žaidėjo istorijos puslapyje), titulai be vykstančio sezono
    y = H['years'][-1]; car = []; F = defaultdict(float)
    for s in H['seasons'].values():
        for r in s['rows']: F[str(r[0])] += r[4]
    for s, p in H['players'].items():
        z = p[6]; g = sum(x[2] for x in z); f = F[s]
        if g: car.append([int(s) if s.isdigit() else s, p[0], round(f), g, round(f / g, 1), len(z), sum(bool(x[4]) and x[4] <= 10 for x in z), sum(x[4] == 1 and x[0] != y for x in z)])
    E['career'] = sorted(car, key=lambda c: -c[2])[:len(E['career'])]
