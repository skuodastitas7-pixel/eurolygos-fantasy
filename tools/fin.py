"""Turo užbaigimas: BN taškai, sudėtys, kortos, lentelė, protokolai. Vienas scenarijus visiems turams (anksčiau fin19a-e).
  python3 tools/fin.py TURAS raw.json [data.json]     # neatitikimas sustabdo (assert), tada data.json nekeičiamas
raw = {sc: {'R-2': [...], 'R-1': [...]}, lu: {fantasyTeamId: {players}}, pl: [žaidėjai: vardas, fantasy_pts, a], bx: {kodas: {teams: [{team, tot, pl}]}}}
bx pl eilutė: ['PAVARDĖ, VARDAS', numeris, 'min:sek', pts, orb, drb, ast, stl, blk, tov, pf, val, m2, a2, m3, a3, fm, fa] (m2, a2 = tik dvitaškiai, be tritaškių; ta pati tvarka kaip el_stats.BS). Galutines p.bs sumas perrašo el_stats.py iš protokolų.
(BN turai skaičiuojami nuo 0). Prognozes, patarimus, kortų planą, koeficientus ir praėjusių turų vertinimą po to perskaičiuoja redo.py, Eurolygos statistiką ir hist/g – el_stats.py."""
import json, sys, os, re, statistics, unicodedata, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from el_live import el_update, inj_status, ppd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = {'triple_points_captain': ('Triple Captain', 'tc'), 'boost_bench': ('Bench Boost', 'bb')}
BXC = {'HAPOEL IBI TEL AVIV': 'HTA', 'ARMANI OLIMPIA MILAN': 'EA7', 'ANADOLU EFES ISTANBUL': 'EFS', 'VALENCIA BASKET': 'VAL', 'FC BAYERN MUNICH': 'BAY', 'PARIS BASKETBALL': 'PBB', 'FENERBAHCE TARFIN ISTANBUL': 'FEN',
       'CRVENA ZVEZDA MERIDIANBET BELGRADE': 'CZV', 'REAL MADRID': 'RMB', 'FC BARCELONA': 'BAR', 'BESIKTAS FUZUL ISTANBUL': 'BJK', 'PANATHINAIKOS AKTOR ATHENS': 'PAO', 'ZALGIRIS KAUNAS': 'ŽAL', 'DUBAI BASKETBALL': 'DUB',
       'KOSNER BASKONIA VITORIA-GASTEIZ': 'BKN', 'MACCABI RAPYD TEL AVIV': 'MTA', 'VIRTUS BOLOGNA': 'VIRT', 'PARTIZAN MOZZART BET BELGRADE': 'PAR', 'OLYMPIACOS PIRAEUS': 'OLY', 'LDLC ASVEL VILLEURBANNE': 'ASV'}
half = lambda r: 1 if r <= 19 else 2
lt = lambda v: ('%g' % round(v, 2)).replace('.', ',')
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace('.', '').replace("'", '').replace('-', ' ').replace(',', ' ')
    return re.sub(r'\s+(jr|ii|iii|iv)$', '', re.sub(r'\s+', ' ', s).strip())
def secs(m): a, b = (m if m and ':' in m else '0:0').split(':'); return int(a) * 60 + int(b)

def matcher(al):
    by = {norm(p['full']): p for p in al}
    def f(b):
        for n in (' '.join(x for x in (b['firstName'], b.get('middleName'), b['lastName']) if x), b['firstName'] + ' ' + b['lastName']):
            if norm(n) in by: return by[norm(n)]
        c = [p for p in al if norm(p['full']).endswith(' ' + norm(b['lastName'])) and norm(p['full'])[0] == norm(b['firstName'])[0]]
        return c[0] if len(c) == 1 else None
    return f

def lineups(d, raw, R, site):
    """Sudėtys ir kortos iš BN; komandos taškų suma turi sutapti su BN."""
    t2i = {m['team']: m['id'] for m in d['managers']}; pt = lambda k: {t2i[x['fantasyTeam']['title']]: x['pointsTotal'] for x in raw['sc'][str(k)]}
    a, b = pt(R - 2) if R > 1 else dict.fromkeys(t2i.values(), 0), pt(R - 1); score = {t: round(b[t] - a[t], 2) for t in b}; tid = {}; WC = {}; LU = {}
    for x in raw['sc'][str(R - 1)]:
        ft = x['fantasyTeam']; t = tid[ft['id']] = t2i[ft['title']]; WC[t] = [w['identifier'] for w in ft['wildcards'] if w['fantasyRound'] == R - 1]
        assert len(WC[t]) < 2 and set(WC[t]) <= set(CARD), ('kortos', t, WC[t])
    for i, L in raw['lu'].items():
        t = tid[i]; tc = 'triple_points_captain' in WC[t]; bb = 'boost_bench' in WC[t]; rows = []
        for x in L['players']:
            ci = x['cardIdentifier']; p = site(x['player']); assert p, ('sudėties žaidėjo nėra svetainėje', t, x['player']['firstName'], x['player']['lastName'])
            sl = 'I' if ci[0] == 'i' else 'B6' if ci == 'b-1' else 'B' if ci[0] == 'b' else ('T' if tc else 'C') if x['captain'] else 'S'; v = x['player']['fantasy_pts']
            rows.append({'name': p['name'], 'slot': sl, 'pts': v, 'counted': round((v or 0) * {'T': 3, 'C': 2, 'S': 1, 'B6': 1, 'B': 1 if bb else .5, 'I': 0}[sl], 2), 'club': x['player']['team']['team']['abbreviation'], 'pos': p['pos'], '_id': p['id']})
        rows.sort(key=lambda r: ('T', 'C', 'S', 'B6', 'B', 'I').index(r['slot'])); LU[t] = rows
        assert len({r['_id'] for r in rows}) == 13 and sum(r['slot'] in 'CT' for r in rows) == 1, ('sudėtis', t, len(rows)); s = round(sum(r['counted'] for r in rows), 2); assert abs(s - score[t]) <= .01, ('komandos taškai nesutampa su BN', t, s, score[t])
        if a[t]: assert abs(a[t] - d['totals'][str(R - 1)][t]) <= .01, ('bendri taškai prieš turą nesutampa su BN', t, a[t], d['totals'][str(R - 1)][t])
    assert set(LU) == set(d['rosters']), set(d['rosters']) - set(LU)
    return LU, score, WC

def boxes(raw, al, n=10):
    """Protokolų eilutės pagal svetainės žaidėją; no = protokole yra, svetainėje nėra."""
    O = {}; no = []; res = {}
    for c, b in raw['bx'].items():
        cl = [BXC[t['team']] for t in b['teams']]; res[tuple(cl)] = tuple(t.get('tot') for t in b['teams'])
        for club, t in zip(cl, b['teams']):
            for r in t['pl']:
                assert r[3] == 2 * r[12] + 3 * r[14] + r[16], ('protokolo eilutė: taškai nelygūs 2×m2 + 3×m3 + fm (ar m2 be tritaškių?)', r)
                last, first = [x.strip() for x in r[0].split(',', 1)] if ',' in r[0] else (r[0], '')
                q = [p for p in al if p['club'] == club and norm(p['full']).endswith(norm(last))]
                if len(q) > 1: q = [p for p in q if norm(p['full'])[0] == norm(first)[:1]]
                if len(q) != 1: q = [p for p in al if norm(p['full']) == norm(first + ' ' + last)]
                if len(q) == 1: O[q[0]['id']] = r
                elif secs(r[2]): no.append((r[0], club))
    assert len(raw['bx']) == n and len({c for k in res for c in k}) == 2 * n, ('protokolų', len(raw['bx']))
    return O, no, res

def specials(d, LU, WC, R):
    """Panaudotos kortos iš BN įrašo, nauda iš sudėties; gyvo turo įrašai pakeičiami. Laisvos kortos: kitas turas ir jo sezono pusė."""
    d['specials'] = [s for s in d['specials'] if s['round'] != R and not s.get('live')]; P = {p['id']: p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}
    for t in sorted(WC):
        for w in WC[t]:
            nm, k = CARD[w]; rs = [r for r in LU[t] if r['slot'] == ('T' if k == 'tc' else 'B')]; g = round(sum((r['pts'] or 0) * (1 if k == 'tc' else .5) for r in rs), 2)
            assert not any(s['team'] == t and s['card'] == nm and half(s['round']) == half(R) for s in d['specials']), ('korta panaudota antrą kartą per pusę sezono', t, nm)
            note = f"Kapitonas {P[rs[0]['_id']]['name']}: {lt(rs[0]['counted'])} FPTS, iš jų papildomai {lt(g)}." if k == 'tc' else f'Papildomai atnešė {lt(g)} FPTS.'
            d['specials'].append({'round': R, 'team': t, 'card': nm, 'note': note, 'gain': int(g) if g == int(g) else g})
    N = R + 1
    for t, A in d['advice'].items():
        for nm, k in CARD.values():
            fr = N <= 38 and not any(s['team'] == t and s['card'] == nm and half(s['round']) == half(N) for s in d['specials'])
            A[k + '_free'] = fr; d['cardplan'][t].update({k + '1': fr and half(N) == 1, k + '2': fr if half(N) == 2 else True})

def finish(d, raw, R):
    assert d['rounds_played'] == R - 1, ('užbaigtas turas', d['rounds_played']); al = [p for v in d['rosters'].values() for p in v] + d['free_agents']; site = matcher(al)
    LU, score, WC = lineups(d, raw, R, site); BN = {p['id']: r for r in raw['pl'] for p in [site(r)] if p}; PPD = {c for c, r in ppd(d) if r == R}; ho = {(g[3], g[4]) for g in d['euroleague']['games'] if g[1] == R and g[3] not in PPD}; BOX, no, res = boxes(raw, al, len(ho))   # PPD: perkeltų rungtynių klubai, jų protokolo dar nėra, turo FPTS skiria BN
    CL = {p['id']: p['club'] for p in al}; slot = {r['_id']: (t, r) for t, L in LU.items() for r in L}; own = {p['id']: t for t, v in d['rosters'].items() for p in v}
    bad = [i for i in own if slot.get(i, [0])[0] != own[i]] + [i for i in slot if i not in own]; assert not bad, ('sudėtys svetainėje ir BN skiriasi (mainai po turo?)', bad)
    bad = [i for i, r in BOX.items() if secs(r[2]) and (BN.get(i) or {}).get('fantasy_pts') is None]; assert not bad, ('žaidė, bet BN taškų nėra', bad)
    bad = [i for i, r in BN.items() if r['fantasy_pts'] is not None and i not in BOX and CL[i] not in PPD]; assert not bad, ('BN taškai yra, protokole nerasta', bad, no)
    bad = [(i, r['pts'], (BN.get(i) or {}).get('fantasy_pts')) for i, (t, r) in slot.items() if i in BN and r['pts'] != BN[i]['fantasy_pts']]; assert not bad, ('taškai sudėtyje ir žaidėjų sąraše skiriasi', bad)
    for p in al:
        assert all(len(p[k]) == R - 1 for k in ('pts', 'own', 'slot', 'cnt', 'min')), (p['id'], 'turų skaičius')
        b = BN.get(p['id']); r = BOX.get(p['id']); v = b['fantasy_pts'] if b else None; pp = p['club'] in PPD
        if pp and v is not None: p.setdefault('ppd', {})[str(R)] = v   # skirti taškai: komandai skaičiuojasi (lineups, cnt), bet tai ne žaistos rungtynės, todėl pts ir min lieka tušti
        if pp: v = None
        s = secs(r[2]) if r else 0; z = slot.get(p['id'], (None, {}))[1]
        p['pts'].append(v); p['min'].append(round(s / 60, 1) if s else 0 if v is not None else None); p['own'].append(own.get(p['id'])); p['slot'].append(z.get('slot')); p['cnt'].append(z.get('counted'))
        q = [x for x in p['pts'] if x is not None]; p['gp'] = len(q); p['total'] = round(sum(q), 2)
        if b and b['a'] is not None and not p.get('ppd'): p['avg'] = round(b['a'], 2)
        elif q: p['avg'] = round(statistics.mean(q), 2)
        if s: p['bs'] = [x + y for x, y in zip(p.get('bs') or [0] * 17, [1, s] + r[3:18])]
        if (p.get('proj') or {}).get('x') is not None and not pp:
            h = p.setdefault('ph', [])
            if not h or h[-1][0] != R: h.append([R, p['proj']['x']])
    for t, L in LU.items(): d['lineups'][t][str(R)] = [{k: v for k, v in r.items() if k != '_id'} for r in L]
    order = sorted(score, key=lambda t: -score[t]); pl = {t: i + 1 for i, t in enumerate(order)}; prize = d['prize_per_round']
    d['rounds'].append({'round': R, 'winner': order[0], 'winner_score': score[order[0]], 'last': order[-1], 'last_score': score[order[-1]], 'prize': prize, 'places': pl, 'scores': score})
    tot = d['totals'][str(R)] = {t: round(d['totals'][str(R - 1)][t] + score[t], 2) for t in score}; so = sorted(tot, key=lambda t: -tot[t]); d['history'].append({'round': R, 'order': so})
    old = {s['id']: s['pos'] for s in d['standings']}; wins = {t: sum(r['winner'] == t for r in d['rounds']) for t in tot}
    d['standings'] = [{'id': t, 'pos': i + 1, 'move': old[t] - i - 1, 'total': tot[t], 'gap': round(tot[so[0]] - tot[t], 2), 'round': score[t], 'round_place': pl[t], 'wins': wins[t], 'prize': wins[t] * prize} for i, t in enumerate(so)]
    d['full_rounds'].append(R); d['rounds_played'] = R; L = d['leaders']; sr = d['score_records']
    if L[-1]['id'] == so[0]: L[-1]['to'] = R
    else: L.append({'from': R, 'to': R, 'id': so[0]})
    if score[order[0]] > sr['high']['pts']: sr['high'] = {'pts': score[order[0]], 'round': R, 'id': order[0]}
    if score[order[-1]] < sr['low']['pts']: sr['low'] = {'pts': score[order[-1]], 'round': R, 'id': order[-1]}
    for m in d['managers']:
        t = m['id']; q = [r['places'][t] for r in d['rounds']]; sc = [r['scores'][t] for r in d['rounds']]; bi = max(range(len(sc)), key=lambda i: sc[i])
        m.update(avg_place=round(statistics.mean(q), 2), top3=sum(x <= 3 for x in q), seconds=q.count(2), lasts=q.count(len(tot)), wins=wins[t], avg_score=round(statistics.mean(sc), 2), best_round=d['rounds'][bi]['round'], best_score=sc[bi])
    specials(d, LU, WC, R)
    # BN pataisyti praeities taškai: BN vidurkis turi sutapti su turų taškais
    bad = [(p['name'], BN[p['id']]['a'], round(statistics.mean(q), 3)) for p in al if (BN.get(p['id']) or {}).get('a') is not None for q in [[x for x in p['pts'] if x is not None]] if q and min(abs(BN[p['id']]['a'] - statistics.mean(w)) for w in (q, q + list((p.get('ppd') or {}).values()))) > .006]; assert not bad, ('BN vidurkis nesutampa su turų taškais: pataisyk ankstesnių turų pts', bad)
    # kas žaidė (turi minučių), tas sveikas; sąrašo ref keičia tik naujas traumų sąrašas; ekspertų patarimų faktas; koeficientų istorijos laimėtojas; Eurolygos rezultatai, jei jų dar nėra
    P = {p['id']: p for p in al}; I = d['injuries']; I['entries'] = [e for e in I['entries'] if e.get('kind') == 'season' or e.get('id') not in P or not P[e['id']]['min'][R - 1]]; k = {e.get('id') for e in I['entries']}
    for p in al:
        if p.get('inj') and p['id'] not in k: p['inj'] = None
        p['status'] = inj_status(p)
    if PPD: d['x5'].setdefault('ppd_r', {})[str(R)] = sorted(PPD)
    X = d['expert']
    if X.get('round') == R:
        for q in X['picks']: q['act'] = P[q['id']]['pts'][R - 1] if q['id'] in P else None
        X['pending'] = False
    H = [h for h in d['odds']['history'] if h['before'] == R]; assert len(H) == 1, 'nėra koeficientų prieš turą'; H[0]['winner'] = order[0]
    res = {(k if k in ho else k[::-1]): (v if k in ho else v[::-1]) for k, v in res.items()}; assert set(res) == ho, set(res) ^ ho; assert all(v[0] and v[1] for v in res.values()), 'protokoluose nėra rezultatų'; el_update(d, res, R)
    d['live'] = d['livetips'] = None; d['updated'] = datetime.date.today().isoformat(); d['euroleague']['read'] = d['updated']
    print('po', R, 'turo:', [(s['id'], s['round'], s['total'], s['move']) for s in d['standings']]); print('kortos:', [(s['team'], s['card'], s['gain']) for s in d['specials'] if s['round'] == R], '| protokoluose, bet ne svetainėje:', no)

if __name__ == '__main__':
    f = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, 'data.json'); d = json.load(open(f)); finish(d, json.load(open(sys.argv[2])), int(sys.argv[1]))
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
