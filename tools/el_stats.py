"""Eurolygos statistika iš oficialių protokolų: refs, onoff, x6, x5 dalys, elhist, hist.json, hist/g, adv, sofa, klubų tvarkaraštis.
Duomenys: tools/raw/el2026.json.gz {box, pbp, adv, sched, teams, sofa} (tools/el_pull.js naršyklėje, tools/raw_pack.py).
  python3 tools/el_stats.py            # perrašo data.json, data-x.json, hist.json, hist/g/2026.json
Eiga po turo: fin.py (lentelė, BN taškai, kortos), el_stats.py (kartu ir istorija, el_hist.py), redo.py, tests.py, inj_snap.py, stale.py."""
import json, os, sys, gzip, math, datetime, statistics as st, re, unicodedata
from collections import defaultdict
from el_live import el_update, ppd
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED2SITE = {'PRS': 'PBB', 'PAR': 'PAR', 'MIL': 'EA7', 'IST': 'EFS', 'PAM': 'VAL', 'MUN': 'BAY', 'ULK': 'FEN', 'RED': 'CZV', 'MAD': 'RMB', 'BES': 'BJK',
             'PAN': 'PAO', 'ZAL': 'ŽAL', 'BAS': 'BKN', 'TEL': 'MTA', 'VIR': 'VIRT', 'KBA': 'BKN', 'HTA': 'HTA'}
F = ['sec', 'pts', 'm2', 'a2', 'm3', 'a3', 'fm', 'fa', 'drb', 'orb', 'ast', 'stl', 'tov', 'blk', 'blka', 'pf', 'fd', 'val', 'st', 'pm']
def norm(s): return re.sub('[^a-z]', '', unicodedata.normalize('NFD', s.replace('ı', 'i').replace('đ', 'd').replace('ł', 'l').replace('ø', 'o').lower()).encode('ascii', 'ignore').decode())
def num(x): return float(x) if x not in ('', 'null', 'undefined') else 0.0
def rnd(x, k=1): return round(float(x) + 0.0, k)

def fpts(z, win):
    dd = sum(v >= 10 for v in (z['pts'], z['drb'] + z['orb'], z['ast'], z['stl'], z['blk']))
    return (z['pts'] + z['drb'] + 1.5 * z['orb'] + 1.5 * z['ast'] + 1.5 * z['stl'] + z['blk'] + z['fd'] - (z['a2'] - z['m2']) - (z['a3'] - z['m3'])
            - 1.5 * z['tov'] - (z['fa'] - z['fm']) - 0.5 * z['blka'] + {2: 10, 3: 30, 4: 100, 5: 100}.get(dd, 0) - (5 if z['pf'] >= 5 else 0) + (1.5 if win else -1.5))

class DB:
    """Visos rungtynės: G = [{c, r, ts, h, a, hs, as, refs, ot, pl: [{key, id, nm, side, club, opp, home, win, f, min, pos, ...statistika}]}]"""
    def __init__(s, d, raw, H26, upto=None):
        s.P = {p['id']: p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}
        s.site = H26['site']; s.NM = raw['box']['NM']; el = d['euroleague']; byn = {norm(p['full']): i for i, p in s.P.items()}
        for k, n in s.NM.items():
            if k not in s.site:
                a = n.split(', '); m = byn.get(norm((a[1] if len(a) > 1 else '') + a[0]))
                if m: s.site[k] = m
        # 14 turo kodai hist/g faile ilgai buvo sunumeruoti pagal tvarkaraštį, ne pagal protokolą, todėl klubas nustatomas iš trumpinių
        hc = {g[0]: (g[4], g[5]) for g in H26['g'] if g[3] != 14}; cnt = defaultdict(lambda: defaultdict(int))
        for b in raw['box']['BX']:
            for i in (0, 1):
                if b['c'] in hc: cnt[b['t'][i][0]][hc[b['c']][i]] += 1
        s.feed = {k: max(v, key=v.get) for k, v in cnt.items()}
        ts = {(g[1], g[3]): g for g in el['games']}
        s.pbp = {g[0]: g[1:] for g in raw['pbp']['P']}; s.ids = raw['pbp']['ids']; s.keep = raw['pbp']['keep']
        s.refn = {}; s.G = []
        for b in sorted(raw['box']['BX'], key=lambda b: b['c']):
            if upto and b['r'] > upto: continue
            cl = [FEED2SITE.get(s.feed[t[0]], s.feed[t[0]]) for t in b['t']]; g0 = ts.get((b['r'], cl[0]))
            if not g0: g0 = ts[(b['r'], cl[1])]; g0 = g0[:3] + [g0[4], g0[3], g0[6], g0[5]]   # Sofascore šeimininkus sukeitė vietomis
            assert g0[4] == cl[1], (b['c'], cl, g0)
            if (g0[5], g0[6]) != (b['t'][0][1], b['t'][1][1]): print('rezultatas skiriasi', b['c'], g0, b['t'][0][1], b['t'][1][1], [sum(num(q.split(',')[2]) for q in t[3]) for t in b['t']])
            for r in b['R']: s.refn[r[0]] = (r[1], r[2])
            g = dict(c=b['c'], r=b['r'], id=g0[0], ts=g0[2], h=cl[0], a=cl[1], hs=g0[5], as_=g0[6], refs=[r[0] for r in b['R']], ot=0, pl=[], code=[s.feed[t[0]] for t in b['t']], q=[[int(x) for x in t[2] if x] for t in b['t']])
            sec = 0
            for i, t in enumerate(b['t']):
                win = b['t'][i][1] > b['t'][1 - i][1]
                for row in t[3]:
                    q = row.split(','); z = dict(zip(F, map(num, q[1:]))); k = q[0]; sid = s.site.get(k)
                    if i == 0: sec += z['sec']
                    z.update(key=k, id=sid or '~' + s.NM[k], nm=s.NM[k], side=i, club=cl[i], opp=cl[1 - i], home=i == 0, win=win, min=z['sec'] / 60,
                             pos=s.P[sid]['pos'] if sid in s.P else None, r=b['r'], c=b['c'])
                    z['f'] = fpts(z, win) if z['sec'] > 0 else 0; g['pl'].append(z)
            g['ot'] = max(0, round((sec / 60 - 200) / 25)); s.G.append(g)
        s.R = max(g['r'] for g in s.G)
        s.by = defaultdict(list); pp = ppd(d)   # vėliau sužaistos perkeltos rungtynės: tik klubų statistikai, ne žaidėjų fantasy sumoms
        for g in s.G:
            if (g['h'], g['r']) in pp: continue
            for z in g['pl']:
                if z['sec'] > 0: s.by[z['id']].append(z)
    def pl(s, g, side=None): return [z for z in g['pl'] if z['sec'] > 0 and (side is None or z['side'] == side)]

# ---------- teisėjai ----------
reg = lambda g: 40 / (40 + 5 * g['ot'])
MET = ['f', 'pf', 'fta', 'ftf', 'G', 'F', 'C', 'fo']; LAM = 4.0
def refs(db, nxt=None):
    T = {}   # (kodas, pusė) -> metrikos
    for g in db.G:
        for i in (0, 1):
            pl = db.pl(g, i); m = dict.fromkeys(MET, 0.0)
            for z in pl:
                m['f'] += z['f']; m['pf'] += z['pf']; m['fta'] += z['fa']; m['ftf'] += z['fd'] + z['fm'] - (z['fa'] - z['fm']); m['fo'] += z['pf'] >= 5
                if z['pos']: m[z['pos']] += z['f']
            T[(g['c'], i)] = {k: v * reg(g) for k, v in m.items()}   # pratęsimas ne teisėjų nuopelnas: viskas per 40 minučių
    lg = {k: st.mean(m[k] for m in T.values()) for k in MET}
    off = defaultdict(list); de = defaultdict(list)
    for g in db.G:
        for i, (c, o) in enumerate(((g['h'], g['a']), (g['a'], g['h']))): off[c].append(T[(g['c'], i)]); de[o].append(T[(g['c'], i)])
    SO = {(c, k): (sum(m[k] for m in v), len(v)) for c, v in off.items() for k in MET}; SD = {(c, k): (sum(m[k] for m in v), len(v)) for c, v in de.items() for k in MET}
    def dv(L, c, k, own):   # klubo vidurkis be pačių rungtynių
        t, n = L[(c, k)]; n -= 1; return ((t - own) / n - lg[k]) * n / (n + EXK) if n > 0 else 0
    games = []; Y = []; hb0 = []; fb0 = []
    for g in db.G:
        a, b = T[(g['c'], 0)], T[(g['c'], 1)]; e = dict(code=g['c'], r=g['r'], h=g['h'], a=g['a'], hs=g['hs'], **{'as': g['as_']}, refs=g['refs']); y = {}
        for k in MET:
            x = sum(lg[k] + dv(SO, c, k, m[k]) + dv(SD, o, k, m[k]) for c, o, m in ((g['h'], g['a'], a), (g['a'], g['h'], b)))
            v = a[k] + b[k]; e[k] = rnd(v) if k in 'fGFC' else round(v); e[k + '_x'] = rnd(x); y[k] = v - x
        e['hb'] = round(b['pf'] - a['pf']); e['fb'] = round(a['fta'] - b['fta']); y['hb'] = e['hb']; y['fb'] = e['fb']; games.append(e); Y.append(y)
    ML = MET + ['hb', 'fb']; mhb = st.mean(y['hb'] for y in Y); mfb = st.mean(y['fb'] for y in Y)
    for y in Y: y['hb'] -= mhb; y['fb'] -= mfb
    R = sorted({r for g in db.G for r in g['refs']}); ix = {r: i for i, r in enumerate(R)}
    Z = np.zeros((len(db.G), len(R)))
    for i, g in enumerate(db.G):
        for r in g['refs']: Z[i, ix[r]] = 1
    inv = np.linalg.inv(Z.T @ Z + LAM * np.eye(len(R))); n = Z.sum(0)
    out = {r: dict(id=r, name=db.refn[r][0], c=db.refn[r][1], n=int(n[ix[r]]), e={}, raw={}, se={}) for r in R}; sd = {}
    for k in ML:
        y = np.array([q[k] for q in Y]); b = inv @ (Z.T @ y); sd[k] = rnd(y.std(), 2)
        for r in R: i = ix[r]; out[r]['e'][k] = rnd(b[i], 2); out[r]['raw'][k] = rnd((Z[:, i] @ y) / n[i], 2); out[r]['se'][k] = rnd(y.std() * math.sqrt(inv[i, i]), 2)
    avg = {i: st.mean(z['f'] for z in v) for i, v in db.by.items()}; ps = defaultdict(list); cl = defaultdict(list); pg = []; last = {}
    for g, y in zip(db.G, Y):
        for z in db.pl(g):
            last[z['id']] = (z['nm'], z['club'])
            if z['id'][0] != '~': pg.append([z['id'], g['c'], rnd(z['f']), rnd(z['min']), int(z['pf']), int(z['fa']), int(z['fd'])])
            for r in g['refs']: ps[(z['id'], r)].append(z['f'] * reg(g) - avg[z['id']])
        for i, (c, o) in enumerate(((g['h'], g['a']), (g['a'], g['h']))):
            m = T[(g['c'], i)]['f']; v = m - (lg['f'] + dv(SO, c, 'f', m) + dv(SD, o, 'f', m))
            for r in g['refs']: cl[(c, r)].append((v, (g['hs'] > g['as_']) == (i == 0)))
    return dict(lg={k: rnd(v, 2) for k, v in lg.items()}, lg_hb=rnd(mhb, 2), lg_fb=rnd(mfb, 2), sd=sd, refs=sorted(out.values(), key=lambda r: r['id']), games=games,
                psplit=[dict(p=last[i][0], t=last[i][1], ref=r, n=len(v), d=rnd(st.mean(v)), avg=rnd(avg[i]), id=i) for (i, r), v in ps.items() if len(v) >= 2 and i[0] != '~'],
                club=[dict(t=c, ref=r, n=len(v), w=sum(w for _, w in v), d=rnd(st.mean(x for x, _ in v))) for (c, r), v in cl.items() if len(v) >= 2],
                next=nxt or [], pg=pg, games_n=len(games))
EXK = 8.0   # lūkesčio traukimas link vidurkio (mažiausia paklaida 1-19 t.)

def load():
    raw = json.load(gzip.open(ROOT + '/tools/raw/el2026.json.gz')); return raw

# ---------- žaidėjų sąveika (play-by-play) ----------
EV = {'2FGM': 2, '2FGA': -1, '3FGM': 3, '3FGA': -1, 'FTM': 1, 'FTA': -1, 'D': 1, 'O': 1.5, 'AS': 1.5, 'ST': 1.5, 'TO': -1.5, 'FV': 1, 'AG': -.5, 'RV': 1}
PTS = {'2FGM': 2, '3FGM': 3, 'FTM': 1}; SHOT = {'2FGM', '2FGA', '3FGM', '3FGA'}
DBG = []
def onoff(db):
    dd = lambda: defaultdict(float)
    T = dd(); FP = dd(); SH = dd(); NET = dd(); WT = dd(); WF = dd(); WS = dd(); WN = dd(); OT = dd(); OF = dd(); AS = dd(); club = {}; bad = 0; seen = set(); ng = 0
    MT = defaultdict(set)
    for g in db.G:
        P = db.pbp.get(g['c'])
        if not P: continue
        ng += 1; side = {z['key']: z['side'] for z in g['pl']}; idn = {z['key']: z['id'] for z in g['pl']}; box = {z['key']: z['sec'] for z in g['pl']}
        on = [{z['key'] for z in g['pl'] if z['side'] == i and z['st']} for i in (0, 1)]; sec = defaultdict(float)
        for z in g['pl']:
            if z['sec'] > 0: club[z['id']] = z['club']
        def adv(dt):
            if dt <= 0: return
            for i in (0, 1):
                for a in on[i]:
                    sec[a] += dt; A = idn[a]; T[A] += dt
                    for b in on[i]:
                        if b != a: WT[(A, idn[b])] += dt
                    for b in on[1 - i]: OT[(A, idn[b])] += dt
        for q, txt in enumerate(P):
            evs = [e.split('.') for e in txt.split(' ') if e]
            if not evs: continue
            if q < 4: segs = [(600, evs)]
            else:   # pratęsimai: kiekvienas prasideda įvykiu BP
                segs = []
                for e in evs:
                    if db.keep[int(e[0])] == 'BP' or not segs: segs.append((300, []))
                    segs[-1][1].append(e)
            for start, es in segs:
                t = start; made = None
                for e in es:
                    ty = db.keep[int(e[0])]; k = db.ids[int(e[1])] if e[1] else None; c = int(e[2]) if e[2] else (t if ty not in ('EP', 'EG') else 0)
                    if c < t: adv(t - c); t = c
                    if ty in ('IN', 'OUT') and k in side: (on[side[k]].add if ty == 'IN' else on[side[k]].discard)(k); continue
                    if k not in side: continue
                    i = side[k]; A = idn[k]
                    if ty in EV:
                        v = EV[ty]; FP[A] += v; s1 = 1 if ty in SHOT else 0; SH[A] += s1
                        for b in on[i]:
                            if b != k: WF[(A, idn[b])] += v; WS[(A, idn[b])] += s1
                        for b in on[1 - i]: OF[(A, idn[b])] += v
                    if ty in PTS:
                        made = (i, A, t)
                        for j in (0, 1):
                            sg = PTS[ty] if j == i else -PTS[ty]; L = sorted(idn[b] for b in on[j])
                            for x in L: NET[x] += sg
                            for x in range(len(L)):
                                for y in range(x + 1, len(L)): WN[(L[x], L[y])] += sg
                    if ty == 'AS' and made and made[0] == i and made[1] != A and made[2] - t <= 4: AS[(A, made[1])] += 1; made = None
                adv(t)
        for k, s in box.items():
            if abs(sec[k] - s) > 60: bad += 1; DBG.append((g['c'], db.NM[k], round(sec[k]), round(s)))
    f36 = lambda f, t: f / t * 2160 if t else 0
    def eff(f1, t1, f2, t2, K): n = t1 * t2 / (t1 + t2) / 60; return (f36(f1, t1) - f36(f2, t2)) * n / (n + K)
    team = []; opp = []; duo = []
    for (a, b), t in WT.items():
        t2 = T[a] - t
        if club[a] != club[b] or t < 3600 or t2 < 2400: continue
        team.append([a, b, round(t / 60), round(t2 / 60), rnd(f36(WF[(a, b)], t)), rnd(f36(FP[a] - WF[(a, b)], t2)), rnd(eff(WF[(a, b)], t, FP[a] - WF[(a, b)], t2, 65)),
                     rnd(eff(WS[(a, b)], t, SH[a] - WS[(a, b)], t2, 65)), rnd(t / T[a], 2)])
    for (a, b), t in OT.items():
        t2 = T[a] - t
        if t < 1500 or t2 < 2400 or a[0] == '~' or b[0] == '~': continue
        opp.append([a, b, round(t / 60), rnd(f36(OF[(a, b)], t)), rnd(f36(FP[a] - OF[(a, b)], t2)), rnd(eff(OF[(a, b)], t, FP[a] - OF[(a, b)], t2, 60))])
    for (a, b), t in WT.items():
        if a < b and club[a] == club[b] and t >= 7200: duo.append([a, b, round(t / 60), rnd(WN[(a, b)] / t * 2400)])
    solo = [[a, round(t / 60), rnd(NET[a] / t * 2400), rnd(f36(FP[a], t))] for a, t in T.items() if t >= 3600]
    # rungtynės be komandos draugo
    miss = []; games = defaultdict(list)
    for g in db.G:
        for i in (0, 1): games[(g['h'], g['a'])[i]].append({z['id']: z['f'] for z in db.pl(g, i)})
    for c, L in games.items():
        ids = {k for x in L for k in x}
        for a in ids:
            if a[0] == '~': continue
            for b in ids:
                if a == b: continue
                w = [x[a] for x in L if a in x and b in x]; o = [x[a] for x in L if a in x and b not in x]
                if len(w) >= 3 and o: miss.append([a, b, len(o), rnd(st.mean(o) - st.mean(w)), rnd(st.mean(w))])
    print('sąveika: rungtynių', ng, 'nesutampančių minučių', bad)
    return dict(team=team, opp=opp, ast=[[a, b, int(n)] for (a, b), n in AS.items() if n >= 3], duo=duo, solo=solo, miss=miss, games=ng)

# ---------- FPTS pagal kategorijas ----------
def x6(db, X, km):
    CAT = ['pts', 'drb', 'orb', 'ast', 'stl', 'blk', 'fd', 'miss2', 'miss3', 'tov', 'missft', 'blka', 'bonus', 'win', 'foul5']
    def cat(z):
        dd = sum(v >= 10 for v in (z['pts'], z['drb'] + z['orb'], z['ast'], z['stl'], z['blk']))
        return dict(pts=z['pts'], drb=z['drb'], orb=1.5 * z['orb'], ast=1.5 * z['ast'], stl=1.5 * z['stl'], blk=z['blk'], fd=z['fd'], miss2=z['m2'] - z['a2'], miss3=z['m3'] - z['a3'],
                    tov=-1.5 * z['tov'], missft=z['fm'] - z['fa'], blka=-.5 * z['blka'], bonus={2: 10, 3: 30, 4: 100}.get(dd, 0), win=1.5 if z['win'] else -1.5, foul5=-5 if z['pf'] >= 5 else 0), dd
    P = {}; lg = dict.fromkeys(CAT, 0.0); N = 0
    ts = lambda L: (lambda p, a: rnd(p / (2 * a) * 100) if a else None)(sum(z['pts'] for z in L), sum(z['a2'] + z['a3'] + .44 * z['fa'] for z in L))
    day = {g['c']: datetime.datetime.fromtimestamp(g['ts'] + 7200, datetime.UTC).weekday() for g in db.G}
    for i, L in db.by.items():
        C = [cat(z) for z in L]; n = len(L); N += n
        for c, _ in C:
            for k in CAT: lg[k] += c[k]
        if i[0] == '~': continue
        wd = defaultdict(list); far = []; near = []
        for z in L:
            wd[str(day[z['c']])].append(z['f'])
            if not z['home']: (far if km.get((z['club'], z['r']), 0) >= 1500 else near).append(z['f'])
        m = lambda v: [len(v), rnd(st.mean(v)) if v else 0]; to = sum(z['tov'] for z in L)
        P[i] = dict(g=n, min=rnd(st.mean(z['min'] for z in L)), c={k: rnd(sum(c[k] for c, _ in C) / n, 2) for k in CAT}, dd=sum(q == 2 for _, q in C), td=sum(q >= 3 for _, q in C),
                    pf4=sum(z['pf'] == 4 for z in L), pf5=sum(z['pf'] >= 5 for z in L), fga=rnd(st.mean(z['a2'] + z['a3'] for z in L)), ft=[int(sum(z['fm'] for z in L)), int(sum(z['fa'] for z in L))],
                    astto=rnd(sum(z['ast'] for z in L) / to, 2) if to else None, wd={k: m(v) for k, v in wd.items()}, far=m(far), near=m(near), ts=ts(L), ts3=ts(L[-3:]))
    return dict(p=P, lg={k: rnd(v / N, 3) for k, v in lg.items()}, lt=X['lt'], n=N)

# ---------- klubai, PIR, linijos ----------
HCA, SDG, RSD = 3.0, 11.4, 2.0
phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
def ratings(games, clubs, lam=4.0):
    ix = {c: i for i, c in enumerate(clubs)}; pl = [g for g in games if g[5] is not None]; Z = np.zeros((len(pl), len(clubs))); y = np.zeros(len(pl))
    for k, g in enumerate(pl): Z[k, ix[g[3]]] = 1; Z[k, ix[g[4]]] = -1; y[k] = g[5] - g[6] - HCA
    r = np.linalg.solve(Z.T @ Z + lam * np.eye(len(clubs)), Z.T @ y); return {c: float(r[ix[c]] - r.mean()) for c in clubs}

def hav(a, b):
    la, lb = math.radians(a['lat']), math.radians(b['lat']); h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(math.radians(b['lon'] - a['lon']) / 2) ** 2
    return round(2 * 6371 * math.asin(math.sqrt(h)))

def clubs5(d):
    e = d['euroleague']; X = d['x5']['clubs']; top = sorted(e['clubs'], key=lambda c: e['clubs'][c]['pos'])[:8]; km = {}
    for c, k in X.items():
        cur = c; pt = None; seq = []; k['after_loss'] = [0, 0]; k['after_win'] = [0, 0]; k['long'] = [0, 0]; k['top8'] = [0, 0]; k['margin'] = []; prev = None
        for g in sorted((g for g in e['games'] if c in g[3:5]), key=lambda g: g[2]):
            home = g[3] == c; o = g[4] if home else g[3]; at = g[3]; D = hav(X[cur], X[at]) if cur != at else 0
            pf, pa = (g[5], g[6]) if home else (g[6], g[5]); seq.append([g[1], o, 1 if home else 0, D, X[at]['tz'] - X[cur]['tz'], rnd((g[2] - pt) / 86400) if pt else None, pf, pa]); km[(c, g[1])] = D
            if pf is not None:
                w = pf > pa; add = lambda z: (z.__setitem__(0, z[0] + w), z.__setitem__(1, z[1] + 1)); k['margin'].append(pf - pa)   # add: [pergalės, rungtynės]
                if prev is not None: add(k['after_win' if prev else 'after_loss'])
                if not home and D >= 1500: add(k['long'])
                if o in top: add(k['top8'])
                prev = w
            cur = at; pt = g[2]
        k['seq'] = seq; k['km'] = sum(s[3] for s in seq); k['trips'] = sum(1 for s in seq if s[3]); k['km_done'] = sum(s[3] for s in seq if s[6] is not None)
    d['x5']['top8'] = sorted(top); return km

def tie(ids, W, M, D):
    """Eurolygos taisyklės: pergalės tarpusavyje, tarpusavio taškų skirtumas, bendras skirtumas; kas nors atsiskyrus, likusiems pradedama iš naujo."""
    if len(ids) < 2: return ids
    for f in (lambda i: W[i, ids].sum(), lambda i: M[i, ids].sum(), lambda i: D[i]):
        v = {i: f(i) for i in ids}; q = sorted(set(v.values()), reverse=True)
        if len(q) > 1: return [z for x in q for z in tie([i for i in ids if v[i] == x], W, M, D)]
    return ids
def final4(Q, ix, cl):
    """Tikimybė patekti į Finalinį ketvertą iš tų pačių sezono simuliacijų: 7–10 vietos žaidžia įkrintamąsias (7–8, 9–10, pralaimėjęs su laimėjusiu), tada ketvirtfinaliai iki 3 pergalių (1–8, 2–7, 3–6, 4–5; namų tvarka 2-2-1).
    Atskiras atsitiktinių skaičių šaltinis, todėl kitos simuliacijos reikšmės nesikeičia."""
    rg = np.random.default_rng(404); cnt = dict.fromkeys(cl, 0)
    for q, o in Q:
        z = rg.normal(0, SDG, 23); k = iter(z); w = lambda h, a: q[h] - q[a] + HCA + next(k) > 0   # ar laimi šeimininkai
        a, b = (o[6], o[7]) if w(o[6], o[7]) else (o[7], o[6]); c = o[8] if w(o[8], o[9]) else o[9]; e = b if w(b, c) else c; s = list(o[:6]) + [a, e]
        for i in range(4):
            h, v = s[i], s[7 - i]
            if not any(ix[c] in (h, v) for c in cl): continue
            x = y = 0; j = 0
            while x < 3 and y < 3:
                if j in (0, 1, 4): t = w(h, v)
                else: t = not w(v, h)
                x += t; y += not t; j += 1
            for c_ in cl: cnt[c_] += ix[c_] == (h if x == 3 else v)
    return {c: round(v / len(Q), 3) for c, v in cnt.items()}
OTM = .7   # simuliuotas mažesnis skirtumas = pratęsimas (4,7 % rungtynių); pratęsimo taškai skirtumams neskaičiuojami
def sim(d, ot=(), n=20000):
    e = d['euroleague']; C = list(e['clubs']); r = ratings(e['games'], C); left = [g for g in e['games'] if g[5] is None]; rng = np.random.default_rng(38)
    ix = {c: i for i, c in enumerate(C)}; hi = np.array([ix[g[3]] for g in left]); ai = np.array([ix[g[4]] for g in left]); R0 = np.array([r[c] for c in C])
    w0 = np.array([e['clubs'][c]['w'] for c in C]); hw = np.zeros((20, 20)); hd = np.zeros((20, 20)); dist = np.zeros((20, 20)); W = np.zeros(20)
    for g in e['games']:
        if g[5] is not None: a, b = ix[g[3]], ix[g[4]]; w = (a, b) if g[5] > g[6] else (b, a); hw[w] += 1; m = 0 if g[0] in ot else g[5] - g[6]; hd[a, b] += m; hd[b, a] -= m
    pr = {(x['ca'], x['cb']): 0 for x in d.get('bets_open') or [] if x.get('kind') == 'el'}   # lažybos, kuris klubas baigs aukščiau: iš tų pačių simuliacijų
    F4 = [x['ca'] for x in d.get('bets_open') or [] if x.get('kind') == 'f4']; F4Q = []   # lažybos dėl Finalinio ketverto
    for _ in range(n):
        q = R0 + rng.normal(0, RSD, 20); m = q[hi] - q[ai] + HCA + rng.normal(0, SDG, len(left)); h = m > 0; m = np.where(abs(m) < OTM, 0, m); X = hw.copy(); M = hd.copy()
        X[hi, ai] += h; X[ai, hi] += ~h; M[hi, ai] += m; M[ai, hi] -= m; w = X.sum(1); W += w; D = M.sum(1)
        o = [z for x in sorted(set(w), reverse=True) for z in tie([int(i) for i in np.flatnonzero(w == x)], X, M, D)]; dist[o, np.arange(20)] += 1
        for k in pr: pr[k] += o.index(ix[k[0]]) < o.index(ix[k[1]])
        if F4: F4Q.append((q, o[:10]))
    dist /= n; out = {}; f4 = final4(F4Q, ix, F4) if F4 else None
    for c in C:
        p = dist[ix[c]]; f = lambda x: round(float(x), 3)
        out[c] = dict(r=rnd(r[c]), w=rnd(W[ix[c]] / n), top4=f(p[:4].sum()), top6=f(p[:6].sum()), pi=f(p[6:10].sum()), out=f(p[10:].sum()), first=f(p[0]), dist=[f(v) for v in p], exp_pos=rnd(sum((i + 1) * v for i, v in enumerate(p))))
    return dict(clubs=out, hca=HCA, sd=SDG, n=n, left=len(left), **({'pairs': {a + '>' + b: round(v / n, 3) for (a, b), v in pr.items()}} if pr else {}), **({'f4': f4} if f4 else {})), r

def rates(db):
    """Klubų tempas (atakos per 40 min.) ir taškai per 100 tikrų atakų iš protokolų: vienintelis šaltinis visiems puslapiams, pratęsimai neiškreipia."""
    A = defaultdict(lambda: [0.0, 0, 0, 0])
    for g in db.G:
        T = [{k: sum(z[k] for z in g['pl'] if z['side'] == i) for k in ('a2', 'a3', 'orb', 'tov', 'fa')} for i in (0, 1)]
        v = st.mean(t['a2'] + t['a3'] - t['orb'] + t['tov'] + .44 * t['fa'] for t in T)
        for c, a, b in ((g['h'], g['hs'], g['as_']), (g['a'], g['as_'], g['hs'])):
            for i, z in enumerate((v, 40 + 5 * g['ot'], a, b)): A[c][i] += z
    return {c: dict(poss=rnd(p / m * 40), ortg=rnd(f / p * 100), drtg=rnd(a / p * 100), net=rnd((f - a) / p * 100)) for c, (p, m, f, a) in A.items()}
def odd2(p): return round(1 / (min(max(p, .01), .99) * 1.06), 2)
def x5(db, d, r):
    x = d['x5']; e = d['euroleague']; R = db.R; NR = R + 1
    # tempas
    pace = {c: v['poss'] for c, v in rates(db).items()}; C = e['clubs']; pf = {c: k['pf'] / k['m'] for c, k in C.items()}; pa = {c: k['pa'] / k['m'] for c, k in C.items()}
    tot = lambda h, a: (pf[h] + pa[a] + pf[a] + pa[h]) / 2
    x['lmeta'] = dict(tsd=rnd(st.pstdev(g['hs'] + g['as_'] - tot(g['h'], g['a']) for g in db.G)), lgpace=rnd(st.mean(pace.values())), pace=pace, lg=rnd(e['league_ppg']))
    L = []
    for g in sorted((g for g in e['games'] if g[1] == NR), key=lambda g: g[2]):
        h, a = g[3], g[4]; sp = r[h] - r[a] + HCA; ph = phi(sp / SDG)
        L.append(dict(id=g[0], h=h, a=a, ts=g[2], sp=rnd(sp), tot=rnd(tot(h, a)), ph=round(ph, 3), close=round(phi((5 - sp) / SDG) - phi((-5 - sp) / SDG), 3),
                      blow=round(1 - phi((19.5 - sp) / SDG) + phi((-19.5 - sp) / SDG), 3), pace=rnd((pace[h] + pace[a]) / 2), oh=odd2(ph), oa=odd2(1 - ph)))
    x['lines'] = L
    # staigmenos, pratęsimai, rekordai
    up = []
    for g in db.G:
        sp = r[g['h']] - r[g['a']] + HCA; hw = g['hs'] > g['as_']
        if (sp > 0) != hw: up.append([g['r'], g['h'], g['a'], g['hs'], g['as_'], rnd(abs(sp)), round(phi(-abs(sp) / SDG), 3)])
    x['upsets'] = sorted(up, key=lambda u: -u[5])[:8]
    x['otg'] = [[g['r'], g['h'], g['a'], g['hs'], g['as_'], g['ot']] for g in db.G if g['ot']]; ot = defaultdict(int)
    for g in db.G:
        if g['ot']: ot[g['h']] += 1; ot[g['a']] += 1
    x['ot'] = dict(ot); tr = lambda g: [g['id'], g['r'], g['ts'], g['h'], g['a'], g['hs'], g['as_']]
    x['trec'] = dict(hi=tr(max(db.G, key=lambda g: max(g['hs'], g['as_']))), lo=tr(min(db.G, key=lambda g: min(g['hs'], g['as_']))), marg=tr(max(db.G, key=lambda g: abs(g['hs'] - g['as_']))))
    x['box_games'] = len(db.G)
    # PIR
    nm = lambda i: db.P[i]['full'] if i in db.P else ' '.join(w.title() for w in reversed(i.lstrip('~').split(', ')))
    idn = lambda i: i if i[0] != '~' else None
    A = {i: (len(L), st.mean(z['val'] for z in L), st.mean(z['f'] for z in L), st.mean(z['min'] for z in L), (db.P.get(i) or {}).get('club') or L[-1]['club']) for i, L in db.by.items()}
    row = lambda i: [idn(i), nm(i), A[i][4], A[i][0], rnd(A[i][1]), rnd(A[i][2]), rnd(A[i][3])]
    q = [i for i, a in A.items() if a[0] >= 5 and a[3] >= 10]; X = np.array([A[i][1] for i in q]); Y = np.array([A[i][2] for i in q]); k, c0 = np.polyfit(X, Y, 1)
    gap = sorted(q, key=lambda i: A[i][2] - c0 - k * A[i][1]); g8 = lambda i: row(i) + [rnd(A[i][2] - c0 - k * A[i][1])]
    rounds = {}
    for rr in range(1, R + 1):
        zs = [z for g in db.G if g['r'] == rr for z in db.pl(g)]; w = lambda z: [idn(z['id']), nm(z['id']), z['club'], int(z['val']), rnd(z['f'])]
        rounds[str(rr)] = [w(max(zs, key=lambda z: (z['val'], z['f']))), w(max(zs, key=lambda z: (z['f'], z['val'])))]
    allz = [z for L in db.by.values() for z in L]; rec = {}
    for key, fn in dict(pts=lambda z: z['pts'], reb=lambda z: z['drb'] + z['orb'], ast=lambda z: z['ast'], stl=lambda z: z['stl'], blk=lambda z: z['blk'], pir=lambda z: z['val'], f=lambda z: z['f']).items():
        z = max(allz, key=lambda z: (fn(z), -z['r'])); v = fn(z); rec[key] = [idn(z['id']), nm(z['id']), z['club'], z['r'], rnd(v) if v % 1 else int(v)]
    x['pir'] = dict(mvp=[row(i) for i in sorted((i for i in A if A[i][0] >= 5), key=lambda i: -A[i][1])[:25]], rounds=rounds, corr=round(float(np.corrcoef(X, Y)[0, 1]), 3), k=round(float(k), 3), c0=round(float(c0), 3),
                    over=[g8(i) for i in gap[::-1][:10]], under=[g8(i) for i in gap[:10]], recs=rec)
    ro = defaultdict(list)
    for i, L in db.by.items():
        c = (db.P.get(i) or {}).get('club') or L[-1]['club']; L = [z for z in L if z['club'] == c]   # dabartinis klubas: išvykęs nebepriklauso rotacijai
        if i[0] != '~' and L: ro[c].append([i, len(L), int(sum(z['st'] for z in L)), rnd(st.mean(z['min'] for z in L)), {str(z['r']): rnd(z['min']) for z in L}, round(sum((z['st'] + z['min'] / 1000) * .5 ** (R - z['r']) for z in L), 4)])   # svoris startiniam penketui: atspėta 3,66 iš 5, pagal sezono startus 3,21
    x['rotation'] = {c: sorted(v, key=lambda z: -z[3]) for c, v in ro.items()}

def injuries(d):
    PP = ppd(d); R = d['rounds_played']; lost = defaultdict(float); miss = defaultdict(int); pl = []
    for p in [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]:
        on = lambda r: p['pts'][r] is not None and p['min'][r] != 0   # 0 min. = nežaidė
        av = [p['pts'][r] for r in range(R) if on(r)]
        if not av: continue
        a = st.mean(av); L = [[r + 1, p['own'][r]] for r in range(R) if p['own'][r] and not on(r) and ((p.get('cl') or {}).get(str(r + 1), p['club']), r + 1) not in PP]
        for _, o in L: lost[o] += a; miss[o] += 1
        if L: pl.append([p['id'], len(L), rnd(a * len(L)), L])
    n0 = len(d['x5']['inj']['players'])
    d['x5']['inj'] = dict(lost={k: rnd(v) for k, v in lost.items()}, miss=dict(miss), players=sorted(pl, key=lambda z: -z[2])[:n0])
    KW = [('Šlaunies', 'šlaun'), ('Blauzdos', 'blauzd'), ('Čiurnos', 'čiurn'), ('Achilo', 'achil'), ('Kelio', r'keli[oų]\b|kryžmin|menisk'), ('Po operacijos', 'operacij'), ('Liga', r'\blig[aos]|virus|karščiav'), ('Pilvo', 'pilvo'),
          ('Pėdos', 'pėdos|pado|kulno'), ('Piršto', 'piršt'), ('Galvos', 'galvos|smegen|nosies|akies|veido'), ('Peties', 'peties'), ('Nugaros', 'nugar'), ('Rankos', 'riešo|rankos|plaštak|alkūn|dilbio'), ('Kirkšnies', 'kirkšn|kluben|kluber|klubo sąnar|dubens'), ('Raumens', 'raumen')]
    cnt = defaultdict(int)
    for e in d['injuries']['entries']:
        t = (e.get('lt') or '').lower(); cnt[next((n for n, k in KW if re.search(k, t)), 'Nenurodyta')] += 1
    d['x5']['injt'] = sorted(cnt.items(), key=lambda z: -z[1]); d['x5']['injt'] = [list(z) for z in d['x5']['injt']]

# ---------- klubų tvarkaraštis: tas pats varžovo ir aikštės poveikis kaip žaidėjų prognozėse ----------
def club_sched(d, fac):
    """fac: (varžovo daugiklis {klubas: x}, namų, išvykos daugiklis) iš model3."""
    opp, hf, af = fac; e = d['euroleague']; NR = d['rounds_played'] + 1; e['home_factor'] = round(hf, 4); e['away_factor'] = round(af, 4); e['next_round'] = NR
    for c, k in e['clubs'].items():
        k['def'] = round(opp.get(c, 1), 4); k['next'] = []
        for g in sorted((g for g in e['games'] if NR <= g[1] < NR + 5 and c in g[3:5]), key=lambda g: g[1]):
            home = g[3] == c; o = g[4] if home else g[3]; k['next'].append([g[1], o, 1 if home else 0, round(opp.get(o, 1) * (hf if home else af), 4)])
        v = [q[3] - 1 for q in k['next']]; k['ease3'] = round(st.mean(v[:3]), 4) if v else 0; k['ease5'] = round(st.mean(v), 4) if v else 0

# ---------- istorija (hist.json, elhist, hist/g) ----------
POSN = {'G': 0, 'F': 1, 'C': 2}
def sofa_ids(db, raw, H, H26):
    """protokolo kodas -> Sofascore id; reitingai {id: [reitingai]}"""
    rat = defaultdict(list); nm = {}
    for ev, S in raw['sofa'].items():
        for side in S:
            for p in side:
                nm[norm(p[1])] = p[0]; nm[norm(' '.join(reversed(p[1].split())))] = p[0]
                if p[2]: rat[p[0]].append(p[2])
    out = {}
    for k, n in db.NM.items():
        v = (H26['pl'].get(k) or ['', ''])[1]; s = H['site'].get(db.site.get(k, ''))
        a = n.split(', '); out[k] = int(v) if str(v).isdigit() else s or nm.get(norm(''.join(reversed(a))))
    used = set(out.values())   # likusius randa pagal pavardę ir sekundes tose pačiose rungtynėse
    for g in db.G:
        pool = [p for side in raw['sofa'].get(str(g['id']), []) for p in side if p[0] not in used]
        for z in g['pl']:
            if z['sec'] > 0 and not out.get(z['key']):
                for p in pool:
                    if any(len(w) > 3 and norm(w) in norm(p[1]) for w in re.split(r'[ ,-]+', z['nm'].split(',')[0])) and abs(p[3] - z['sec']) < 45: out[z['key']] = p[0]; used.add(p[0])
    return out, rat

el_name = lambda n: ' '.join(w.title() for w in reversed(n.split(', ')))
def history(db, d, raw, H, E, H26):
    import el_hist
    sid, rat = sofa_ids(db, raw, H, H26); S = H['seasons']['26/27']; R = db.R; e = d['euroleague']; old = {r[0]: r for r in S['rows']}
    c2t = {}
    for r in S['rows']:   # klubo Sofascore id
        pass
    nm2id = {v[0]: int(k) for k, v in H['teams'].items()}; tmid = {}
    names = {norm(k['short']): c for c, k in e['clubs'].items()}
    votes = defaultdict(lambda: defaultdict(int))
    inv = {v: k for k, v in sid.items() if v}
    for r in S['rows']:
        k = inv.get(r[0]); i = db.site.get(k) or ('~' + db.NM[k] if k else None)
        if i in db.by: votes[db.by[i][-1]['club']][r[1]] += 1
    tmid = {c: max(v, key=v.get) for c, v in votes.items()}; assert len(set(tmid.values())) == 20
    rows = []
    for i, L in db.by.items():
        s = sid.get(L[-1]['key'])
        if not s or str(s) not in H['players']:   # dar be Sofascore profilio: raktas kaip rungtynių žurnale (el_hist.keys)
            c = L[-1]['key']; q = H26['pl'].setdefault(c, [el_name(L[-1]['nm']), '']); q[1] = q[1] or str(s or ''); k = q[1] or el_hist.ALIAS.get('e' + c, 'e' + c); H['players'].setdefault(k, [el_name(L[-1]['nm']), L[-1]['pos'] or '', '', '', None, None, [], None]); s = int(k) if k.isdigit() else k
        p = db.P.get(i); L = [dict(z, f=p['pts'][z['r'] - 1]) if p and len(p['pts']) >= z['r'] and p['pts'][z['r'] - 1] is not None else z for z in L]   # FPTS kaip BasketNews ir rungtynių žurnale
        rows.append(el_hist.season_row(s, tmid[L[-1]['club']], L, rnd(st.mean(rat[s]), 2) if rat.get(s) else None))
    q = el_hist.rank(rows, R)
    S['rows'] = rows; S['g'] = R; S['tm'] = {str(tmid[c]): [H['teams'][str(tmid[c])][0], k['w'], k['l'], k['pf'], k['pa']] for c, k in e['clubs'].items()}
    y = '26/27'
    for r in rows:
        p = H['players'][str(r[0])]; ent = [y, r[1], r[2], r[3], r[5]]; p[6] = [q for q in p[6] if q[0] != y] + [ent]
    for i in db.by:
        s = sid.get(db.by[i][-1]['key'])
        if i[0] != '~' and s and str(s) in H['players']: H['site'].setdefault(i, s)
    # elhist
    bt = min(e['clubs'], key=lambda c: e['clubs'][c]['pos']); bk = e['clubs'][bt]; E['seasons'][-1].update(el_hist.leaders(H, q), g=R, best=[H['teams'][str(tmid[bt])][0], bk['w'], bk['l']], ppg=rnd(e['league_ppg']))
    # hist/g: visi šio sezono turai iš naujausių protokolų (anksčiau 1–13, 15–18 turai likdavo be vėlesnių oficialių pataisų), FPTS kaip BasketNews
    PL = {}
    for g in db.G:
        rr = []
        for i in (0, 1):
            rr.append([])
            for z in g['pl']:
                if z['side'] != i: continue
                p = db.P.get(z['id']); bn = p['pts'][g['r'] - 1] if p and z['sec'] > 0 and len(p['pts']) >= g['r'] else None; fv = bn if bn is not None else rnd(z['f'], 2)
                rr[i].append([z['key']] + [int(z[k]) for k in F[:18]] + [int(z['st']), int(z['pm']), fv])
                if z['key'] not in H26['pl']: H26['pl'][z['key']] = [el_name(z['nm']), str(sid.get(z['key']) or '')]
        PL[g['c']] = (g, rr)
    G = [[c, datetime.datetime.fromtimestamp(g['ts'], datetime.UTC).strftime('%Y-%m-%d'), 'RS', g['r'], g['code'][0], g['code'][1], g['hs'], g['as_'], g['q'][0], g['q'][1], rr[0], rr[1]] for c, (g, rr) in PL.items()]
    H26['g'] = sorted(G, key=lambda x: x[0]); use = {r[0] for g in G for r in g[10] + g[11]}; H26['pl'] = {k: v for k, v in H26['pl'].items() if k in use}   # be nebenaudojamų laikinų kodų
    el_hist.records(H, E, H26)
    return sid, rat, tmid

def fix_schedule(d, raw):
    """Šeimininkai, laikai ir protokolų kodai pagal oficialų Eurolygos tvarkaraštį."""
    T = {'ZAL': 'ŽAL', 'VBC': 'VAL', 'KBA': 'BKN', 'FBT': 'FEN', 'VIR': 'VIRT', 'MIL': 'EA7'}; o = {}; e = d['euroleague']; moved = []; swp = []
    for c, r, a, b, ts in raw['sched']: a, b = T.get(a, a), T.get(b, b); o[(r, frozenset((a, b)))] = (a, b, ts, c)
    for g in e['games']:
        a, b, ts, c = o[(g[1], frozenset(g[3:5]))]
        if a != g[3]:
            g[3:7] = [a, b, g[6], g[5]]; swp.append(g); print('šeimininkai', g); bb = e['best'].get(str(g[0])); bb and bb.reverse()
        if abs(ts - g[2]) >= 86400 * 2 and g[5] is None: moved.append([g[0], g[1], g[2], a, b, ts])
        if ts != g[2]: print('laikas', g[:5], ts - g[2]); g[2] = ts
        if g[5] is not None: e['bx'][str(g[0])] = c
    for g in swp:   # Sofascore perkeitė ir pačius įvykius: tas pats klubų dvejetas, kitas turas
        for q in swp:
            if q[1] > g[1] and {q[3], q[4]} == {g[3], g[4]} and str(q[0]) in raw['sofa'] and str(g[0]) not in raw['sofa']:
                bx = e['bx'].pop(str(g[0]), None); g[0], q[0] = q[0], g[0]; e['best'].pop(str(q[0]), None)
                if bx: e['bx'][str(g[0])] = bx
    old = {z[0]: z for z in d['x5'].get('postponed') or []}
    for m in moved: old[m[0]] = m
    fin = {g[0] for g in e['games'] if g[5] is not None}; d['x5']['postponed'] = [z for z in old.values() if z[0] not in fin]
    for c, k in e['clubs'].items():
        res = []
        for g in sorted((g for g in e['games'] if c in g[3:5] and g[5] is not None), key=lambda g: g[1]):
            h = g[3] == c; res.append([g[1], g[4] if h else g[3], 1 if h else 0, g[5] if h else g[6], g[6] if h else g[5]])
        k['results'] = res; sp = lambda v: [len(v), sum(x[3] > x[4] for x in v), sum(x[3] < x[4] for x in v), sum(x[3] for x in v), sum(x[4] for x in v)]
        old5 = (k['m'], k['w'], k['l'], k['pf'], k['pa']); k['m'], k['w'], k['l'], k['pf'], k['pa'] = sp(res); k['home'] = sp([x for x in res if x[2]]); k['away'] = sp([x for x in res if not x[2]])
        assert old5 == (k['m'], k['w'], k['l'], k['pf'], k['pa']), (c, old5)
    pl = [g for g in e['games'] if g[5] is not None]; e['league_ppg'] = round(sum(g[5] + g[6] for g in pl) / len(pl) / 2, 2)

def late(d, raw):
    """Vėliau sužaistos perkeltos rungtynės: atsiradus protokolui, rezultatas įrašomas į klubų lentelę (žaidėjų fantasy taškai jau skirti fin.py)."""
    T = {'ZAL': 'ŽAL', 'VBC': 'VAL', 'KBA': 'BKN', 'FBT': 'FEN', 'VIR': 'VIRT', 'MIL': 'EA7'}; pp = ppd(d); bx = {b['c']: b for b in raw['box']['BX']}
    for c, r, a, b, ts in raw['sched']:
        a, b = T.get(a, a), T.get(b, b)
        if c not in bx or (a, r) not in pp or r > d['rounds_played']: continue
        G = [g for g in d['euroleague']['games'] if g[1] == r]; g = next(g for g in G if {g[3], g[4]} == {a, b})
        if g[5] is not None: continue
        s = {a: int(bx[c]['t'][0][1]), b: int(bx[c]['t'][1][1])}; res = {(q[3], q[4]): (q[5], q[6]) for q in G if q[5] is not None}; res[(g[3], g[4])] = (s[g[3]], s[g[4]]); el_update(d, res, r); print('perkeltų rungtynių rezultatas', g)

def adv_sum(v, al, L):
    """BasketNews pažangi statistika klubą pakeitusiam: viena eilutė iš abiejų klubų. Per rungtynes skaičiuojami dydžiai sveriami rungtynėmis, dalys minutėmis, taiklumas iš protokolų."""
    n = [r[3] for r in v]; w = [r[3] * (r[15][0] or 0) for r in v]; out = v[0][:3] + [sum(n)]
    for i in range(4, 16):
        g = n if i in (4, 14, 15) else w; x = sum((r[i][0] or 0) * q for r, q in zip(v, g)) / sum(g)
        if i == 6 and L: x = 100 * sum(z['pts'] for z in L) / (2 * sum(z['a2'] + z['a3'] + .44 * z['fa'] for z in L))
        x = rnd(x, 0 if i in (6, 7, 8, 9, 12) else 1); o = [r[i][0] or 0 for r in al if r[1] != v[0][1]]
        out.append([int(x) if x == int(x) and i in (6, 7, 8, 9, 12) else x, 1 + sum(q < x if i == 12 else q > x for q in o)])
    return out

def ratings_adv(db, d, raw, rat, sid):
    P = db.P; e = d['euroleague']; A = defaultdict(list)
    for r in raw['adv']: A[norm(r[1][0])].append(r)
    pir = {i: sum(z['val'] for z in L) / len(L) for i, L in db.by.items()}; up = lambda x: float(Decimal(repr(x)).quantize(Decimal('0.1'), ROUND_HALF_UP))
    keys = ['pir', 'usg', 'ts', 'ast', 'oreb', 'dreb', 'stl', 'blk', 'tov', 'net', 'fd', 'sec']; m = ns = 0
    for p in P.values():
        v = A.get(norm(p['full']), []); r = adv_sum(v, raw['adv'], db.by.get(p['id'])) if len(v) > 1 else v[0] if v else None; p['adv'] = None
        if r:
            m += 1; v = {k: r[4 + i] for i, k in enumerate(keys)}
            p['adv'] = dict(gp=r[3], **{k: v[k][0] for k in keys}, rank={k: v[k][1] for k in ('pir', 'usg', 'ts', 'net', 'ast', 'oreb', 'dreb', 'tov')})
            if p['id'] in pir: p['adv']['pir'] = up(pir[p['id']]); p['adv']['rank']['pir'] = 1 + sum(x > pir[p['id']] for x in pir.values())   # PIR iš protokolų: visame žaidėjo puslapyje tas pats skaičius
        L = db.by.get(p['id']); s = sid.get(L[-1]['key']) if L else None; p['sofa'] = None
        if L: ns += 1; p['sofa'] = dict(g=len(L), s=int(sum(z['st'] for z in L)), r=rnd(st.mean(rat[s]), 2) if rat.get(s) else None, sr=[z['r'] for z in L if z['st']])
    TN = {'panathinaikos': 'PAO', 'barcelona': 'BAR', 'czvezda': 'CZV', 'partizan': 'PAR', 'virtus': 'VIRT', 'zalgiris': 'ŽAL', 'real': 'RMB', 'eaarmani': 'EA7', 'olympiacos': 'OLY', 'besiktas': 'BJK', 'efes': 'EFS', 'fenerbahce': 'FEN', 'hapoel': 'HTA',
          'maccabi': 'MTA', 'valencia': 'VAL', 'asvel': 'ASV', 'baskonia': 'BKN', 'bayern': 'BAY', 'paris': 'PBB', 'dubai': 'DUB'}; TT = {}
    for r in raw['teams']['o']: TT[TN[norm(r[0])]] = (r[1], dict(zip(['poss', 'ortg', 'drtg', 'pts', 'pts_opp', 'ts', 'ts_opp', 'tov_opp', 'oreb', 'dreb'], r[2:])))
    own = rates(db); rk = lambda k, s=-1: {c: i + 1 for i, c in enumerate(sorted(own, key=lambda c: s * own[c][k]))}; rks = dict(poss=rk('poss'), ortg=rk('ortg'), drtg=rk('drtg', 1), net=rk('net'))
    for c, (g, v) in TT.items():
        e['clubs'][c]['adv'] = dict(gp=g, **{**{k: q[0] for k, q in v.items()}, **own[c]}, rank=dict(tov_opp=v['tov_opp'][1], **{k: q[c] for k, q in rks.items()}))
    mm = lambda k: rnd(st.mean(v[k] for v in own.values()))
    d['adv_meta'].update(lg=dict(poss=mm('poss'), ortg=mm('ortg'), drtg=mm('drtg')), matched=m, qual=len(A), through=db.R, sofa=ns)

def best(db, d, raw, sid):
    inv = {}
    for k, s in sid.items():
        if s and k in db.site: inv[s] = db.site[k]
    e = d['euroleague']
    home = {str(g[0]): g for g in e['games']}
    for ev, S in raw['sofa'].items():
        B = []
        for side in S:
            p = max(side, key=lambda p: p[2]); B.append([p[1], p[4], p[5], p[6], p[2], inv.get(p[0])])
        g = home[ev]   # Sofascore pusės gali būti sukeistos
        pts = sum(p[4] for p in S[0])
        if pts != g[5] and pts == g[6]: B.reverse()
        e['best'][ev] = B

BS = ('pts', 'orb', 'drb', 'ast', 'stl', 'blk', 'tov', 'pf', 'val', 'm2', 'a2', 'm3', 'a3', 'fm', 'fa')   # p.bs = [rungtynės, sekundės] + BS, ta pati tvarka kaip index.html BSK
def players(db):
    """Iš protokolų: p.bs = sezono sumos (tik rungtynės, kuriose buvo aikštėje), p.cl = {turas: klubas} tik klubą keitusiems, turams iki dabartinio klubo.
    Neregistruotas turas priskiriamas ankstesniam klubui iki pirmo naujo klubo protokolo, o jei tokio dar nėra – dabartiniam."""
    cl = defaultdict(dict)
    for g in db.G:
        for z in g['pl']: cl[z['id']][g['r']] = z['club']
    for i, p in db.P.items():
        L = db.by.get(i, [])
        if L or p.get('bs'): p['bs'] = [len(L), int(sum(z['sec'] for z in L))] + [int(sum(z[k] for z in L)) for k in BS]
        p.pop('cl', None); c = {}; cur = next((v for _, v in sorted(cl[i].items())), None); last = max(cl[i], default=0)
        for r in range(1, db.R + 1):
            cur = cl[i].get(r, cur) if r <= last else p.get('club')
            if cur and cur != p.get('club') and p.get('club'): c[str(r)] = cur
        if c: p['cl'] = c

def main():
    D = lambda f: json.load(open(os.path.join(ROOT, f)))
    def W(o, f): json.dump(o, open(os.path.join(ROOT, f), 'w'), ensure_ascii=False, separators=(',', ':'))
    d, x, H, H26, raw = D('data.json'), D('data-x.json'), D('hist.json'), D('hist/g/2026.json'), load()
    late(d, raw); fix_schedule(d, raw); db = DB(d, raw, H26); assert db.R == d['rounds_played'], (db.R, d['rounds_played'])
    bad = [(p['id'], g['r'], p['pts'][g['r'] - 1], z['f']) for g in db.G for z in db.pl(g) for p in [db.P.get(z['id'])] if p and p['pts'][g['r'] - 1] is not None and abs(p['pts'][g['r'] - 1] - z['f']) > .01]
    no = [(p['id'], g['r']) for g in db.G for z in db.pl(g) for p in [db.P.get(z['id'])] if p and p['pts'][g['r'] - 1] is None]
    print('BN ir protokolo FPTS skiriasi', len(bad), bad[:20]); print('žaidė, bet BN taškų nėra', len(no), no[:10])
    km = clubs5(d); d['x5']['sim'], r = sim(d, {g['id'] for g in db.G if g['ot']}); x5(db, d, r); injuries(d)
    x['refs'] = refs(db, x['refs'].get('next')); x['onoff'] = onoff(db); x['x6'] = x6(db, x['x6'], km)
    sid, rat, _ = history(db, d, raw, H, x['elhist'], H26); ratings_adv(db, d, raw, rat, sid); best(db, d, raw, sid); players(db)
    W(d, 'data.json'); W(x, 'data-x.json'); W(H, 'hist.json'); W(H26, 'hist/g/2026.json')
if __name__ == '__main__': main()
