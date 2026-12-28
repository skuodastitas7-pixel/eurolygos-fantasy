"""Ar visi duomenys siekia paskutinį turą. python3 tools/stale.py  (0 pasenusių = galima publikuoti)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda f: json.load(open(os.path.join(ROOT, f)))
d, x, H, G = J('data.json'), J('data-x.json'), J('hist.json'), J('hist/g/2026.json'); R = d['rounds_played']; e = d['euroleague']; X = d['x5']; bad = []
def ck(n, v, want):
    if v != want: bad.append((n, v, want))
ck('box_games', X['box_games'], 10 * R); ck('PIR turai', len(X['pir']['rounds']), R); ck('refs', x['refs']['games_n'], 10 * R); ck('onoff', x['onoff']['games'], 10 * R); ck('hist/g', len(G['g']), 10 * R)
ck('elhist g', x['elhist']['seasons'][-1]['g'], R); ck('hist 26/27 g', H['seasons']['26/27']['g'], R); ck('adv', d['adv_meta']['through'], R); ck('next_round', e['next_round'], R + 1); ck('linijos', len(X['lines']), sum(g[1] == R + 1 for g in e['games']))
ck('linijų turas', {g[1] for g in e['games'] for l in X['lines'] if g[0] == l['id']}, {R + 1}); ck('sim likę', X['sim']['left'], sum(g[5] is None for g in e['games'])); ck('minučių korekcija (sc)', sum('sc' not in p['proj'] for v in d['rosters'].values() for p in v), 0); ck('koeficientai', d['odds']['history'][-1]['before'], R + 1)
ck('best', sum(str(g[0]) not in e['best'] for g in e['games'] if g[5] is not None), 0); ck('bx', sum(str(g[0]) not in e['bx'] for g in e['games'] if g[5] is not None), 0)
for c, k in e['clubs'].items(): ck('klubo tvarkaraštis ' + c, [n[0] for n in k['next']], list(range(R + 1, min(38, R + 5) + 1))); ck('klubo rungtynės ' + c, k['m'], R); ck('klubo adv ' + c, k['adv']['gp'], R); ck('margin ' + c, len(X['clubs'][c]['margin']), R)
ck('rotacija', max(int(r) for v in X['rotation'].values() for z in v for r in z[4]), R)
for a in d['advice'].values(): ck('advice.per', len(a['per']), 38 - R)
if any(k['after_loss'][1] + k['after_win'][1] != R - 1 or k[q][0] > k[q][1] for k in X['clubs'].values() for q in ('after_loss', 'after_win', 'long', 'top8')): bad.append('x5.clubs after_*: turi būti [pergalės, rungtynės]')
# grįžimo po traumos turas ne ankstesnis nei traumos tekste (tools/ret_date.py)
import ret_date, copy, redo
al = {p['id']: p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}
for i, lt, q, need, back, kind in ret_date.rows(d):
    if (back or 0) < need: bad.append(('grįžimo turas ' + i, back, f'ne anksčiau kaip {need} ({q})'))
for e in d['injuries']['entries']:
    p = al.get(e.get('id')); b = e.get('back')
    if not p: continue
    if (p.get('inj') or {}).get('back') != b: bad.append(('grįžimo turas žaidėjo ir traumų sąraše ' + e['id'], (p.get('inj') or {}).get('back'), b))
    if isinstance(b, int) and any(p['proj']['rr'][:max(0, b - R - 1)]): bad.append(('prognozė iki grįžimo turo ' + e['id'], p['proj']['rr'][:b - R - 1], 0))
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
inj = {e.get('id') for e in d['injuries']['entries']}; ck('sveikas žaidėjas = 100 %', [i for i, p in al.items() if i not in inj and (p['min'][-1] or 0) > 0 and p['proj']['p'] != 1], [])
# 0 min. = nežaidė; šiemet nežaidę; nežaisiantis kitą turą be termino; kortų kalendorius = turų prognozė (LOG 12-28)
free = lambda p: p['id'] not in inj and p.get('club') and p.get('proj'); on = lambda p: any((m or 0) > 0 for m in p['min'])
ck('paskutinį turą 0 min., o tikimybė 100 %', [i for i, p in al.items() if free(p) and p['pts'][-1] is not None and p['min'][-1] == 0 and p['proj']['p'] > .6], [])
ck('šiemet nežaidę: tikimybė per didelė', [i for i, p in al.items() if free(p) and not on(p) and (p['proj']['p'] > .1 or len(p['proj']['rr']) > 3 and p['proj']['rr'][3] > .2 * p['proj']['e'] * p['proj']['opp'][3])], [])
ck('nežais be termino: 2 turas per didelis', [e['id'] for e in d['injuries']['entries'] if e.get('id') in al and e['status'] == 'Out' and e['kind'] == 'short' and not e.get('back') and not any(w in (e.get('lt') or '') for w in ('mėnes', 'grįžti tikimasi')) and al[e['id']].get('club') and len(al[e['id']]['proj']['rr']) > 1 and al[e['id']]['proj']['rr'][1] > .48 * al[e['id']]['proj']['e'] * al[e['id']]['proj']['opp'][1] + .02], [])
ck('kortų kalendoriaus sudėtis = turų prognozė', [t for t, v in d['cardplan'].items() if [x['v'] for x in v['rows']] != d['advice'][t]['per']], [])
half = lambda r: r >= 20
for t, a in d['advice'].items():
    for k, n in (('tc_free', 'Triple Captain'), ('bb_free', 'Bench Boost')): ck(f'laisva korta {n} {t}', bool(a[k]), not any(s['team'] == t and s['card'] == n and half(s['round']) == half(R + 1) for s in d['specials']))
print('pasenę:', len(bad)); [print('  ', b) for b in bad]
if e.get('expert') is None and (d.get('expert') or {}).get('round') != R + 1: print('  pastaba: ekspertų patarimai', (d.get('expert') or {}).get('round'))
