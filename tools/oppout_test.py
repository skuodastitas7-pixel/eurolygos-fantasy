"""Ar žaidėjai surenka daugiau, kai varžovui trūksta svarbių žaidėjų? python3 tools/oppout_test.py
Kiekvienam žaidėjui: FPTS minus jo ankstesnių šio sezono rungtynių vidurkis (bent 5), minus namų ir varžovo leidžiamų FPTS poveikis.
Požymis: varžovo praleidžiančių žaidėjų (žaidė bent 60 % ankstesnių klubo rungtynių, šiose ne) ankstesnių FPTS vidurkių suma. Tik iki rungtynių žinomi duomenys."""
import json, statistics as S
from collections import defaultdict
def rows(y):
    G = [g for g in json.load(open(f'hist/g/{y}.json'))['g'] if g[2] == 'RS']; G.sort(key=lambda g: (g[3], g[1])); o = []
    H = defaultdict(list); T = defaultdict(int); L = defaultdict(list); PC = defaultdict(lambda: defaultdict(int))
    for g in G:
        pl = [{r[0]: r[21] for r in g[10 + k] if r[1] > 0 and r[21] is not None} for k in (0, 1)]
        if min(map(len, pl)) < 7: continue
        for k in (0, 1):
            c, v = g[4 + k], g[5 - k]
            if T[c] >= 6 and T[v] >= 6:
                miss = sum(S.mean(H[p]) for p, n in PC[v].items() if n >= .6 * T[v] and p not in pl[1 - k])
                al = S.mean(L[v]) - S.mean(x for z in L.values() for x in z)
                for p, f in pl[k].items():
                    if len(H[p]) >= 5: o.append((y, f - S.mean(H[p]), 1 if k == 0 else -1, al / 10, miss / 10, S.mean(H[p])))
        for k in (0, 1):
            c = g[4 + k]; T[c] += 1; L[g[5 - k]].append(sum(pl[k].values()))
            for p, f in pl[k].items(): H[p].append(f); PC[c][p] += 1
    return o
import numpy as np
D = {y: rows(y) for y in [*range(2016, 2019), *range(2020, 2027)]}
def X(r, m): a = np.array(r); c = [np.ones(len(a)), a[:, 2], a[:, 3], a[:, 5] / 10] + ([a[:, 4]] if m else []); return np.stack(c, 1), a[:, 1]
tot = []
for y in D:
    tr = [r for z in D if z != y for r in D[z]]; e = []
    for m in (0, 1): A, b = X(tr, m); w = np.linalg.lstsq(A, b, rcond=None)[0]; A, b = X(D[y], m); e.append(np.abs(b - A @ w))
    d = e[1] - e[0]; tot += list(d); print(y, len(d), 'koef. už 10 trūkstamų FPTS', round(w[-1], 3), 'MAE', round(e[0].mean(), 3), '->', round(e[1].mean(), 3))
t = np.array(tot); print('viso', len(t), 'dMAE', round(t.mean(), 4), 'SE', round(t.std() / len(t) ** .5, 4))
