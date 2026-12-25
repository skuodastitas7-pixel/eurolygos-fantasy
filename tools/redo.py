"""Perskaičiuoja prognozes, patarimus, kortų planą, koeficientus ir rinkas.
python3 tools/redo.py [data.json]   (rašo vietoje)
"""
import json, sys, os, statistics, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3, credits as CR
from lineup import opt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = 1.0561          # komandos kalibravimas (vadybininkai pakeičia nežaidžiančius)
# Išsibarstymas (kalibruota 2026-12-25, tools/calib.py): turo atsitiktinumas SDE, kelių turų komandos jėgos kaita SDP
# (mainai, traumos, vadybininko sprendimai). SD = sqrt(SDE^2 + SDP^2) = vieno turo rezultatas prieš prognozę.
N = 20000; SDE = 34.0; SDP = 18.0; SD = 38.5; MARGIN = 0.06; TC_BONUS = 25; BB_BONUS = 18

def odd(p):
    if p <= 0: return 1000
    o = 1 / (p * (1 + MARGIN))
    if o < 1.01: return 1.01
    if o < 2: return round(o, 2)
    if o < 10: return round(round(o * 20) / 20, 2)
    if o < 30: return round(o * 2) / 2
    if o < 100: return float(round(o))
    return min(1000, round(o / 10) * 10)

def advice(d):
    R = d['rounds_played']; NR = R + 1; NREM = 38 - R
    val = lambda k: (lambda p: (p['proj']['rr'][k] if p.get('proj') and p['proj'].get('rr') and len(p['proj']['rr']) > k else 0))
    mean_rr = lambda p: statistics.mean(p['proj']['rr'][:NREM]) if p.get('proj') and p['proj'].get('rr') else 0
    for t, ros in d['rosters'].items():
        A = d['advice'][t]; per = []; rows = []
        for k in range(NREM):
            o = opt(ros, val(k)); per.append(round(o[0] * SC, 2))
            rows.append({'r': NR + k, 'v': round(o[0], 1), 'tc': round(val(k)(o[1]), 1), 'cap': o[1]['id'],
                         'bb': round(0.5 * sum(val(k)(x) for x in o[4]), 1), 'bench': [x['id'] for x in o[4]]})
        o = opt(ros, val(0)); slots = {}
        for x in o[2]: slots[x['id']] = 'C' if x is o[1] else 'S'
        for x in o[3]: slots[x['id']] = 'B6'
        for x in o[4]: slots[x['id']] = 'B'
        for x in o[5]: slots[x['id']] = 'I'
        A.update(next=per[0], season=round(statistics.mean(per), 2), slots=slots, per=per,
                 bb=round(0.5 * sum(val(0)(x) for x in o[4]), 2), tc=round(val(0)(o[1]), 2),
                 cap=[x['id'] for x in sorted(ros, key=lambda p: -val(0)(p))[:3]])
        base_n = per[0]; mv = []
        fas = sorted([f for f in d['free_agents'] if f.get('proj') and f['proj'].get('rr')], key=lambda f: -mean_rr(f))[:25]
        for f in fas:
            same = [p for p in ros if p['pos'] == f['pos']]
            if not same: continue
            drop = min(same, key=mean_rr)
            ros2 = [f if p is drop else p for p in ros]
            ps = statistics.mean(opt(ros2, val(k))[0] * SC for k in range(0, NREM, 3)); pb = statistics.mean(per[0:NREM:3])
            nx = opt(ros2, val(0))[0] * SC
            if ps - pb > 0.3: mv.append({'add': f['id'], 'drop': drop['id'], 'season': round(ps - pb, 2), 'next': round(nx - base_n, 2)})
        A['moves'] = sorted(mv, key=lambda m: -m['season'])[:5]
        cp = d['cardplan'][t]
        cp['rows'] = rows
        cp['h2'] = {'tc': max(rows, key=lambda r: r['tc'])['r'], 'bb': max(rows, key=lambda r: r['bb'])['r']}
    for key in ('next', 'season'):
        o = sorted(d['advice'], key=lambda t: -d['advice'][t][key])
        for i, t in enumerate(o): d['advice'][t]['rank_' + key] = i + 1

def odds(d, seed=None):
    R = d['rounds_played']; NREM = 38 - R
    H = d['odds']['history']; tot = d['totals'][str(R)]; T = list(tot); A = d['advice']
    rnd = random.Random(seed if seed is not None else R)
    wins0 = {t: sum(1 for r in d['rounds'] if r['winner'] == t) for t in T}
    win = dict.fromkeys(T, 0); top3 = dict.fromkeys(T, 0); nxt = dict.fromkeys(T, 0); last = dict.fromkeys(T, 0)
    bottom = dict.fromkeys(T, 0); mostw = dict.fromkeys(T, 0.0)
    fin = {t: [0, 0, 0] for t in T}; h2h = {a: {b: 0 for b in T if b != a} for a in T}
    leader = max(T, key=lambda t: tot[t]); keepc = 0; rec = d['score_records']['high']['pts']; recc = 0; avgs = []
    exp = {t: A[t]['next'] for t in T}
    # kortų vertė iš kiekvienos komandos kortų plano: geriausias likęs turas (TC prideda kapitono taškus, BB pusę suolo)
    cardv = {}
    for t in T:
        rows = (d.get('cardplan', {}).get(t) or {}).get('rows') or []
        cardv[t] = (max([r['tc'] for r in rows] or [TC_BONUS]), max([r['bb'] for r in rows] or [BB_BONUS]))
    d['odds']['cardv'] = {t: [round(v[0], 1), round(v[1], 1)] for t, v in cardv.items()}
    for s in range(N):
        final = dict(tot); w = dict(wins0); u = {t: rnd.gauss(0, SDP) for t in T}
        for k in range(NREM):
            sc = {t: rnd.gauss(A[t]['per'][k] + u[t], SDE) for t in T}
            if k == 0:
                nxt[max(T, key=lambda t: sc[t])] += 1; bottom[min(T, key=lambda t: sc[t])] += 1
                if any(v > rec for v in sc.values()): recc += 1
                avgs.append(statistics.mean(sc.values()))
                if max(T, key=lambda t: tot[t] + sc[t]) == leader: keepc += 1
            for t in T: final[t] += sc[t]
            w[max(T, key=lambda t: sc[t])] += 1
        for t in T:
            if A[t].get('tc_free'): final[t] += cardv[t][0]
            if A[t].get('bb_free'): final[t] += cardv[t][1]
        o = sorted(T, key=lambda t: -final[t])
        win[o[0]] += 1; last[o[-1]] += 1
        for i in range(3): fin[o[i]][i] += 1; top3[o[i]] += 1
        for i, a in enumerate(o):
            for b in o[i + 1:]: h2h[a][b] += 1
        mw = max(w.values()); ws = [t for t in T if w[t] == mw]
        for t in ws: mostw[t] += 1 / len(ws)
    prev = [h for h in H if h['before'] <= R][-1]['teams'] if any(h['before'] <= R for h in H) else {}
    teams = {}; m2 = d['proj_meta'].get('model2', {}); hf, af = m2.get('home', 1), m2.get('away', 1); loc = {}
    for g in d['euroleague']['games']: loc[(g[3], g[1])] = hf; loc[(g[4], g[1])] = af
    def oppf(t, ks):   # kiek varžovai ir aikštė keičia komandos prognozę, sveriant pagal žaidėjų prognozes
        a = b = 0
        for p in d['rosters'][t]:
            q = p.get('proj') or {}
            for k in ks:
                v = loc.get((p['club'], R + 1 + k))
                if v and k < len(q.get('opp') or []) and k < len(q.get('rr') or []): a += q['rr'][k]; b += q['rr'][k] / (v * q['opp'][k])
        return round(a / b - 1, 4) if b else 0
    for t in T:
        pw, p3, pn = win[t] / N, top3[t] / N, nxt[t] / N
        teams[t] = {'exp': exp[t], 'opp': oppf(t, [0]), 'opp5': oppf(t, range(5)),
                    'win': [round(pw, 4), odd(pw)], 'top3': [round(p3, 4), odd(p3)], 'next': [round(pn, 4), odd(pn)]}
    entry = {'before': R + 1, 'teams': teams, 'h2h': {a: {b: [round(h2h[a][b] / N, 4), odd(h2h[a][b] / N)] for b in h2h[a]} for a in T}}
    if H and H[-1]['before'] == R + 1: H[-1] = entry
    else: H.append(entry)
    d['odds']['params'].update(sims=N, sd=SD, sde=SDE, sdp=SDP)
    phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    mk = d['x5']['markets']
    mk['bottom'] = {t: [round(bottom[t] / N, 4), odd(bottom[t] / N)] for t in T}
    mk['last'] = {t: [round(last[t] / N, 4), odd(last[t] / N)] for t in T}
    mk['mostw'] = {t: [round(mostw[t] / N, 4), odd(mostw[t] / N)] for t in T}
    pk = keepc / N; mk['keep'] = [leader, round(pk, 3), odd(pk), odd(1 - pk)]
    pr = recc / N; mk['rec'] = [rec, round(pr, 4), odd(pr)]
    la = math.floor(statistics.mean(exp.values())) + 0.5; po = sum(1 for a in avgs if a > la) / len(avgs); mk['avg'] = [la, odd(po), odd(1 - po)]
    mk['tlines'] = {}
    for t in T:
        ln = math.floor(exp[t]) + 0.5; po = 1 - phi((ln - exp[t]) / SD); mk['tlines'][t] = [ln, odd(po), odd(1 - po)]
    mk['n'] = N; mk['final'] = {t: [round(x / N, 3) for x in fin[t]] for t in T}
    return teams

if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data.json')
    d = json.load(open(f))
    model3.apply(d); advice(d); tm = odds(d); CR.normalize(d); CR.run(d)
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    for t in sorted(tm, key=lambda t: -tm[t]['win'][0]): print(t, d['advice'][t]['next'], tm[t]['win'], tm[t]['next'])
