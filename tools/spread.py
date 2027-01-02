"""Žaidėjo rezultato sklaida kitame ture: proj.sd, lo, hi (80 %), p30, p10.
Sklaida = sezono SD ir bendros A+B*prognozė mišinys (k=15), forma = tikri šio sezono nuokrypiai (ne normalusis skirstinys: 30+ pasitaiko dažniau).
Testas: python3 tools/sd_test.py (2026-12-27: 30+ spėta 5,1 %, buvo 7,8 %, dabar 8,0 %)."""
import math, copy, statistics as S, bisect
import model3
K = 15

def data(d):
    c = copy.deepcopy(d); c['injuries']['entries'] = []; c.pop('dom', None)
    al = [p for v in list(c['rosters'].values()) + [c['free_agents']] for p in v]; D = []
    for p in al: p['inj'] = None
    for cut in range(5, d['rounds_played']):
        P = model3.project(c, cut=cut)[0]
        for p in al:
            q = P.get(p['id']); a = p['pts'][cut] if len(p['pts']) > cut else None; v = [x for x in p['pts'][:cut] if x is not None]
            if q and q.get('rr') and a is not None and q['p'] > 0 and len(v) >= 3: D.append((cut + 1, q['rr'][0] / q['p'], S.stdev(v), len(v), a))
    return D

def fit(D):
    q = [(m, abs(a - m)) for r, m, s, n, a in D if m >= 6]
    return min(((A / 2, B / 50) for A in range(2, 21) for B in range(41)), key=lambda z: sum(math.log(z[0] + z[1] * m) + .5 * (e / (z[0] + z[1] * m)) ** 2 for m, e in q))

def mk(A, B):
    return lambda m, s, n: math.sqrt((n * s * s + K * (A + B * m) ** 2) / (n + K)) if n >= 3 else A + B * m

def run(d):
    pk = copy.deepcopy(model3.PK); D = data(d); model3.PK.clear(); model3.PK.update(pk)   # project() praeitiems turams perrašo PK, o jo reikia kortų planui
    PP = model3.ppd(d)
    A, B = fit(D); f = mk(A, B); z = sorted((a - m) / f(m, s, n) for r, m, s, n, a in D if m >= 8); L = len(z)
    cdf = lambda x: (bisect.bisect_left(z, x) + .5) / (L + 1)
    for p in [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]:
        q = p.get('proj')
        if not q or not q.get('rr'): continue
        v = [x for x in p['pts'] if x is not None]; pp = q['p']; m = q['x'] / pp if pp > 0.02 else q['e']; s = f(m, S.stdev(v) if len(v) > 2 else 0, len(v))
        q.update(sd=round(s, 1), lo=round(max(m + s * z[int(.1 * L)], -2), 1), hi=round(m + s * z[int(.9 * L)], 1),
                 p30=round(pp * (1 - cdf((29.75 - m) / s)), 3), p10=round(1 - pp + pp * cdf((9.75 - m) / s), 3))
        if model3.PPD_RULE != 'full' and (p['club'], d['rounds_played'] + 1) in PP: q.update(lo=q['x'], hi=q['x'], p30=int(q['x'] >= 29.75), p10=int(q['x'] < 9.75))   # gauna vidurkį, be sklaidos
    # patikra į priekį: kiekvienam turui mokoma tik iš ankstesnių
    X = []
    for r in range(9, d['rounds_played'] + 1):
        g = [x for x in D if x[0] < r]; a, b = fit(g); h = mk(a, b); w = sorted((y - m) / h(m, s, n) for _, m, s, n, y in g if m >= 8); l = len(w)
        for q, m, s, n, y in D:
            if q == r and m >= 10: c = h(m, s, n); X.append((1 - (bisect.bisect_left(w, (29.75 - m) / c) + .5) / (l + 1), y >= 30, m + c * w[int(.1 * l)] <= y <= m + c * w[int(.9 * l)]))
    d['proj_meta']['spread'] = dict(z=[round(z[int((i + .5) * L / 40)], 3) for i in range(40)], A=A, B=B, n=len(X), p30=round(S.mean(x[0] for x in X), 3), r30=round(S.mean(x[1] for x in X), 3), in80=round(S.mean(x[2] for x in X), 3))
    print('sklaida:', {k: v for k, v in d['proj_meta']['spread'].items() if k != 'z'}); return z
