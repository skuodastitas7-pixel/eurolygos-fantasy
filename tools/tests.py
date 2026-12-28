"""Dėsningumų patikra su visais sužaistais turais (lentelė „Kas veikia, o kas ne“). Paleisti po kiekvieno turo, po redo.py:
  python3 tools/tests.py        # įrašo d.proj_meta.tests ir d.proj_meta.known
Taisyklė: „Veikia“, kai paklaida sumažėja bent 0,3 % arba vidutinis poveikis didesnis nei 2 standartinės paklaidos."""
import json, os, sys, copy, statistics as S, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3 as M, el_stats as E
ROOT = M.ROOT; F = os.path.join(ROOT, 'data.json'); d = json.load(open(F)); R = d['rounds_played']; R0 = 8
lt = lambda x, k=1: f'{x:.{k}f}'.replace('.', ',').replace('-', '−'); sg = lambda x, k=1: ('+' if x > 0 else '') + lt(x, k); nn = lambda n: f'{n:,}'.replace(',', ' ')
c = copy.deepcopy(d); c['injuries']['entries'] = []; al = [p for t in c['rosters'] for p in c['rosters'][t]] + c['free_agents']
for p in al: p['inj'] = None
G = {}; clubr = collections.defaultdict(set)
for g in d['euroleague']['games']:
    if g[5] is not None: G[(g[3], g[1])] = (g, 1); G[(g[4], g[1])] = (g, 0); clubr[g[3]].add(g[1]); clubr[g[4]].add(g[1])
bt = {}
for r in range(R0, R + 1): bt[r] = M.project(c, cut=r - 1)[0]
# eilutės: tik žaidę, bent 3 rungtynės iki turo
D = []
for r in range(R0, R + 1):
    rt = E.ratings([g for g in d['euroleague']['games'] if g[1] < r], list(d['euroleague']['clubs']))
    for p in al:
        q = bt[r].get(p['id'])
        if not q or q['n'] < 3 or not q['rr'] or q['p'] <= 0 or p['pts'][r - 1] is None or (p['club'], r) not in G: continue
        pv = [v for v in p['pts'][:r - 1] if v is not None]; mn = [m for m in p['min'][:r - 1] if m]; g, h = G[(p['club'], r)]
        D.append(dict(r=r, p=p, x=q['rr'][0] / q['p'], y=p['pts'][r - 1], a=S.mean(pv), md=S.median(pv), dm=S.mean(mn[-3:]) - S.mean(mn) if len(mn) >= 5 else None, e=q['e'], mf=q.get('mf', 1),
                      own=p['own'][r - 1], opp=g[4] if h else g[3], sp=(rt[g[3]] - rt[g[4]] + 3) * (1 if h else -1)))
mae = lambda f, L=D: S.mean(abs(f(z) - z['y']) for z in L); eff = lambda L: (S.mean(z['y'] - z['x'] for z in L), S.stdev(z['y'] - z['x'] for z in L) / len(L) ** .5) if len(L) > 5 else (0, 9)
B = mae(lambda z: z['x']); T = []; rng = f'{R0}–{R} turai'
def add(k, txt, ok): T.append([k, txt, 'ok' if ok else 'no']); print('+' if ok else '-', k, '|', txt)
def better(new, base=B): return new < base * .997
add('Mūsų prognozė vietoj sezono vidurkio', f'paklaida {lt(B, 2)} prieš {lt(mae(lambda z: z["a"]), 2)} FPTS ({nn(len(D))} atvejų, {rng})', better(B, mae(lambda z: z['a'])))
v = mae(lambda z: z['md']); add('Mediana vietoj vidurkio', f'paklaida {lt(v, 2)}, sezono vidurkio {lt(mae(lambda z: z["a"]), 2)}', better(v, mae(lambda z: z['a'])))
def walk(corr):   # korekcija mokoma tik iš ankstesnių turų
    e = []
    for r in range(R0 + 4, R + 1):
        tr = [z for z in D if z['r'] < r]; f = corr(tr); e += [(abs(f(z) - z['y']), abs(z['x'] - z['y'])) for z in D if z['r'] == r]
    return S.mean(a for a, _ in e), S.mean(b for _, b in e)
def slope(key):
    def fit(tr):
        L = [z for z in tr if z[key] is not None]; mx = S.mean(z[key] for z in L); b = sum((z[key] - mx) * (z['y'] - z['x']) for z in L) / (sum((z[key] - mx) ** 2 for z in L) or 1); return lambda z: z['x'] + (b * z[key] if z[key] is not None else 0)
    return fit
n, b = walk(slope('dm')); hi = [z for z in D if z['dm'] is not None and z['dm'] >= 4]; m, se = eff(hi); add('Minutės išaugo per 3 rungtynes', f'kitose rungtynėse {sg(m)} FPTS, palyginti su prognoze ({nn(len(hi))}), paklaida su priedu {lt(n, 2)} prieš {lt(b, 2)}', better(n, b))
n, b = walk(slope('sp')); hi = [z for z in D if z['sp'] >= 8]; lo = [z for z in D if z['sp'] <= -8]; add('Didelis favoritas ar autsaideris', f'favoritai {sg(eff(hi)[0])}, autsaideriai {sg(eff(lo)[0])} FPTS, paklaida su priedu {lt(n, 2)} prieš {lt(b, 2)}', better(n, b))
def posopp(tr):
    q = collections.defaultdict(list); [q[(z['opp'], z['p']['pos'])].append(z['y'] - z['x']) for z in tr]; return lambda z: z['x'] + (lambda L: sum(L) / (len(L) + 60) if L else 0)(q.get((z['opp'], z['p']['pos'])))
n, b = walk(posopp); add('Varžovo gynyba prieš poziciją', f'paklaida su priedu {lt(n, 2)} prieš {lt(b, 2)} tik su bendru varžovo poveikiu', better(n, b))
st = [z for z in D if z['e'] >= 16]; m, se = eff(st); bs = mae(lambda z: z['x'], st); w = min((mae(lambda z, k=k: z['x'] + k * (z['e'] - 16), st), k) for k in (.1, .2, .3)); add('Žvaigždžių prognozių didinimas', f'16+ FPTS žaidėjai surinko {sg(m)} daugiau nei prognozuota ({len(st)}), bet pakėlus prognozę paklaida beveik ta pati: {lt(w[0], 2)} prieš {lt(bs, 2)}' if m > 0 else f'nuokrypis {sg(m)} FPTS ({len(st)})', better(w[0], bs))
ow = [z for z in D if z['own']]; m, _ = eff(ow); n = mae(lambda z: z['x'] * 1.08, ow); b = mae(lambda z: z['x'], ow); add('Komandų žaidėjų prognozių didinimas 8 %', f'nuokrypis {sg(m)} FPTS, paklaida {lt(n, 2)} prieš {lt(b, 2)}', better(n, b))
# minučių perskirstymas, žinant, kas žaidė
K = []
for r in range(R0, R + 1):
    q = copy.deepcopy({p['id']: bt[r][p['id']] for p in al if p['id'] in bt[r]})
    for p in al:
        z = q.get(p['id'])
        if not z or not z['rr'] or z['p'] <= 0: continue
        z['rr'][0] /= z.get('mf', 1) * z['p']; z['p'] = z['pm'] = 1 if p['pts'][r - 1] is not None else 0; z['b0'] = z['rr'][0]
    M.redistribute(al, q, r - 1)
    K += [(z['b0'], z['rr'][0], z['mf'], p['pts'][r - 1]) for p in al for z in [q.get(p['id'])] if z and 'b0' in z and z['p'] and z['n'] >= 3]
ks = lambda L, i: dict(bias=round(S.mean(z[i] - z[3] for z in L), 2), mae=round(S.mean(abs(z[3] - z[i]) for z in L), 3), n=len(L)); up = [z for z in K if z[2] > 1.05]; dn = [z for z in K if z[2] < .95]
d['proj_meta']['known'] = dict(rounds=[R0, R], base=ks(K, 0), redis=ks(K, 1), up_base=ks(up, 0), up_redis=ks(up, 1), down_base=ks(dn, 0), down_redis=ks(dn, 1)); kn = d['proj_meta']['known']; print(kn)
add('Minučių perskirstymas dėl traumų', f'kai pozicijos draugai nežaidžia, prognozė per žema {lt(-kn["up_base"]["bias"], 2)} FPTS, su korekcija {lt(-kn["up_redis"]["bias"], 2)} ({len(up)}), įskaityta į prognozę', abs(kn['up_redis']['bias']) < abs(kn['up_base']['bias']) and kn['redis']['mae'] <= kn['base']['mae'])
# tikimybė žaisti pagal praleistų turų seriją
C = collections.defaultdict(list)
for p in al:
    if not p.get('club'): continue
    for r in range(3, R + 1):
        if r not in clubr[p['club']] or not any(M.on_court(p, q) for q in range(1, r)): continue
        k = 0
        for q in range(r - 1, 0, -1):
            if q not in clubr[p['club']]: continue
            if not M.on_court(p, q): k += 1
            else: break
        C[0 if k == 0 else 1 if k == 1 else 3 if k <= 5 else 6].append(M.on_court(p, r))   # 0 min. = nežaidė
pc = lambda k: f'{round(100 * S.mean(C[k]))} %'; add('Tikimybė žaisti pagal praleistus turus', f'žaidęs paskutinį turą žaidžia {pc(0)}, praleidęs vieną {pc(1)}, 2–5 turus {pc(3)}, 6 ir daugiau {pc(6)} ({nn(sum(map(len, C.values())))} atvejų)', True)
# ar turo favorito šansai ne per dideli: kiek favoritų laimėjo ir kokia tokio ar mažesnio skaičiaus tikimybė pagal paskelbtus šansus
H = [x for x in d['odds']['history'] if x.get('winner')]; q = [1.0]; hit = 0; ex = 0
for x in H:
    fv = max(x['teams'], key=lambda t: x['teams'][t]['next'][0]); z = x['teams'][fv]['next'][0]; hit += fv == x['winner']; ex += z
    q = [(q[i] if i < len(q) else 0) * (1 - z) + (q[i - 1] * z if i else 0) for i in range(len(q) + 1)]
pv = sum(q[:hit + 1]); add('Turo favorito šansai', f'favoritas laimėjo {hit} iš {len(H)} turų, pagal koeficientus laukta {lt(ex)}. Tiek ar mažiau pasitaiko {round(100 * pv)} % atvejų, ' + ('todėl tai gali būti atsitiktinumas' if pv >= .05 else 'šansai per dideli'), pv >= .05)
import subprocess
for x in ('cap', 'fa', 'card', 'idea', 'lu'):   # vienas patarimas prieš planą, laisvųjų agentų patarimai
    z = subprocess.run([sys.executable, 'tools/%s_test.py' % x, 'w'], capture_output=True, text=True); print(z.stdout.strip().split('\n')[-1] or z.stderr[-300:])
    if z.returncode: sys.exit(f'NEPAVYKO tools/{x}_test.py, lentelė „Kas veikia“ neatnaujinta\n' + z.stderr[-600:])
pm = json.load(open(F))['proj_meta']; d['proj_meta'].update(cap=pm['cap'], fa=pm['fa'], cards=pm['cards'], ideas=pm['ideas'], lu=pm['lu']); c, f = pm['cap'], pm['fa']
add('Kapitono planas per kelias dienas', f'raištį pirmiausia davus anksčiau žaidžiančiam ir prireikus perkėlus, kapitonas surenka vid. {lt(c["plan"])} FPTS, neperkeliant {lt(c["one"])}, dalyvių pasirinkti kapitonai {lt(c["own"])} ({c["n"]} sudėtys)', c['plan'] > c['one'])
add('Laisvųjų agentų patarimai', f'patarta gauti +{lt(f["say"])} FPTS per turą, iš tikrųjų gauta {"+" if f["got"] >= 0 else ""}{lt(f["got"])}, pasiteisino {round(100 * f["ok"])} % patarimų ({f["n"]})', f['got'] > 0 and f['ok'] > .5)
lz = pm['lu']; add('Patariama sudėtis', f'su kapitono planu būtų surinkusi vid. {lt(lz["adv"])} FPTS, dalyvių sudėtys surinko {lt(lz["own"])} ({lz["n"]} sudėtys)', lz['adv'] > lz['own'])
i1, i2 = pm['ideas']['1'], pm['ideas']['2']; add('Mainų pasiūlymai', f'1 už 1: žadėta +{lt(i1["say"])}, gauta {sg(i1["got"])} FPTS per turą, pasiteisino {round(100 * i1["ok"])} % ({i1["n"]}), 2 už 2: žadėta +{lt(i2["say"])}, gauta {sg(i2["got"])}, pasiteisino {round(100 * i2["ok"])} % ({i2["n"]})', i1['ok'] >= .57 and i1['got'] > .3)
# pozicijos ir namų pataisa: taikyti tik jei kvadratinė paklaida sumažėja bent 2 SE, palyginti su bendru daugikliu
sq = lambda f: [S.mean((z['y'] - f(z)) ** 2 - (z['y'] - z['x'] * 1.053) ** 2 for z in D if z['r'] == r) for r in range(R0, R + 1)]; hm = lambda z: G[(z['p']['club'], z['r'])][1]
m2 = d['proj_meta']['model2']; cb = S.mean(z['y'] - z['x'] for z in D if z['p']['pos'] == 'C' and z['x'] >= 8)
for nm, f, tx in (('Didesnės centrų prognozės', lambda z: z['x'] * (1.106 if z['p']['pos'] == 'C' else 1.037), f'centrai surenka {sg(cb)} FPTS daugiau nei prognozuota, bet antroje sezono dalyje skirtumas išnyko'),
                  ('Mažesnė namų nauda', lambda z: z['x'] * 1.053 / (m2['home'] if hm(z) else m2['away']) * (1.04 if hm(z) else .96), 'šį sezoną namų nauda mažesnė nei 2021–2025 m.')):
    v = sq(f); m, se = S.mean(v), S.stdev(v) / len(v) ** .5; add(nm, f'{tx}, paklaidos pokytis {sg(m, 2)} (atsitiktinė riba ±{lt(2 * se, 2)})', m < -2 * se)
k = pm['cards']; add('Kortų vertės prognozė', f'Triple Captain tikra nauda: spėta vid. {lt(k["tc_say"])}, gauta {lt(k["tc_got"])} FPTS, Bench Boost: spėta {lt(k["bb_say"])}, gauta {lt(k["bb_got"])} ({k["n"]} sudėtys)', abs(k['tc_say'] - k['tc_got']) < 1.5 and abs(k['bb_say'] - k['bb_got']) < 1.5)
sp = d['proj_meta'].get('spread')
if sp: add('30+ FPTS tikimybė', f'vidutiniškai spėta {lt(100 * sp["p30"])} %, iš tikrųjų 30+ surinkta {lt(100 * sp["r30"])} % atvejų, į 80 % ribas pateko {round(100 * sp["in80"])} % ({nn(sp["n"])})', abs(sp['p30'] - sp['r30']) < .015)
GN = lambda t, r: sum(s['gain'] for s in d['specials'] if (s['team'], s['round']) == (t, r))   # prognozė prieš turą kortų neturi
E = [r['scores'][t] - GN(t, r['round']) - v['exp'] for h in d['odds']['history'] for r in d['rounds'] if r['round'] == int(h['before']) for t, v in h['teams'].items()]
sdc = d['odds']['params']['sd']; ic = S.mean(abs(x) < 1.2816 * sdc for x in E); add('Komandos taškų ribos', f'80 % ribos plotis ±{round(1.2816 * sdc)} FPTS, į jas pateko {round(100 * ic)} % komandų rezultatų ({len(E)})', .74 <= ic <= .86)
d['proj_meta']['tests'] = dict(r=R, rows=T); json.dump(d, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
