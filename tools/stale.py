"""Ar visi duomenys siekia paskutinį turą. python3 tools/stale.py  (0 pasenusių = galima publikuoti, kitaip exit kodas 1)"""
import json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda f: json.load(open(os.path.join(ROOT, f)))
d, x, H, G = J('data.json'), J('data-x.json'), J('hist.json'), J('hist/g/2026.json'); R = d['rounds_played']; e = d['euroleague']; X = d['x5']; bad = []
LV = bool(d.get('live')); done = lambda g: g[5] is not None and (g[1] <= R or not LV)   # turo metu R+1 rezultatai jau yra, o statistika dar iki R
from el_live import inj_status, ppd, ppd_left
PL = ppd_left(d, R); GN = 10 * R - len(PL); cm = lambda c: R - sum(c in g for g in PL); PP = ppd(d)   # perkeltos ir dar nesužaistos rungtynės
def ck(n, v, want):
    if v != want: bad.append((n, v, want))
NX = [g for g in e['games'] if g[1] == R + 1]
if LV and NX: ck(f'{R + 1} turas baigtas, paleisk fin.py', all(g[5] is not None for g in NX if (g[3], g[1]) not in PP), False)
ck('box_games', X['box_games'], GN); ck('PIR turai', len(X['pir']['rounds']), R); ck('refs', x['refs']['games_n'], GN); ck('onoff', x['onoff']['games'], GN); ck('hist/g', len(G['g']), GN)
ck('elhist g', x['elhist']['seasons'][-1]['g'], R); ck('hist 26/27 g', H['seasons']['26/27']['g'], R); ck('adv', d['adv_meta']['through'], R); ck('next_round', e['next_round'], R + 1); ck('linijos', len(X['lines']), sum(g[1] == R + 1 for g in e['games']))
ck('linijų turas', {g[1] for g in e['games'] for l in X['lines'] if g[0] == l['id']}, {R + 1}); ck('sim likę', X['sim']['left'], sum(g[5] is None for g in e['games'])); ck('klubų lažybų poros', sorted(X['sim'].get('pairs') or {}), sorted(b['ca'] + '>' + b['cb'] for b in d.get('bets_open') or [] if b.get('kind') == 'el')); ck('minučių korekcija (sc)', sum('sc' not in p['proj'] for v in d['rosters'].values() for p in v), 0); ck('koeficientai', d['odds']['history'][-1]['before'], R + 1)
ck('best', sum(str(g[0]) not in e['best'] for g in e['games'] if done(g)), 0); ck('bx', sum(str(g[0]) not in e['bx'] for g in e['games'] if done(g)), 0)
for c, k in e['clubs'].items(): q = [n[0] for n in k['next']]; ck('klubo tvarkaraštis ' + c, q, list(range(R + 1 + (LV and k['m'] > cm(c)), min(38, R + 5 + (LV and k['m'] > cm(c))) + 1))); ck('klubo palankumas ' + c, abs(sum(n[3] - 1 for n in k['next'][:3]) / max(1, len(k['next'][:3])) - k['ease3']) < 2e-4, True); ck('klubo rungtynės ' + c, k['m'], cm(c) + (LV and k['m'] > cm(c))); ck('klubo adv ' + c, k['adv']['gp'], cm(c)); ck('margin ' + c, len(X['clubs'][c]['margin']), k['m'])
ck('rotacija', max(int(r) for v in X['rotation'].values() for z in v for r in z[4]), R)
for a in d['advice'].values(): ck('advice.per', len(a['per']), 38 - R)
if any(k['after_loss'][1] + k['after_win'][1] != e['clubs'][c]['m'] - 1 or k[q][0] > k[q][1] for c, k in X['clubs'].items() for q in ('after_loss', 'after_win', 'long', 'top8')): bad.append('x5.clubs after_*: turi būti [pergalės, rungtynės]')
# grįžimo po traumos turas ne ankstesnis nei traumos tekste (tools/ret_date.py)
import ret_date, copy, redo
al = {p['id']: p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}
for i, lt, q, need, back, kind in ret_date.rows(d):
    if (back or 0) < need: bad.append(('grįžimo turas ' + i, back, f'ne anksčiau kaip {need} ({q})'))
for e in d['injuries']['entries']:
    p = al.get(e.get('id')); b = e.get('back')
    if not p: continue
    if not p.get('inj') or p['inj']['status'] != e['status_lt']: bad.append(('traumų sąrašo ir žaidėjo būsena ' + e['id'], (p.get('inj') or {}).get('status'), e['status_lt']))
    if (p.get('inj') or {}).get('back') != b: bad.append(('grįžimo turas žaidėjo ir traumų sąraše ' + e['id'], (p.get('inj') or {}).get('back'), b))
    if isinstance(b, int) and any(v for i, v in enumerate(p['proj']['rr'][:max(0, b - R - 1)]) if (p['club'], R + 1 + i) not in PP): bad.append(('prognozė iki grįžimo turo ' + e['id'], p['proj']['rr'][:b - R - 1], 0))
ck('traumos žyma = p.inj', [i for i, p in al.items() if p['status'] != inj_status(p)], [])
ck('kitų 5 turų prognozė', [i for i, p in al.items() if (p.get('proj') or {}).get('rr') and abs(p['proj']['n5'] - sum(p['proj']['rr'][:5]) / len(p['proj']['rr'][:5])) > .006], [])
# kas keičiasi po mainų ir praėjusių turų vertinimas: turi sutapti su redo.owners ir redo.hindsight
c = copy.deepcopy(d); redo.owners(c); redo.hindsight(c)
ck('drafto „Kur dabar“', [a['name'] for a, b in zip(d['draft'], c['draft']) if a != b], []); ck('sudėties vidurkis ir vieta', [a['id'] for a, b in zip(d['managers'], c['managers']) if a != b], []); ck('praėjusių turų vertinimas', [t for t in c['hindsight'] if d['hindsight'].get(t) != c['hindsight'][t]], [])
for k in ('tests', 'cap', 'fa', 'cards', 'ideas', 'lu'): ck('patikimumo lentelė ' + k, (d['proj_meta'].get(k) or {}).get('r'), R)
ck('minučių perskirstymo testas', (d['proj_meta'].get('known') or {}).get('rounds', [0])[-1], R)
ck('klubų tempas vienodas', [c for c, k in d['euroleague']['clubs'].items() if k['adv']['poss'] != X['lmeta']['pace'][c]], []); ck('startinio penketo svoriai', sum(len(z) != 6 for v in X['rotation'].values() for z in v), 0)
ck('istorijos rekordai', H['gl'].get('last'), R); ck('klubų sezonai 0-0 (išskyrus anuliuotus 21/22)', [(y, i) for y, s in H['seasons'].items() for i, t in s['tm'].items() if not t[1] + t[2] and y != '21/22'], [])
# mainai: skaičius ir kreditai turi sutapti su sandorių sąrašu ir BasketNews likučiu
for t, v in d['transfer_stats'].items():
    k = d['credits']['teams'][t]; ck('mainų skaičius ' + t, v['trades'], sum(z['kind'] == 'trade' and not z.get('undo') and t in (z['a'], z['b']) for g in d['transfers'] for z in g['deals'])); ck('kreditų likutis ' + t, k['bal'], d['credits']['start'] - k['fa'] + k['tin'] - k['tout']); ck('mainų kreditai ' + t, v['trade_net'], k['tin'] - k['tout'])
ck('sezono tempas = turų vidurkis', [t for t, a in d['advice'].items() if abs(a['season'] - sum(a['per']) / len(a['per'])) > .006], []); ck('žaidėjo sezono prognozė = turų vidurkis', [i for i, p in al.items() if (p.get('proj') or {}).get('rr') and abs(p['proj']['season'] - sum(p['proj']['rr']) / len(p['proj']['rr'])) > .006], [])
# vartotojo taisyklė: žaidęs paskutinį turą ir nesantis traumų sąraše = 100 % kitam turui
inj = {e.get('id') for e in d['injuries']['entries']}; lk = d['injuries'].get('lock') or {}; inj |= set(lk['p']) if LV and lk.get('r') == R + 1 else set()   # turo metu jau žaidusių klubų tikimybė lieka kaip prieš rungtynes
ck('sveikas žaidėjas = 100 %', [i for i, p in al.items() if i not in inj and (p['club'], R + 1) not in PP and (p['min'][-1] or 0) > 0 and p['proj']['p'] != 1], [])
# 0 min. = nežaidė; šiemet nežaidę; nežaisiantis kitą turą be termino; kortų kalendorius = turų prognozė (LOG 12-28)
free = lambda p: p['id'] not in inj and not {(p.get('club'), R + k) for k in (1, 2, 4)} & PP and p.get('club') and p.get('proj'); on = lambda p: any((m or 0) > 0 for m in p['min'])
ck('paskutinį turą 0 min., o tikimybė 100 %', [i for i, p in al.items() if free(p) and p['pts'][-1] is not None and p['min'][-1] == 0 and p['proj']['p'] > .6], [])
ck('šiemet nežaidę: tikimybė per didelė', [i for i, p in al.items() if free(p) and not on(p) and (p['proj']['p'] > .1 or len(p['proj']['rr']) > 3 and p['proj']['rr'][3] > .2 * p['proj']['e'] * p['proj']['opp'][3])], [])
ck('nežais be termino: 2 turas per didelis', [e['id'] for e in d['injuries']['entries'] if e.get('id') in al and e['status'] == 'Out' and e['kind'] == 'short' and not e.get('back') and not any(w in (e.get('lt') or '') for w in ('mėnes', 'grįžti tikimasi')) and al[e['id']].get('club') and (al[e['id']]['club'], R + 2) not in PP and len(al[e['id']]['proj']['rr']) > 1 and al[e['id']]['proj']['rr'][1] > .48 * al[e['id']]['proj']['e'] * al[e['id']]['proj']['opp'][1] + .02], [])
ck('kortų kalendoriaus sudėtis = turų prognozė', [t for t, v in d['cardplan'].items() if [x['v'] for x in v['rows']] != d['advice'][t]['per']], [])
half = lambda r: r >= 20
for t, a in d['advice'].items():
    for k, n in (('tc_free', 'Triple Captain'), ('bb_free', 'Bench Boost')): ck(f'laisva korta {n} {t}', bool(a[k]), not any(s['team'] == t and s['card'] == n and half(s['round']) == half(R + 1) for s in d['specials']))
# žaidėjų sumos, ankstesnis klubas ir PIR = oficialūs protokolai (hist/g/2026.json)
import el_hist
e = d['euroleague']; T = defaultdict(lambda: [0] * 17); C = {}; ga = {v: g for g in e['games'] for v in [e['bx'].get(str(g[0]))] if v}; ix = [1, 2, 10, 9, 11, 12, 14, 13, 16, 18, 3, 4, 5, 6, 7, 8]
for g in G['g']:
    for k in (0, 1):
        for r in g[10 + k]:
            i = G['site'].get(r[0]); C[(i, g[3])] = ga[g[0]][3 + k]
            if r[1] > 0 and (C[(i, g[3])], g[3]) not in PP: T[i] = [a + b for a, b in zip(T[i], [1] + [r[j] for j in ix])]
ck('taškai = dvitaškiai, tritaškiai ir baudos', [i for i, p in al.items() if p.get('bs') and p['bs'][2] != 2 * p['bs'][11] + 3 * p['bs'][13] + p['bs'][15]], [])
ck('žaidėjo sezono sumos = protokolai', [i for i, p in al.items() if (p.get('bs') or [0] * 17) != T[i]], [])
ck('žaidėjo klubas praėjusiuose turuose = protokolai', [(i, r) for (i, r), c in C.items() if i in al and al[i].get('club') and (al[i].get('cl') or {}).get(str(r), al[i]['club']) != c], [])
ck('PIR = protokolai', [i for i, p in al.items() if p.get('adv') and T[i][0] and abs(p['adv']['pir'] - T[i][10] / T[i][0]) > .0501], [])
# istorija: sezonų lentelės iš visų protokolų, lyderis pagal svetainės taisyklę (bent 60 % rungtynių), tas pats žaidėjas vienu įrašu
E = {s['y']: s for s in x['elhist']['seasons']}
for y, S in zip(range(2000, 2026), H['years']):
    q = [r for g in J(f'hist/g/{y}.json')['g'] if g[2] in ('RS', 'TS') for r in g[10] + g[11] if el_hist.played(r)]; w = H['seasons'][S]; m = max((r for r in w['rows'] if r[2] >= .6 * w['g']), key=lambda r: r[3])
    ck(f'istorijos {S}: žaidėjų rungtynės', sum(r[2] for r in w['rows']), len(q)); ck(f'istorijos {S}: FPTS', abs(sum(r[4] for r in w['rows']) - sum(r[21] for r in q)) < 50, True); ck(f'istorijos {S}: MVP', E[S]['mvp'], m[0])
ck('26/27 lentelė = rungtynių žurnalai', [r[0] for r in H['seasons']['26/27']['rows'] if (H['gl']['agg'].get(str(r[0])) or [0])[0] < r[2]], [])
ck('geriausias istorijos sezonas', x['elhist']['best'][0][6], max(s['top'][0]['f'] for s in E.values() if not s['live']))
D = defaultdict(list); born = lambda t: t and (__import__('datetime').date.fromisoformat(t) - __import__('datetime').date(1970, 1, 1)).days
for k, p in H['players'].items(): D[(el_hist.nm(p[0]), p[5] and round(p[5] / 86400))].append(k)
for k, n in H['gl']['names'].items():
    if k not in H['players'] and k not in H['gl']['same']: D[(el_hist.nm(n[0]), born(n[4]))].append(k)
ck('istorijoje žaidėjas dviem įrašais', [v for k, v in D.items() if k[1] is not None and len(v) > 1], []); ck('sujungti istorijos įrašai veda į esamą žaidėją', [a for a, b in H['gl']['same'].items() if b not in H['players'] or a in H['players']], [])
# rankiniai žingsniai po turo (turo metu netikrinama: jie daromi turui pasibaigus)
if not LV:
    ck('traumų sąrašas kitam turui (ref)', sorted({(v.get('ref'), v['kind']) for v in d['injuries']['entries'] if v.get('ref') != R + 1 and v['kind'] not in ('season', 'indefinite')}, key=str), []); ck('traumų sąrašas (naujausias ref)', max(v.get('ref') or 0 for v in d['injuries']['entries']), R + 1)
    ck('vietinės lygos rungtynės (tools/dom.py)', (d.get('dom') or {}).get('r'), R + 1); ck('traumų sąrašo nuotrauka (inj_snap.py)', [d['injuries']['snap'][-1][k] for k in 'ur'], [d['injuries']['updated'], R + 1])
    ck('turo apžvalga', max(max(v['rounds']) for v in J('reviews.json') if v.get('kind') == 'round'), R)
    A = [(p['adv']['gp'], p['bs'][0]) for p in al.values() if p.get('adv') and p.get('bs')]; ck('pažangi statistika (adv): nesutampa rungtynių skaičius', sum(a != b for a, b in A) > .1 * len(A) or max(a for a, _ in A) < max(b for _, b in A), False)
print('pasenę:', len(bad)); [print('  ', b) for b in bad]
if e.get('expert') is None and (d.get('expert') or {}).get('round') != R + 1: print('  pastaba: ekspertų patarimai', (d.get('expert') or {}).get('round'))
sys.exit(bool(bad))
