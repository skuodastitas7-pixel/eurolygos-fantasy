"""Eurolygos istorijos rekordai, karjeros rekordai, legendos ir klubų pergalės iš hist/g/*.json (kviečia el_stats.history, todėl atsinaujina po kiekvieno turo).
H = hist.json, E = data-x.json elhist, H26 = hist/g/2026.json (gali būti dar neįrašytas). hist/pg žurnalai baigiasi 2026-27 m. 13 turu: šio sezono eilutes svetainė ima iš hist/g."""
import json, os, re, unicodedata, datetime
from collections import defaultdict, Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Y1 = 2026
# klubai, kurių protokolo kodas buvo nesusietas ar susietas su kitu klubu; patikrinta ranka: pavadinimas ir reguliariojo sezono taškai sutampa tiksliai
TMN = {(2004, 'AEK'): 3502, (2004, 'EST'): 3550, (2004, 'PES'): 3567, (2005, 'AEK'): 3502, (2006, 'DYN'): 6664, (2006, 'COL'): 3522, (2006, 'PAU'): 3533, (2006, 'FOR'): 5625}
FILL = (2002, 2003, 2005, 2006, 2007)   # Sofascore lentelės nebuvo (0-0) arba trūko Top 16; 21/22 anuliuotų rezultatų neliesti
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

def keys(H, G):
    """(metai, protokolo kodas) -> žaidėjo raktas (Sofascore id arba 'e' + kodas); same: senas 'e' raktas -> Sofascore id, kai sutampa gimimo data."""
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
    # legendos: visi žaidėjo profilio sezonai (tas pats kaip žaidėjo istorijos puslapyje), titulai be vykstančio sezono
    y = H['years'][-1]; car = []; F = defaultdict(float)
    for s in H['seasons'].values():
        for r in s['rows']: F[r[0]] += r[4]
    for s, p in H['players'].items():
        z = p[6]; g = sum(x[2] for x in z); f = F[int(s)]
        if g: car.append([int(s), p[0], round(f), g, round(f / g, 1), len(z), sum(bool(x[4]) and x[4] <= 10 for x in z), sum(x[4] == 1 and x[0] != y for x in z)])
    E['career'] = sorted(car, key=lambda c: -c[2])[:len(E['career'])]
