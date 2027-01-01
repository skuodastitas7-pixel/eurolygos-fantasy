"""Ar pasikeitus treneriui žaidėjų prognozes reikia skaičiuoti kitaip? python3 tools/coach_test.py
Trenerių keitimai sezono eigoje 2016-2026 m. (datos apytikslės, 1-2 savaičių tikslumu, iš žinių be atskiro šaltinio; 2026 m. iš svetainės naujienų).
Pirmos 6 klubo rungtynės po keitimo prieš kitų klubų rungtynes tuo pačiu metu: nuokrypis ir paklaida nuo vidurkio iki keitimo,
ir ar didesnis svoris rungtynėms po keitimo (W kartų) sumažina paklaidą."""
import json, statistics as S
from collections import defaultdict
CH = [('IST', 2017, '2017-12-18'), ('BAR', 2017, '2018-02-09'), ('BAS', 2017, '2017-11-01'), ('BAS', 2018, '2018-11-16'), ('PAN', 2018, '2018-12-21'), ('TEL', 2018, '2018-11-18'),
      ('KHI', 2018, '2019-01-28'), ('PAN', 2019, '2019-11-20'), ('OLY', 2019, '2020-01-05'), ('MUN', 2019, '2020-01-07'), ('BAS', 2019, '2019-12-20'), ('RED', 2019, '2019-11-28'),
      ('RED', 2020, '2020-12-25'), ('BAS', 2021, '2021-11-15'), ('RED', 2022, '2022-11-15'), ('RED', 2023, '2023-10-30'), ('BAS', 2023, '2023-11-10'), ('ULK', 2023, '2023-12-12'),
      ('ASV', 2023, '2023-12-20'), ('ZAL', 2023, '2024-01-08'), ('VIR', 2024, '2024-12-05'), ('IST', 2024, '2024-12-20'), ('BAR', 2025, '2025-11-10'), ('PAR', 2025, '2025-11-27'), ('IST', 2025, '2025-12-20'),
      ('MIL', 2026, '2026-11-06'), ('HTA', 2026, '2026-12-24')]
if __name__ == '__main__':
    A = []; B = []; W = (1, 2, 3, 5); E = defaultdict(list); used = []
    for y in sorted({c[1] for c in CH}):
        try: G = [g for g in json.load(open(f'hist/g/{y}.json'))['g'] if g[2] == 'RS']
        except FileNotFoundError: continue
        G.sort(key=lambda g: g[1]); cl = {str(g[k]) for g in G for k in (4, 5)}; CC = []
        for n, yy, dt in CH:
            if yy == y: CC += [(n, dt)] if n in cl else []; used.append((n, y, n in cl))
        L = defaultdict(list)
        for g in G:
            for k in (0, 1):
                for r in g[10 + k]:
                    if r[1] > 0 and r[21] is not None: L[(r[0], str(g[4 + k]))].append((g[1], r[21]))
        for c, t in CC:
            tg = [g[1] for g in G if g[1] > t and c in (str(g[4]), str(g[5]))][:6]
            if not tg: continue
            for (p, q), v in L.items():
                pre = [f for s, f in v if s <= t]; post = [f for s, f in v if t < s <= tg[-1]]
                if len(pre) < 5 or not post or S.mean(pre) < 5: continue
                m = S.mean(pre)
                for i, f in enumerate(post):
                    (A if q == c else B).append(f - m)
                    if q == c:
                        for w in W: E[w].append(abs(f - (sum(pre) + w * sum(post[:i])) / (len(pre) + w * i)))
    for n, v in (('pakeitę trenerį', A), ('kiti klubai', B)):
        a = [abs(x) for x in v]; print(n, 'n', len(v), 'nuokrypis', round(S.mean(v), 3), 'SE', round(S.stdev(v) / len(v) ** .5, 3), 'MAE', round(S.mean(a), 3), 'SE', round(S.stdev(a) / len(a) ** .5, 3))
    for w in W[1:]: d = [x - z for x, z in zip(E[w], E[1])]; print('svoris', w, 'dMAE', round(S.mean(d), 4), 'SE', round(S.stdev(d) / len(d) ** .5, 4))
    print(used)
    # kiekvienas keitimas kaip vienas atvejis ir kontrolė: klubai, laimėję ne daugiau kaip 3 iš paskutinių 10 rungtynių, bet trenerio nekeitę
    def eff(G, L, c, t):
        tg = [g[1] for g in G if g[1] > t and c in (g[4], g[5])][:6]; v = []
        if len(tg) < 4: return None
        for (p, q), z in L.items():
            pre = [f for s, f in z if s <= t]; post = [f for s, f in z if t < s <= tg[-1]]
            if q == c and len(pre) >= 5 and post and S.mean(pre) >= 5: v += [f - S.mean(pre) for f in post]
        return S.mean(v) if len(v) > 15 else None
    X = []; Y = []
    for y in range(2016, 2027):
        try: G = [g for g in json.load(open(f'hist/g/{y}.json'))['g'] if g[2] == 'RS']
        except FileNotFoundError: continue
        G.sort(key=lambda g: g[1]); L = defaultdict(list)
        for g in G:
            for k in (0, 1):
                for r in g[10 + k]:
                    if r[1] > 0 and r[21] is not None: L[(r[0], g[4 + k])].append((g[1], r[21]))
        cc = {n: dt for n, yy, dt in CH if yy == y}
        for c, t in cc.items(): e = eff(G, L, c, t); X += [e] if e is not None else []
        for c in {g[4] for g in G} - set(cc):
            m = [g for g in G if c in (g[4], g[5])]
            for i in range(10, len(m), 6):
                if sum((g[6] > g[7]) == (g[4] == c) for g in m[i - 10:i]) <= 3: e = eff(G, L, c, m[i - 1][1]); Y += [e] if e is not None else []
    for n, v in (('keitimai', X), ('silpni klubai be keitimo', Y)): print(n, len(v), round(S.mean(v), 3), 'SE', round(S.stdev(v) / len(v) ** .5, 3))
