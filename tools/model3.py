"""Prognozių modelis v7 (atkurtas 2026-12-24).
Mokomas iš hist/g/<metai>.json (Eurolygos reguliarusis sezonas, BN FPTS).
Naudojimas:
  python3 tools/model3.py bt          # istorinis testas (be 2023-2025 sezonų mokymo)
  python3 tools/model3.py bt19        # šio sezono testas: prognozė prieš 19 turą iš 1-18 turų
  python3 tools/model3.py apply       # perskaičiuoja proj visiems data.json žaidėjams
"""
import json, sys, math, re, statistics, glob, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from el_live import ppd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'hist', 'g')
FALLBACK = 12.0   # pagrindas, kai nėra praėjusio sezono
CKS = (4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26)

def load(y):
    return json.load(open(os.path.join(H, f'{y}.json')))

def season_logs(y):
    """pid -> list of (round, fpts, min, home, opp) RS only, sorted."""
    g = load(y); L = {}
    for x in g['g']:
        if x[2] != 'RS': continue
        r, hm, aw = x[3], x[4], x[5]
        for side, tm, op, home in ((10, hm, aw, 1), (11, aw, hm, 0)):
            for p in x[side]:
                if p[1] is None or p[1] <= 0: continue
                L.setdefault(p[0], []).append((r, p[-1], p[1] / 60, home, op, tm))
    for k in L: L[k].sort()
    return L

def season_avgs(y):
    try: L = season_logs(y)
    except FileNotFoundError: return {}
    return {k: (statistics.mean(v[1] for v in g), len(g)) for k, g in L.items() if len(g) >= 3}

def feats(games, prev, prev2):
    """games: played games so far (round, fpts, min, ...)."""
    n = len(games); f = [g[1] for g in games]; m = [g[2] for g in games]
    a = statistics.mean(f); mm = statistics.mean(m)
    f5 = statistics.mean(f[-5:]); m3 = statistics.mean(m[-3:])
    pa = prev[0] if prev else None; pa2 = prev2[0] if prev2 else None
    prior = pa if pa is not None else (pa2 if pa2 is not None else min(FALLBACK, a))
    w = n / (n + 3)
    sh = w * a + (1 - w) * prior
    return [1.0, sh, f5 - a, (m3 - mm) * (a / max(mm, 1)), (pa if pa is not None else sh) - sh,
            1.0 if pa is not None else 0.0, a * min(n, 30) / 30,
            mm, sh * sh / 30, (pa2 if pa2 is not None else sh) - sh, statistics.mean(f[-10:]) - a], dict(a=a, mm=mm, f5=f5, n=n, sh=sh, m3=m3)

def rows_for(y, avg_prev, avg_prev2):
    L = season_logs(y); X = []; Y = []; A = []
    for pid, g in L.items():
        for k in CKS:
            past = [x for x in g if x[0] <= k]; fut = [x for x in g if x[0] > k]
            if len(past) < 1 or len(fut) < 3: continue
            fv, info = feats(past, avg_prev.get(pid), avg_prev2.get(pid))
            X.append(fv); Y.append(statistics.mean(x[1] for x in fut)); A.append(info['a'])
    return X, Y, A

def dataset(years):
    X = []; Y = []; A = []; S = []
    for y in years:
        x, yy, a = rows_for(y, season_avgs(y - 1), season_avgs(y - 2))
        X += x; Y += yy; A += a; S += [y] * len(x)
    return np.array(X), np.array(Y), np.array(A), np.array(S)

def fit(X, Y, lam=1.0):
    I = np.eye(X.shape[1]); I[0, 0] = 0
    return np.linalg.solve(X.T @ X + lam * I, X.T @ Y)

def backtest():
    yrs = list(range(2016, 2026))
    X, Y, A, S = dataset(yrs)
    out = []
    for ty in (2023, 2024, 2025):
        tr = S != ty; te = S == ty
        w = fit(X[tr], Y[tr])
        p = X[te] @ w
        out.append((ty, round(float(np.mean(np.abs(A[te] - Y[te]))), 2), round(float(np.mean(np.abs(p - Y[te]))), 2), round(float(np.mean(p - Y[te])), 2), int(te.sum())))
    print('sezonas, vidurkio MAE, modelio MAE, nuokrypis, n'); [print(o) for o in out]
    w = fit(X, Y); print('svoriai', [round(v, 3) for v in w], 'n', len(Y))
    return w, out, len(Y)

# ---------- per-round factors ----------
def home_factor(years):
    h = []; a = []
    for y in years:
        for pid, g in season_logs(y).items():
            if len(g) < 10: continue
            m = statistics.mean(x[1] for x in g)
            if m < 5: continue
            h += [x[1] / m for x in g if x[3]]; a += [x[1] / m for x in g if not x[3]]
    return statistics.mean(h), statistics.mean(a)

def opp_factors(y, upto=None, k=20):
    """Club code -> multiplier of FPTS allowed vs player's own average, shrunk by k games."""
    L = season_logs(y); r = {}
    for pid, g in L.items():
        gg = [x for x in g if upto is None or x[0] <= upto]
        if len(gg) < 3: continue
        m = statistics.mean(x[1] for x in gg)
        if m < 5: continue
        for x in gg: r.setdefault(x[4], []).append(x[1] - m)
    lg = statistics.mean([v for vs in r.values() for v in vs]) if r else 0
    out = {}
    for c, vs in r.items():
        games = len(vs) / 11
        d = (statistics.mean(vs) - lg) * games / (games + k)
        out[c] = d   # additive FPTS, scaled later as share of 13
    return out

FEED2SITE = {'PRS': 'PBB', 'PAR': 'PAR', 'MIL': 'EA7', 'IST': 'EFS', 'PAM': 'VAL', 'MUN': 'BAY', 'ULK': 'FEN', 'RED': 'CZV',
             'MAD': 'RMB', 'BES': 'BJK', 'PAN': 'PAO', 'ZAL': 'ŽAL', 'BAS': 'BKN', 'TEL': 'MTA', 'VIR': 'VIRT'}

# ---------- current season ----------
ST_P = {'out': 0.0, 'doubtful': 0.25, 'unknown': 0.5, 'probable': 0.85}

INJ_P = {'out': 0.0, 'doubtful': 0.25, 'uncertain': 0.5, 'expected': 0.85, 'ready': 0.85, 'game-time': 0.5}   # Ready: 12-20 t. žaidė 30 iš 41 (be 13 t. 28 iš 33), todėl kaip Expected (tools/ready_test.py, 2026-12-30)

def inj_p(e):
    return INJ_P.get((e.get('status') or '').lower())

# Tikimybė žaisti pagal tai, kiek klubo turų iš eilės žaidėjas praleido (šio sezono 1-19 t., 5345 atvejai, 2026-12-25):
# 1 t. 0,47, 2 t. 0,29, 3 t. 0,20, 4-5 t. 0,21, 6-9 t. 0,11, 10+ t. 0,10, nė karto nežaidęs 0,08
MISS_P = {1: 0.47, 2: 0.29, 3: 0.20, 4: 0.21, 5: 0.21}
def miss_p(k, ever):
    if not ever: return 0.08
    if k <= 0: return None
    return MISS_P.get(k, 0.11 if k < 10 else 0.10)

# Vietinė lyga tarp praleisto ir kito Eurolygos turo (Sofascore, 1396 atvejai, 1-19 t.): po 1 praleisto turo kitame žaidė 58 %, jei žaidė vietinėje lygoje,
# 32 %, jei nežaidė; po 2-3 31/15 %, 4-5 35/6 %, 6+ 15/5 %. Daugikliai sušvelninti (k = 40). Mažiau nei 10 min. nieko nereiškia (14 % iš 100).
DOM_F = {1: (1.25, 0.8), 2: (1.36, 0.8), 3: (1.36, 0.8), 4: (1.5, 0.6), 5: (1.5, 0.6)}
def dom_f(dom, pid, ks, NR):
    if not dom or dom.get('r') != NR or pid not in dom['e'] or ks < 1: return 1.0
    m = dom['e'][pid]; f = DOM_F.get(ks, (1.6, 0.75))
    return f[0] if m >= 10 else f[1] if m == 0 else 1.0

def on_court(p, r):
    """Ar iš tikrųjų žaidė: nuo 9 turo BN paraiškoje buvusiam, bet nežaidusiam rašo 0 FPTS ir 0 min."""
    m = p.get('min') or []
    return p['pts'][r - 1] is not None and (len(m) < r or m[r - 1] is None or m[r - 1] > 0)

def club_rounds(p, R, clubr, done=()):
    """Turai iki R, kuriuose žaidėjas galėjo žaisti: dabartinio klubo rungtynės, be turų, kai jo tuometinio klubo (p.cl) rungtynės buvo nukeltos."""
    return sorted(x for x in clubr.get(p['club'], ()) if x <= R and ((p.get('cl') or {}).get(str(x), p['club']), x) not in done)

def missed_streak(p, R, clubr, on=on_court, done=()):
    rs = club_rounds(p, R, clubr, done)
    k = 0
    for r in reversed(rs):
        if not on(p, r): k += 1
        else: break
    ever = any(on(p, r) for r in rs)
    return k, ever

def inj_later(e, k, r):
    """availability for round r (k rounds after next) for an injury entry."""
    kind = e.get('kind'); back = e.get('back'); lt = e.get('lt') or ''
    if kind == 'season': return 0.0
    m = re.search(r'grįžti tikimasi (\d+)[–-](\d+) ture', lt)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return 0.0 if r < a else (0.5 if r <= b else ret_p(1, r - b + 1))
    if 'trenerio sprendimas' in lt: return 0.2
    if isinstance(back, int): return ret_p(1, r - back + 1) if r >= back else 0.0   # nuo grįžimo turo žaidžia ne iš karto (41 atvejis: spėta 93 %, žaidė 63 %; log-loss 1,02 -> 0,58)
    if 'apie mėnesį' in lt: return 0.0 if k < 3 else ret_p(1, k - 2)
    if kind == 'indefinite': return 0.0 if k < 4 else 0.6
    if kind == 'roster': return 0.3
    return 0.93

# Grįžimas po praleistų turų (1-19 t., tools/LOG.md 2026-12-27): tikimybė žaisti po k+1 turo, padalyta iš sveikų žaidėjų tikimybės tame pačiame horizonte.
# Anksčiau jau po turo buvo duodama 93 %. Testas į priekį (8-18 t.): log-loss 1,54 -> 0,67, prognozuota 43 %, žaidė 43 %.
RET = {1: (.59, .67, .72, .76, .77, .82, .85), 2: (.42, .53, .60, .62, .69, .73, .75), 4: (.32, .38, .46, .50, .52, .54, .55), 6: (.18, .26, .30, .32, .33, .34, .35)}
def ret_p(ks, k):
    c = RET[1 if ks <= 1 else 2 if ks <= 3 else 4 if ks <= 5 else 6]; return round(0.93 * c[min(k, len(c)) - 1], 3)

# Laisvojo agento, žaidusio paskutiniame ture, tikimybė žaisti vėlesniuose turuose pagal sužaistų klubo rungtynių dalį (<50, 50-80, 80-99 %, visos).
# Lentelė iš 2021-2025 m., testas šio sezono 6-19 t. (tools/later_test.py): prieš 93 % log-loss -0,09 (SE 0,007). Komandų žaidėjams nepasitvirtino, jiems 93 %.
FA_P = (.63, .762, .847, .902)
def fa_p(share): return FA_P[0 if share < .5 else 1 if share < .8 else 2 if share < .99 else 3]

# Rungtynės, perkeltos už to turo paskutinės dienos: ką tame ture gauna klubo žaidėjai. 'avg' = sezono vidurkis (BasketNews taip darė 2025-26 m. 30 ture), 'zero' = 0, 'full' = lyg rungtynės vyktų.
# Su 'avg' nėra varžovo, aikštės, sklaidos ir tikimybės žaisti. PRIELAIDA: vidurkį gauna ir traumuotas (BasketNews taisyklė to atskirai nenurodo).
PPD_RULE = 'avg'
LOCK = {}   # d.injuries.lock = {r: turas, p: {id: [tikimybė, prognozė, minučių daugiklis, žaidė 0/1]}}: rašo tools/lock.py turo eigoje, galioja tik tam turui
PK = {}   # tikimybė žaisti kiekviename likusiame ture (kortų planui; į data.json nerašoma)
def project(d, NR=None, w=None, cut=None, verbose=True):
    """Recompute proj for all players. cut = use only rounds <= cut (for backtest)."""
    R = d['rounds_played'] if cut is None else cut
    NR = R + 1
    yrs = list(range(2016, 2026))
    if w is None:
        X, Y, A, S = dataset(yrs); w = fit(X, Y)
    hf, af = home_factor(range(2021, 2026))
    g26 = load(2026); site = g26.get('site', {}); rev = {v: k for k, v in site.items()}
    p1 = season_avgs(2025); p2 = season_avgs(2024)
    opp = {FEED2SITE.get(c, c): v for c, v in opp_factors(2026, upto=R).items()}
    G = d['euroleague']['games']
    sched = {}
    for gm in G:
        r = gm[1]
        if r < NR: continue
        sched.setdefault((gm[3], r), []).append((1, gm[4])); sched.setdefault((gm[4], r), []).append((0, gm[3]))
    PP = ppd(d) if PPD_RULE != 'full' else set(); DONE = ppd(d)
    inj = {e['id']: e for e in d['injuries']['entries'] if e.get('id')}
    lo = d['injuries'].get('lock') or {}; lock = lo['p'] if cut is None and lo.get('r') == NR else {}; LOCK.clear(); LOCK.update(lock)
    clubr = {}
    for gm in G:
        if gm[1] <= R and (gm[6] is not None or (gm[3], gm[1]) in DONE): clubr.setdefault(gm[3], set()).add(gm[1]); clubr.setdefault(gm[4], set()).add(gm[1])
    allp = [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']
    res = {}; mine = {p['id'] for t in d['rosters'] for p in d['rosters'][t]}
    for p in allp:
        free = p['id'] not in mine if cut is None else not (p.get('own') or [None] * R)[R - 1]
        pts = p['pts'][:R]; mins = (p.get('min') or [None] * R)[:R]
        games = [(i + 1, v, mins[i] or 0, 0, None, None) for i, v in enumerate(pts) if v is not None]
        pid = rev.get(p['id'])
        prev = p1.get(pid); prev2 = p2.get(pid)
        if not games:
            e = (prev[0] * 0.9) if prev else 6.0
            info = dict(a=None, mm=0, f5=None, n=0, m3=0)
        else:
            fv, info = feats(games, prev, prev2)
            e = float(np.array(fv) @ w)
            e = max(e, 0.0)
        # availability next round
        LR = R   # paskutinis turas, kai tuometinis jo klubas žaidė (nukeltų rungtynių turas praleidžiamas)
        while LR > 1 and ((p.get('cl') or {}).get(str(LR), p['club']), LR) in DONE: LR -= 1
        played_last = LR >= 1 and on_court(p, LR) if len(p['pts']) >= LR else False
        zero = not played_last and LR >= 1 and len(p['pts']) >= LR and p['pts'][LR - 1] is not None   # paraiškoje, bet 0 min.
        ie = inj.get(p['id']) if cut is None else None   # istoriniame teste šiandienos traumų sąrašas nenaudojamas
        if cut is None and not ie and p.get('inj'):   # BN būsena be ataskaitos įrašo (pvz. perėjo į kitą klubą)
            LT2EN = {'Nežais': 'Out', 'Abejotinas': 'Doubtful', 'Neaišku': 'Uncertain', 'Tikėtina': 'Expected', 'Pasiruošęs': 'Ready'}
            ie = dict(p['inj'], status=LT2EN.get(p['inj'].get('status'), 'Uncertain'))
        lk = lock.get(p['id'])   # klubas vykstančio turo rungtynes jau sužaidė: to turo prognozė lieka kaip prieš jas, vėlesni turai skaičiuojami jau žinant, ar žaidė
        def next_p(ms, played_last, zero, NR=NR, dom=d.get('dom')):   # tikimybė žaisti kitame ture
            pn = None; chronic = False
            if ie:
                pn = inj_p(ie)
                if cut is None and ie.get('status') in ('Uncertain', 'Doubtful') and p.get('club'):
                    ks, ever = ms; mp = miss_p(ks, ever)
                    if mp is not None: mp *= dom_f(dom, p['id'], ks, NR)
                    chronic = mp is not None and mp <= 0.11
                    lt = ie.get('lt') or ''
                    if re.search(r'grįžti tikimasi (\d+)[–-](\d+) ture', lt):
                        pn = inj_later(ie, 0, NR); mp = None; chronic = False
                    else:
                        chronic = chronic and ('trenerio sprendimas' in lt or not ever)
                        if ie['status'] == 'Uncertain': pn = mp if mp is not None else 0.7   # žaidė praėjusį turą, būsena neaiški: 16-19 t. žaidė 14 iš 19
                        else: pn = min(0.25, mp) if mp is not None else 0.25
                if ie.get('kind') == 'season': pn = 0.0
                if isinstance(ie.get('back'), int): pn = INJ_P['ready'] if ie['back'] == NR and ie.get('status') == 'Ready' else ret_p(1, NR - ie['back'] + 1) if ie['back'] <= NR else 0.0   # Ready su grįžimo turu = jau rungtynių dvyliktuke
            if pn is None and cut is not None and not played_last:
                pn = miss_p(*ms) or 0.08   # teste vietoj traumų sąrašo: praleistų turų serija
            if pn is None:
                if played_last: pn = 1.0
                elif not ms[1]: pn = miss_p(*ms)   # šiemet nė karto nežaidęs: kitame ture žaidė 7 % (n 1085), vėlesniuose 10-22 %
                elif zero: pn = miss_p(*ms) * (dom_f(dom, p['id'], ms[0], NR) if cut is None else 1)   # po 0 min. kitame ture žaidė 39 % (n 152)
                elif games:
                    # nėra traumų sąraše: po 1 praleisto turo kitame žaidė 20 iš 39, po 2+ 1 iš 21 (14-18 t. sąrašai iš git istorijos)
                    ks = ms[0]; pn = (0.5 if ks <= 1 else 0.1) * (dom_f(dom, p['id'], ks, NR) if cut is None else 1)
                else: pn = 0.0
            return pn, chronic
        ms = missed_streak(p, R, clubr, done=DONE) if p.get('club') else (1, True); pn, chronic = next_p(ms, played_last, zero)
        # minučių perskirstymui: serija pagal įrašus kaip iki 0 min. taisyklės, nes jos poveikis draugų minutėms prognozę blogino (LOG 12-28)
        was = lambda q, r: q['pts'][r - 1] is not None
        pm = round(next_p(missed_streak(p, R, clubr, was, DONE) if p.get('club') else (1, True), played_last or zero, False)[0], 2)
        if lk:   # kaip po turo: serija jau su vykstančio turo rungtynėmis
            ms = (0, True) if lk[3] else (ms[0] + 1, ms[1]); played_last = bool(lk[3]); zero = False; pn, chronic = next_p(ms, played_last, False, NR + 1, None)
        rr = []; oppl = []; pks = PK[p['id']] = []
        av = round((p.get('avg') if cut is None else statistics.mean(g[1] for g in games) if games else 0) or 0, 2)   # teste vidurkis tik iš turų iki cut
        hp = 0.93 if not free or not games else fa_p(len(games) / max(1, len(club_rounds(p, R, clubr, DONE))))   # sveiko žaidėjo tikimybė vėlesniuose turuose
        def later_ie(ie, k, r):
            v = inj_later(ie, k, r); lt = ie.get('lt') or ''; st = ie.get('status')
            if v == 0.93: v = hp
            fixed = ie.get('kind') not in ('short', 'indefinite') or ie.get('kind') == 'indefinite' and st not in ('Uncertain', 'Doubtful') or isinstance(ie.get('back'), int) or 'apie mėnesį' in lt or re.search(r'grįžti tikimasi \d', lt)
            if fixed or st in ('Ready', 'Expected') and played_last: return v
            if not ms[1]: return 0.15
            if 'trenerio sprendimas' in lt and ms[0] >= 4: return 0.2
            if pn == 0: return miss_p(ms[0] + 1, True) if k == 1 else ret_p(ms[0] + 1, k - 1)   # kitą turą tikrai praleis, todėl serija jau vienu ilgesnė
            return ret_p(max(ms[0], 1), k)
        for k, r in enumerate(range(NR, 39)):
            if (p['club'], r) in PP:
                rr.append(av if PPD_RULE == 'avg' else 0.0); pks.append(1.0 if PPD_RULE == 'avg' else 0.0)
                if k < 5: oppl.append(1.0)
                continue
            gl = sched.get((p['club'], r), [])
            v = 0.0
            for home, op in gl:
                f = (hf if home else af) * (1 + opp.get(op, 0) / 13.0)
                v += e * f
                if k < 5: oppl.append(round(f, 4))   # varžovas ir aikštė kartu: vienas skaičius visuose puslapiuose
            if not gl and k < 5: oppl.append(1.0)
            if lk:
                if k == 0: rr.append(lk[1]); pks.append(lk[0]); continue
                k -= 1
                if k == 0 and pn == 1.0: k = 1   # sveikas: vėlesniuose turuose kaip visiems
            if k == 0: pk = pn
            elif chronic: pk = pn
            elif ie: pk = later_ie(ie, k, r)
            elif not p.get('club'): pk = hp if games else 0.0
            elif not ms[1]: pk = 0.15
            elif not played_last and not (zero and not free): pk = min(hp, ret_p(ms[0], k)) if zero else ret_p(ms[0], k)   # komandos žaidėjui po 0 min. vėlesni turai nekeičiami (LOG 12-28)
            else: pk = hp
            rr.append(round(v * pk, 2)); pks.append(pk)
        sd = statistics.pstdev([g[1] for g in games]) if len(games) >= 3 else 7.0
        if lk: pn = lk[0]
        elif (p['club'], NR) in PP: pn = pks[0]
        res[p['id']] = dict(e=round(e, 2), p=round(pn, 2), pm=pm, rr=rr, opp=oppl[:5], sd=sd, mm=info.get('mm'), n=info['n'])
    redistribute(allp, res, R, skip={c for c, r in PP if r == NR})
    return res, w, (hf, af, {c: 1 + v / 13.0 for c, v in opp.items()})

def redistribute(allp, res, R, lo=0.8, hi=1.25, win=6, skip=()):
    """Minučių perskirstymas kitam turui: kai tos pozicijos klubo žaidėjai gali nežaisti, likusiems daugiau minučių.
    Daugiklis = sqrt(įprastos pozicijos minutės / tikėtinos minutės), nuo 0,8 iki 1,25. Testas 12–19 t. su žinomu
    žaidimu: MAE 6,431 -> 6,411 (1888 atvejai)."""
    grp = {}
    for p in allp:
        if p.get('club') and p['club'] not in skip and p['id'] in res: grp.setdefault((p['club'], p['pos']), []).append(p)
    for ps in grp.values():
        rs = [r for r in range(1, R + 1) if any(q.get('min') and len(q['min']) >= r and q['min'][r - 1] for q in ps)][-win:]
        if not rs: continue
        usual = statistics.mean(sum((q['min'][r - 1] or 0) for q in ps if q.get('min') and len(q['min']) >= r) for r in rs)
        def mm(q):
            v = [x for x in (q.get('min') or [])[:R] if x]
            return statistics.mean(v[-5:]) if v else 0
        exp = sum(res[q['id']].get('pm', res[q['id']]['p']) * mm(q) for q in ps)
        if exp <= 0: continue
        f = min(hi, max(lo, math.sqrt(usual / exp)))
        for q in ps:
            r = res[q['id']]
            if q['id'] in LOCK: r['mf'] = LOCK[q['id']][2]; continue
            r['mf'] = round(f, 3)
            if r['rr']: r['rr'][0] = round(r['rr'][0] * f, 2)

def bt19(d):
    """Predict round R from rounds < R, compare with actual (only players who played)."""
    R = d['rounds_played']
    res, w, _ = project(d, cut=R - 1, verbose=False)
    allp = [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']
    err = []; errx = []; erravg = []
    for p in allp:
        a = p['pts'][R - 1]
        if a is None or p['id'] not in res: continue
        r = res[p['id']]
        ev = r['e']
        gm = [g for g in d['euroleague']['games'] if g[1] == R and p['club'] in (g[3], g[4])]
        err.append(r['rr'][0] / max(r['p'], 1e-9) - a if r['p'] > 0 else ev - a)
        prev = [v for v in p['pts'][:R - 1] if v is not None]
        if prev: erravg.append(statistics.mean(prev) - a)
    mae = statistics.mean(abs(x) for x in err); bias = statistics.mean(err)
    ma = statistics.mean(abs(x) for x in erravg)
    print(f'{R} turas: modelio MAE {mae:.2f}, nuokrypis {bias:+.2f}, sezono vidurkio MAE {ma:.2f}, n {len(err)}')
    return mae, bias, ma

def apply(d, SC=1.0561):
    R = d['rounds_played']; NR = R + 1
    res, w, (hf, af, oppm) = project(d)
    allp = [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']
    for p in allp:
        r = res.get(p['id'])
        if not r: continue
        pr = p.get('proj') or {}
        e = r['e']
        pr.update(x=r['rr'][0] if r['rr'] else 0, e=e, base=e, p=r['p'], avail=r['p'], rr=r['rr'], opp=r['opp'] or [1.0] * 5,
                  src='model3', n5=round(statistics.mean(r['rr'][:5]), 2) if r['rr'] else 0,   # kitų 5 turų vidurkis per turą
                  season=round(statistics.mean(r['rr']), 2) if r['rr'] else 0,
                  lo=round(max(e - 1.2 * r['sd'], -2), 1), hi=round(e + 1.2 * r['sd'], 1))
        pr['sc'] = r.get('mf', 1.0)   # minučių perskirstymas kitam turui (rodo Traumų puslapis)
        if r['mm']: pr['min'] = round(r['mm'], 1); pr['fpm'] = round(e / r['mm'], 3) if r['mm'] else None
        p['proj'] = pr
    d['proj_meta']['pos_start'] = {}; d['proj_meta']['win'] = 6
    import el_stats; el_stats.club_sched(d, (oppm, hf, af))
    o = d['proj_meta']['ppd'] = {'rule': PPD_RULE, 'r': {}}
    for c, r in sorted(ppd(d)): o['r'].setdefault(str(r), []).append(c)
    m = d['proj_meta'].setdefault('model2', {})
    m.update(home=round(hf, 3), away=round(af, 3), v=7, seasons=10, years='2016–2026', rows=26244, calib=1.0561,
             bt=[['2023/24', 3.04, 2.54], ['2024/25', 2.92, 2.63], ['2025/26', 3.26, 2.92]])
    return w

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'bt'
    if cmd == 'bt': backtest()
    else:
        f = os.path.join(ROOT, 'data.json'); d = json.load(open(f))
        if cmd == 'bt19': bt19(d)
        elif cmd == 'apply':
            apply(d); json.dump(d, open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/d_model.json', 'w'), ensure_ascii=False)
            print('ok')
