"""Prognozė žaidėjams, sužaidusiems 1-3 rungtynes (pvz., sezono eigoje atvykusiems). python3 tools/new_test.py
Variantai: dabartinis modelis; atskiri svoriai mažoms imtims; pradinis lygis iš minučių (0,55 FPTS/min.); abu. Testas: mokoma be vieno sezono, tikrinama su juo; ir šis sezonas (2026)."""
import sys, os, statistics as S, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import model3 as M
YR = list(range(2016, 2027)); D = []
for y in YR:
    L = M.season_logs(y); p1, p2 = M.season_avgs(y - 1), M.season_avgs(y - 2); last = max(x[0] for g in L.values() for x in g)
    for pid, g in L.items():
        for k in range(1, last - 3):
            past = [x for x in g if x[0] <= k]; fut = [x for x in g if x[0] > k]
            if not past or len(fut) < 3 or past[-1][0] != k: continue      # tik ką žaidęs
            n = len(past)
            if n > 3 and k not in M.CKS: continue
            fv, i = M.feats(past, p1.get(pid), p2.get(pid)); pr = p1.get(pid) or p2.get(pid)
            fv2, _ = M.feats(past, (0.55 * i['mm'], 9) if not pr else p1.get(pid), p2.get(pid)); fv2[5] = fv[5]
            D.append((y, n, bool(pr), fv, fv2, S.mean(x[1] for x in fut), k, pid))
Y = np.array([d[0] for d in D]); N = np.array([d[1] for d in D]); PR = np.array([d[2] for d in D]); X = np.array([d[3] for d in D]); X2 = np.array([d[4] for d in D]); T = np.array([d[5] for d in D]); K = np.array([d[6] for d in D]); ID = np.array([f'{d[0]}{d[7]}' for d in D])
ck = np.isin(K, M.CKS); E = {v: np.full(len(D), np.nan) for v in ('dabar', 'atskiri', 'minutės', 'abu')}
for y in YR:
    tr, te = Y != y, Y == y; sm = N <= 3
    w = M.fit(X[tr & ck], T[tr & ck]); w2 = M.fit(X2[tr & ck], T[tr & ck]); a = M.fit(X[tr & sm], T[tr & sm], 20.0); b = M.fit(X2[tr & sm], T[tr & sm], 20.0)
    for v, xx, ww in (('dabar', X, w), ('atskiri', X, a), ('minutės', X2, w2), ('abu', X2, b)): E[v][te] = xx[te] @ ww - T[te]
def show(nm, m):
    o = np.abs(E['dabar'][m]); ids = ID[m]; print(f"\n{nm}: n {m.sum()}, žaidėjų {len(set(ids))}")
    for v in E:
        e = E[v][m]; df = np.abs(e) - o; c = np.array([df[ids == i].sum() for i in set(ids)]); se = float(np.sqrt((c ** 2).sum()) / m.sum())
        print(f"  {v:8} MAE {np.abs(e).mean():.3f}  skirtumas {df.mean():+.3f} (SE {se:.3f})  nuokrypis {e.mean():+.2f}")
s = N <= 3
show('1-3 rungtynės, visi', s); show('be praėjusių sezonų', s & ~PR); show('be praėjusių, prisijungę po 8 turo', s & ~PR & (K > 8)); show('2026-27', s & (Y == 2026)); show('2026-27 be praėjusių', s & (Y == 2026) & ~PR)
show('prisijungę ar grįžę po 8 turo, visi', s & (K > 8)); show('po 8 turo, turi praėjusį sezoną', s & (K > 8) & PR); show('po 8 turo, 2026-27', s & (K > 8) & (Y == 2026))
