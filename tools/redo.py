"""Perskaičiuoja prognozes, patarimus, kortų planą, koeficientus ir rinkas.
python3 tools/redo.py [data.json] [--be-linijos]   (rašo vietoje)
"""
import json, sys, os, statistics, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3, spread, credits as CR
from lineup import opt
from el_live import inj_status, ppd, ppd_left, round_ts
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

def card_rows(ros, NR, NREM, n=300):
    """Kortų vertė kiekviename likusiame ture. Vėlesniame ture vadybininkas jau žinos, kas žaidžia, ir rinksis iš žaidžiančių, todėl
    nežaidimas simuliuojamas, o ne tiesiog mažina prognozę. Anksčiau vėlesni turai buvo nuvertinami ~1,3 FPTS (9-19 t.: TC prognozė minus tikrovė
    -2,2 -> -0,9, artimiausio turo -1,1 -> -0,9)."""
    rnd = random.Random(7); U = [[rnd.random() for _ in ros] for _ in range(n)]; out = []
    for k in range(NREM):
        x = [(p['proj']['rr'][k] if p.get('proj') and len(p['proj'].get('rr') or []) > k else 0) for p in ros]; pk = [(model3.PK.get(p['id']) or [1] * NREM)[k] for p in ros]
        e = [a / b if b > 0 else 0 for a, b in zip(x, pk)]; tc = bb = tv = 0
        for u in U:
            v = {p['id']: (e[i] if u[i] < pk[i] else 0) for i, p in enumerate(ros)}; o = opt(ros, lambda p: v[p['id']]); tv += o[0]; tc += v[o[1]['id']]; bb += 0.5 * sum(v[z['id']] for z in o[4])
        ev = {p['id']: e[i] if pk[i] >= 0.5 else x[i] for i, p in enumerate(ros)}; o = opt(ros, lambda p: ev[p['id']])
        out.append({'vv': tv / n, 'tc': round(tc / n, 1), 'bb': round(bb / n, 1), 'cap': o[1]['id'], 'bench': [z['id'] for z in o[4]]})
    return out

SCT, SCB, LAM = SC, 1.09, 0.5
def sd_of(p, r, PP, k=9):
    return 0 if (p['club'], r) in PP else (p.get('proj') or {}).get('sd', k)   # perkeltų rungtynių ture žaidėjas gauna savo vidurkį be sklaidos

def tc_net(rows, ros, NR, D, z, PP=()):
    """Tikra kortų nauda (tools/card_test.py). Su Triple Captain raiščio perkelti negalima: nauda = kapitonas x1,0561 - pusė teorinio kapitono
    plano pranašumo (6-19 t. pasitvirtino 47 % pranašumo). Bench Boost x1,09 (suolas surenka daugiau nei prognozuota)."""
    zs = [z[int((i + .5) * len(z) / 25)] for i in range(25)]
    for k, r in enumerate(rows):
        by = {}
        for p in ros:
            q = p.get('proj') or {}; pk = (model3.PK.get(p['id']) or [])[k:k + 1] or [0]
            if pk[0] < .05 or len(q.get('rr') or []) <= k or (p['club'], NR + k) not in D: continue
            by.setdefault(D[(p['club'], NR + k)], []).append((q['rr'][k] / pk[0], pk[0], sd_of(p, NR + k, PP)))
        V = 0
        for day in sorted(by, reverse=True):
            m, p, s = max(by[day], key=lambda x: x[0] * x[1]); V = p * sum(max(m + s * y, V) for y in zs) / len(zs) + (1 - p) * V
        r['tc'] = round(max(0, SCT * r['tc'] - LAM * max(0, V - r['tc'])), 1); r['bb'] = round(SCB * r['bb'], 1)

def game_days(d):
    import datetime
    from zoneinfo import ZoneInfo
    return {k: (datetime.datetime.fromtimestamp(t, ZoneInfo('Europe/Vilnius')) - datetime.timedelta(hours=6)).date() for k, t in round_ts(d).items()}

MVMIN = 1.0   # siūlome tik tada, kai nauda bent 1 FPTS per turą
def advice(d, z):
    DAYS = game_days(d); PP = ppd(d) if model3.PPD_RULE != 'full' else set()
    R = d['rounds_played']; NR = R + 1; NREM = 38 - R
    val = lambda k: (lambda p: (p['proj']['rr'][k] if p.get('proj') and p['proj'].get('rr') and len(p['proj']['rr']) > k else 0))
    mean_rr = lambda p: statistics.mean(p['proj']['rr'][:NREM]) if p.get('proj') and p['proj'].get('rr') else 0
    for t, ros in d['rosters'].items():
        A = d['advice'][t]; per = []; rows = []
        for k in range(NREM):
            o = opt(ros, val(k)); per.append(round(o[0] * SC, 2))
            rows.append({'r': NR + k, 'tc': round(val(k)(o[1]), 1), 'cap': o[1]['id'],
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
            same = [p for p in ros if p['pos'] == f['pos'] and not (p.get('moves') and p['moves'][-1][0] >= NR)]   # ką tik gauto žaidėjo atsisakyti nesiūlome
            if not same: continue
            drop = min(same, key=mean_rr)
            ros2 = [f if p is drop else p for p in ros]
            ps = statistics.mean(opt(ros2, val(k))[0] * SC for k in range(0, NREM, 3)); pb = statistics.mean(per[0:NREM:3])  # visi turai: tik 1,9 SE, netaikyta (LOG 12-27)
            nx = opt(ros2, val(0))[0] * SC
            if ps - pb >= MVMIN: mv.append({'add': f['id'], 'drop': drop['id'], 'season': round(ps - pb, 2), 'next': round(nx - base_n, 2)})
        A['moves'] = sorted(mv, key=lambda m: -m['season'])[:5]; by = {p['id']: p for p in ros + fas}
        for m in A['moves']:   # from = pirmas turas, kai sudėtis sustiprėja bent 0,5 FPTS
            ros2 = [by[m['add']] if p['id'] == m['drop'] else p for p in ros]
            m['from'] = next((NR + k for k in range(NREM) if opt(ros2, val(k))[0] * SC - per[k] >= 0.5), NR)
        cp = d['cardplan'][t]
        for a, b in zip(rows, card_rows(ros, NR, NREM)): a.update(b)
        # vėlesni turai: nežaidžiantys pakeičiami (tools/later_test.py, po 2-7 turų: nuokrypis -11,1 -> -1,8, paklaida -1,35, SE 0,58)
        A['per'] = per[:1] + [round(r['vv'] * SC, 2) for r in rows[1:]]; A['season'] = round(statistics.mean(A['per']), 2)
        for r, v in zip(rows, A['per']): del r['vv']; r['v'] = v   # kortų kalendoriaus „Sudėtis“ = ta pati turo prognozė
        tc_net(rows, ros, NR, DAYS, z, PP)
        A['tc'] = rows[0]['tc']; A['bb'] = rows[0]['bb']
        assert rows[0]['tc'] <= SCT * max(p['proj']['x'] / max(p['proj']['p'], .3) for p in ros) + 1 and all(abs(model3.PK[p['id']][0] - p['proj']['p']) < .02 for p in ros if model3.PK.get(p['id'])), 'sugadinta PK (spread.py)'
        cp['rows'] = rows; tf, bf = A.get('tc_free'), A.get('bb_free')   # abi kortos tą patį turą negalimos: geriausia pora
        i, j = max(((i, j) for i in range(NREM) for j in range(NREM) if i != j or NREM == 1), key=lambda z: rows[z[0]]['tc'] * bool(tf) + rows[z[1]]['bb'] * bool(bf))
        cp['h2'] = {'tc': NR + i if tf else None, 'bb': NR + j if bf else None}
    for key in ('next', 'season'):
        o = sorted(d['advice'], key=lambda t: -d['advice'][t][key])
        for i, t in enumerate(o): d['advice'][t]['rank_' + key] = i + 1

def capplan(d, z):
    """Kapitono planas: raištis pirmiausia anksčiausiai žaidžiančiam; jei jis surenka mažiau už tolesnio plano vertę, raištis perkeliamas.
    Testas (tools/cap_test.py, 6-19 t.): vienas kapitonas 22,3, planas 24,5, dalyvių kapitonai 23,8 FPTS."""
    NR = d['rounds_played'] + 1; day = {}; PP = ppd(d) if model3.PPD_RULE != 'full' else set()
    days = game_days(d)
    for (c, r), ts in round_ts(d).items():
        if r == NR: day[c] = (days[(c, r)], ts)   # nukeltų rungtynių klubo žaidėjas: garantuotas vidurkis paskutinę tikrą turo dieną
    for t, ros in d['rosters'].items():
        A = d['advice'][t]; q = [p for p in ros if p['club'] in day and p['proj']['p'] >= .5 and p['proj']['x'] > 0]; plan = []; V = 0
        for k in sorted({day[p['club']][0] for p in q}, reverse=True):
            p = max((p for p in q if day[p['club']][0] == k), key=lambda p: p['proj']['x']); pr = p['proj']; m = pr['x'] / pr['p']; xs = [m + sd_of(p, NR, PP) * v for v in z]
            keep = sum(x >= V for x in xs) / len(xs) * pr['p']
            if V and keep < .05: continue
            plan.append({'id': p['id'], 'ts': day[p['club']][1], 'min': round(V, 1), 'keep': round(keep, 3), **({'ppd': 1} if (p['club'], NR) in PP else {})})
            V = pr['p'] * sum(max(x, V) for x in xs) / len(xs) + (1 - pr['p']) * V
        one = max(p['proj']['x'] for p in q); A['cplan'] = {'steps': plan[::-1], 'v': round(one + LAM * max(0, V - one), 1), 'one': round(one, 1)}   # teorinio pranašumo pasitvirtina pusė

def ptop(d, z, n=20000):
    """Rezultatyviausias turo žaidėjas ir FPTS linijos: 15 žaidėjų su didžiausia tikimybe."""
    import numpy as np
    PP = ppd(d)
    P = [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v if (p.get('proj') or {}).get('x', 0) >= 10 and p['proj']['p'] > 0 and (p['club'], d['rounds_played'] + 1) not in PP]
    m = np.array([p['proj']['x'] / p['proj']['p'] for p in P]); q = np.array([p['proj']['p'] for p in P]); sd = np.array([p['proj']['sd'] for p in P])
    rng = np.random.default_rng(d['rounds_played']); X = np.where(rng.random((n, len(P))) < q, m + sd * rng.choice(np.array(z), (n, len(P))), -99); c = np.bincount(X.argmax(1), minlength=len(P)) / n; out = []
    for i in np.argsort(-c)[:15]:
        ln = math.floor(m[i] + sd[i] * z[len(z) // 2]) + .5; po = float(np.mean(m[i] + sd[i] * np.array(z) > ln)); out.append([P[i]['id'], round(float(c[i]), 3), odd(float(c[i])), ln, odd(po), odd(1 - po)])
    d['x5']['ptop'] = out

def hindsight(d):
    """Kiekvieno turo sudėtis žinant rezultatus, visiems turams vienodai. Kapitonas lyginamas su geriausiu to turo penketo žaidėju
    (kapitonas gali būti tik iš penketo); su Triple Captain praradimas dvigubas (x3 vietoj x2)."""
    CD = {'Triple Captain': 'TC', 'Bench Boost': 'BB'}; card = {(s['team'], s['round']): CD[s['card']] for s in d['specials']}; g = lambda p: p['pts'] or 0; H = {}
    for t, L in d['lineups'].items():
        H[t] = []
        for r in range(1, d['rounds_played'] + 1):
            rows = L[str(r)]; c = card.get((t, r)); act = d['rounds'][r - 1]['scores'][t]; o = opt(rows, g, bb=c == 'BB', tc=c == 'TC')
            cap = next(p for p in rows if p['slot'] in ('C', 'T')); cb = max((p for p in rows if p['slot'] in ('C', 'T', 'S')), key=g); best = max(rows, key=g)
            sb = max((p for p in rows if p['slot'] in ('B6', 'B')), key=g); six = next((p for p in rows if p['slot'] == 'B6'), None)
            H[t].append({'r': r, 'act': act, 'opt': round(o[0], 2), 'lost': round(o[0] - act, 2), 'best': best['name'], 'best_pts': best['pts'], 'hit': g(cap) >= g(cb),
                         'inact': sum(g(p) for p in rows if p['slot'] == 'I'), 'six': six and six['name'], 'six_pts': six and six['pts'], 'six_best': sb['name'], 'six_best_pts': sb['pts'],
                         'six_ok': bool(six) and g(six) >= g(sb), 'card': c, 'cap': cap['name'], 'cap_pts': cap['pts'], 'cap_best': cb['pts'], 'cap_best_n': cb['name'],
                         'cap_lost': round((g(cb) - g(cap)) * (2 if c == 'TC' else 1), 2), 'opt_cap': o[1]['name'], 'opt_cap_pts': o[1]['pts'], 'opt_five': [p['name'] for p in sorted(o[2], key=lambda p: -g(p))]})
    d['hindsight'] = H

def owners(d):
    """Po kiekvienų mainų pasikeičia: kur dabar drafto žaidėjai ir komandų sudėties vidurkis bei vieta."""
    al = [(p, t) for t, v in d['rosters'].items() for p in v] + [(p, None) for p in d['free_agents']]
    for x in d.get('draft') or []:
        k = [z for z in al if z[0]['name'] == x['name']]; k = [z for z in k if z[0]['club'] == x['club']] or k
        assert len(k) < 2, x; p, t = k[0] if k else ({'own': []}, None)   # nebėra Eurolygoje: niekieno
        x['now'] = t; x['back'] = t == x['id'] and any(o != t for o in p['own'])
    for m in d['managers']: m['roster_avg'] = round(statistics.mean(p['avg'] or 0 for p in d['rosters'][m['id']]), 2)
    for i, m in enumerate(sorted(d['managers'], key=lambda m: -m['roster_avg'])): m['roster_avg_rank'] = i + 1

def statuses(d):
    for p in [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]: p['status'] = inj_status(p)

def checks(d):
    """Tikros duomenų patikros (rodomos svetainėje)."""
    R = d['rounds_played']; T = list(d['rosters']); rs = d['rounds']; S = {x['id']: x for x in d['standings']}; ids = [p['id'] for v in d['rosters'].values() for p in v]; fa = {p['id'] for p in d['free_agents']}; e = d['euroleague']
    wins = {t: sum(r['winner'] == t for r in rs) for t in T}
    d['x5']['checks'] = [[a, bool(b)] for a, b in [
        ('Bendri taškai lygūs visų turų taškų sumai', all(abs(S[t]['total'] - sum(r['scores'][t] for r in rs)) < .01 for t in T)),
        ('Kiekvieno turo nugalėtojas turi daugiausiai taškų', all(r['scores'][r['winner']] == max(r['scores'].values()) for r in rs)),
        ('Kiekvieno turo vietos nuo 1 iki 10', sorted(x['pos'] for x in d['standings']) == list(range(1, len(T) + 1)) and all(len(r['scores']) == len(T) for r in rs)),
        ('Visose sudėtyse po 13 žaidėjų', all(len(v) == 13 for v in d['rosters'].values())),
        ('Nė vienas žaidėjas nepriklauso dviem komandoms', len(ids) == len(set(ids))),
        ('Laisvieji agentai nėra jokioje sudėtyje', not fa & set(ids)),
        ('Turų pergalių skaičius sutampa su turų nugalėtojais', all(S[t].get('wins', 0) == wins[t] for t in T)),
        ('Prizai: po 20 € už turo pergalę', all(S[t].get('prize', 0) == d['prize_per_round'] * wins[t] for t in T)),
        ('Eurolygos tvarkaraštyje 380 rungtynių', len(e['games']) == 380),
        ('Kiekvienas klubas sužaidė tiek pat rungtynių, kiek turų' + (' (be perkeltų)' if ppd_left(d, R) else ''), all(k['m'] == R - sum(c in g for g in ppd_left(d, R)) for c, k in e['clubs'].items())),
        ('Kiekvienas sudėties žaidėjas turi prognozę', all((p.get('proj') or {}).get('rr') for v in d['rosters'].values() for p in v))]]
    print('patikros:', [a for a, b in d['x5']['checks'] if not b] or 'visos geros')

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
    teams = {}
    def oppf(t, ks):   # kiek varžovai ir aikštė keičia komandos prognozę, sveriant pagal žaidėjų prognozes
        a = b = 0
        for p in d['rosters'][t]:
            q = p.get('proj') or {}
            for k in ks:
                if k < len(q.get('opp') or []) and k < len(q.get('rr') or []): a += q['rr'][k]; b += q['rr'][k] / q['opp'][k]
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
    LINE = '--be-linijos' in sys.argv; av = [x for x in sys.argv[1:] if x != '--be-linijos']   # turui prasidėjus: prognozės, patarimai ir kreditai iš naujo, o paskelbta linija prieš turą lieka
    f = av[0] if av else os.path.join(ROOT, 'data.json')
    d = json.load(open(f)); assert not d.get('live'), 'gyvas turas jau įrašytas: d.live, d.livetips = None'
    statuses(d); model3.apply(d); z = spread.run(d); advice(d, z); tm = d['odds']['history'][-1]['teams'] if LINE else odds(d); capplan(d, z); None if LINE else ptop(d, z); hindsight(d); owners(d); checks(d); CR.normalize(d); CR.run(d)
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    for t in sorted(tm, key=lambda t: -tm[t]['win'][0]): print(t, d['advice'][t]['next'], tm[t]['win'], tm[t]['next'])
