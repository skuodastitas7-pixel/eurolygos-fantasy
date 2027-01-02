"""Kreditų vertė FPTS ir mainų prognozė (2026-12-25).
Kreditų vertė = kiek FPTS per turą komanda gali nusipirkti iš laisvųjų agentų rinkos su tiek kreditų.
Kaina: rinkos k (kreditai už 1 FPTS per turą vienam likusiam turui), iš šio sezono įsigijimų nuo 8 turo,
imamas viršutinis kvartilis, nes geriausius laisvuosius agentus perka keli norintys.
python3 tools/credits.py [data.json]   (įrašo d.credits.k ir naujausių mainų 'ev')
"""
import json, sys, os, statistics as S
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lineup import opt
SC = 1.0561
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def market_k(d):
    allp = [p for t in d['rosters'] for p in d['rosters'][t]] + d['free_agents']
    v = []
    for g in d['transfers']:
        r = g['round']
        if r < 8: continue
        for i, x in enumerate(g['deals']):
            if x['kind'] != 'fa': continue
            inn = [p for p in allp if any(m[0] == r and m[1] == i and m[3] == x['team'] for m in p.get('moves', []))]
            out = [p for p in allp if any(m[0] == r and m[1] == i and m[2] == x['team'] for m in p.get('moves', []))]
            if not inn or not out: continue
            a = [q for q in inn[0]['pts'][:r - 1] if q is not None]; b = [q for q in out[0]['pts'][:r - 1] if q is not None]
            if len(a) < 3 or len(b) < 3: continue
            gain = S.mean(a[-8:]) - S.mean(b[-8:])
            if gain > 0.5: v.append(x['credits'] / (gain * (39 - r)))
    q = S.quantiles(v, n=4)
    return round(q[2], 3), round(S.median(v), 3), len(v)

def per_round(ros, R, step=1):
    ks = range(0, 38 - R, step)
    return S.mean(opt(ros, lambda p, k=k: (p['proj']['rr'][k] if p.get('proj') and len(p['proj'].get('rr') or []) > k else 0))[0] for k in ks) * SC

def credit_value(d, ros, C, k, R, taken=()):
    """FPTS per turą, kuriuos C kreditų leidžia nusipirkti (iki 3 pirkinių, godžiai pagal naudą)."""
    L = 38 - R; base = per_round(ros, R); ros = list(ros); left = C; gain_tot = 0; used = set(taken)
    fas = sorted([f for f in d['free_agents'] if f.get('proj') and f['proj'].get('rr')], key=lambda f: -f['proj']['season'])[:12]
    for _ in range(3):
        best = None
        for f in fas:
            if f['id'] in used: continue
            same = [p for p in ros if p['pos'] == f['pos']]
            if not same: continue
            drop = min(same, key=lambda p: p['proj']['season'] if p.get('proj') else 0)
            r2 = [f if p is drop else p for p in ros]
            g = per_round(r2, R) - base
            price = max(1, k * g * L)
            if g > 0.05 and price <= left and (best is None or g > best[0]): best = (g, price, f, drop, r2)
        if not best: break
        g, price, f, drop, r2 = best
        gain_tot += g; left -= price; used.add(f['id']); ros = r2; base = per_round(ros, R)
    return gain_tot

def eval_deal(d, x, k, R, bal_after, ros, mv):
    """ros: komandų sudėtys iškart po šių mainų (vėlesni mainai jau atšaukti)."""
    a, b = x['a'], x['b']
    got_a = [p for p, m in mv if m[3] == a]; got_b = [p for p, m in mv if m[3] == b]
    assert len(got_a) == len(x['b_gives']) and len(got_b) == len(x['a_gives']), (x['a'], x['b'], x['a_gives'], x['b_gives'])
    now_a = ros[a]; now_b = ros[b]
    pre_a = [p for p in now_a if p not in got_a] + got_b; pre_b = [p for p in now_b if p not in got_b] + got_a
    pl_a = per_round(now_a, R) - per_round(pre_a, R); pl_b = per_round(now_b, R) - per_round(pre_b, R)
    pay = x.get('a_pays') or 0     # a sumokėjo b
    ca1 = bal_after[a]; cb1 = bal_after[b]; ca0 = ca1 + pay; cb0 = cb1 - pay
    cr_a = credit_value(d, now_a, ca1, k, R) - credit_value(d, now_a, ca0, k, R)
    cr_b = credit_value(d, now_b, cb1, k, R) - credit_value(d, now_b, cb0, k, R)
    ros[a] = pre_a; ros[b] = pre_b          # atšaukiama, kad ankstesni mainai matytų savo būseną
    return {'r': R + 1, 'pl': [round(pl_a, 2), round(pl_b, 2)], 'cr': [round(cr_a, 2), round(cr_b, 2)]}

def normalize(d):
    """a_pays < 0 -> sukeičiamos pusės, kad a visada būtų mokėjusi komanda."""
    n = 0
    for g in d['transfers']:
        for x in g['deals']:
            if x['kind'] == 'trade' and (x.get('a_pays') or 0) < 0:
                x['a'], x['b'] = x['b'], x['a']; x['a_gives'], x['b_gives'] = x['b_gives'], x['a_gives']
                x['a_pays'] = -x['a_pays']
                if x.get('net_a') is not None: x['net_a'] = -x['net_a']
                n += 1
    return n

md = lambda t: ('0' if t[:2] >= '08' else '1') + t if t else ''   # datos be metų (MM-DD hh:mm): rugpjūtis-gruodis prieš sausį-liepą, kaip index.html mdKey

def run(d, out=False):
    R = d['rounds_played']
    k, kmed, n = market_k(d)
    d['credits']['k'] = {'k': k, 'median': kmed, 'n': n}
    bal = {t: c['bal'] for t, c in d['credits']['teams'].items()}
    g = d['transfers'][0]; ros = None
    if g['round'] == R + 1:
        # vertinama atbuline tvarka: vėlesnių mainų kreditai jau įskaityti likučiuose
        ros = {t: list(v) for t, v in d['rosters'].items()}
        al = [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]
        for i, x in sorted(enumerate(g['deals']), key=lambda z: (md(z[1].get('date') or g.get('fa_date') or ''), z[0]), reverse=True):
            mv = [(p, m) for p in al for m in p.get('moves') or [] if m[0] == R + 1 and m[1] == i]
            if x.get('undo'): bal[x['a']] -= x.get('net_a') or 0; bal[x['b']] += x.get('net_a') or 0; continue
            if x['kind'] == 'fa':
                t = x['team']; ros[t] = [p for p in ros[t] if not any(q is p and m[3] == t for q, m in mv)] + [p for p, m in mv if m[2] == t]; bal[t] += x.get('credits') or 0; continue
            x['ev'] = eval_deal(d, x, k, R, bal, ros, mv)
            pay = x.get('a_pays') or 0
            bal[x['a']] += pay; bal[x['b']] -= pay
    return ros if out else (k, kmed, n)

if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data.json')
    d = json.load(open(f)); print('apversta', normalize(d)); print('k', run(d))
    for x in d['transfers'][0]['deals']:
        if x.get('ev'): print(x['a'], x['b'], x['a_pays'], x['ev'])
    json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
