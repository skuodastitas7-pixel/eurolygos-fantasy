"""Skaičių patikra visuose puslapiuose. Iš repo šaknies, kai veikia python3 -m http.server 8765:
  python3 tools/audit.py [dalis/iš]   (pvz. 1/3; be argumento visi puslapiai; „duomenys“: tik data.json, be naršyklės)
Ieško neįmanomų reikšmių (procentai virš 100, 10--6, NaN, tuščios lentelės) ir tikrina, ar žaidėjo prognozė, vidurkis, tikimybė žaisti
bei komandos taškai ir koeficientai visuose puslapiuose sutampa su data.json."""
import asyncio, json, re, sys
from playwright.async_api import async_playwright
D = json.load(open('data.json')); N = D['rounds_played']; T = [m['id'] for m in D['managers']]
al = [p for v in list(D['rosters'].values()) + [D['free_agents']] for p in v]; P = {p['id']: p for p in al}
top = sorted(al, key=lambda p: -(p.get('avg') or 0)); some = [p['id'] for p in top[::6][:40]]
R = json.load(open('tools/routes.json')) + [f'eurolyga-turas-{N}', f'eurolyga-turas-{N+1}', f'elg-2026-{10*N}'] + ['komanda-' + t for t in T] + ['klubas-' + c.lower().replace('ž', 'z') for c in D['euroleague']['clubs']] + ['zaidejas-' + i for i in some]; R = list(dict.fromkeys(R))
if len(sys.argv) > 1 and '/' in sys.argv[1]: a, b = map(int, sys.argv[1].split('/')); R = R[a - 1::b]
JS = r"""()=>{const v=document.getElementById('view'),bad=[],rows=[];
const w=document.createTreeWalker(v,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(e.closest('style,script,option'))continue;const nt=e.closest('p.note,.nmore');const t=n.textContent;
 const m=t.match(/NaN|undefined|Infinity|\bnull\b|\d--\d|–-\d|--\d|\[object/);if(m)bad.push([m[0],t.trim().slice(0,60)]);const dd=t.match(/(^|[^\d.\w])\d{1,3}\.\d{1,2}(?![\d.])(?!\s?(d\b|val|png|MB))/);if(dd&&!/lapkrič|gruodž|\d{1,2}\.\d{2}\)|[Vv]ersija|12\.\d\d|11\.\d\d/.test(t))bad.push(['taškas vietoj kablelio',t.trim().slice(0,70)]);
 for(const q of t.matchAll(/([+−-]?)\s?(\d+(?:,\d+)?)\s?%/g)){const x=+q[2].replace(',','.');if(!nt&&!q[1]&&x>100&&!/sunkumas/.test(t))bad.push(['%>100',t.trim().slice(0,60)+' | '+(e.closest('section')?.querySelector('h3')?.textContent||'').slice(0,40)])}}
v.querySelectorAll('table').forEach(t=>{const h=t.tHead&&[...t.tHead.rows[t.tHead.rows.length-1].cells].map(c=>c.textContent.trim()),b=t.tBodies[0];if(!h||!b)return;if(!b.rows.length)bad.push(['tuščia lentelė',(t.closest('section')?.querySelector('h3')?.textContent||'').slice(0,50)]);
 const s=(t.closest('section')?.querySelector('h3')?.textContent||'').slice(0,40);for(const r of b.rows){if(r.cells.length!==h.length)continue;const a=r.querySelector('a[href^="#zaidejas-"]'),k=r.querySelector('a[href^="#komanda-"]');const kf=k&&(!a||(k.compareDocumentPosition(a)&4)),o={};h.forEach((x,i)=>{if(x in o)return;const w2=document.createTreeWalker(r.cells[i],NodeFilter.SHOW_TEXT);let z,q=[];while(z=w2.nextNode())if(z.textContent.trim())q.push(z.textContent.trim());o[x]=q.join('|')});rows.push([s,a?a.getAttribute('href').slice(10):null,kf?k.getAttribute('href').slice(9):null,o])}});
const st={};v.querySelectorAll('dl > div').forEach(d=>{const a=d.querySelector('dt'),b=d.querySelector('dd');if(a&&b&&!(a.textContent.trim() in st))st[a.textContent.trim()]=b.textContent.trim()});
return {bad,rows,st,emp:[...v.querySelectorAll('section')].filter(s=>s.offsetParent&&!s.classList.contains('sclosed')&&s.querySelector('h3')&&s.innerText.replace(/\s/g,'').length<s.querySelector('h3').innerText.replace(/\s/g,'').length+12&&!s.querySelector('svg,img,canvas,table,input,select')).map(s=>s.querySelector('h3').textContent.slice(0,50))}}"""
num = lambda s: (lambda m: float(m[0].replace('−', '-').replace(',', '.').replace(' ', '').replace('\xa0', '')) if m else None)(re.match(r'\s*[−-]?\d[\d\xa0 ]*(?:,\d+)?', s or ''))
S = {x['id']: x for x in D['standings']}; O = D['odds']['history'][-1]['teams']; bad = {}
def ck(rt, sec, who, what, got, want, tol):
    if got is not None and want is not None and abs(got - want) > tol: bad.setdefault(f'{what} nesutampa [{sec}]', []).append(f'{rt}: {who} rodo {got}, turi būti {want}')
def data():
    """Duomenų sumos: sudėtys = turo taškai, turai = bendri taškai, klubų pergalės, žaidėjų vidurkiai."""
    rs = {x['round']: x['scores'] for x in D['rounds']}; e = []
    for t in T:
        for r, L in D['lineups'][t].items():
            q = sum((x.get('counted') or 0) for x in L)
            if q is not None and q and abs(q - rs[int(r)][t]) > .02: e.append(f'sudėtis {t} {r} t.: {q} prieš {rs[int(r)][t]}')
        if abs(sum(x[t] for x in rs.values()) - S[t]['total']) > .01: e.append(f'suma {t}')
        for h in D.get('hindsight', {}).get(t) or []:
            r = h['r']
            if (h['act'] > h.get('opt', 1e9) + .01): e.append(f'hindsight {t} {r}: surinkta {h["act"]} > galima {h["opt"]}')
    G = [g for g in D['euroleague']['games'] if g[5] is not None]
    for c, k in D['euroleague']['clubs'].items():
        w = sum((g[5] > g[6]) == (g[3] == c) for g in G if c in g[3:5]); m = sum(c in g[3:5] for g in G)
        if (k['w'], k['m'], k['l']) != (w, m, m - w): e.append(f'klubas {c}: {k["w"]}-{k["l"]} prieš {w}-{m - w}')
    for p in al:
        v = [x for x in p['pts'] if x is not None]
        if v and p.get('avg') is not None and p['id'] not in ((D.get('live') or {}).get('pl') or {}) and abs(sum(v) / len(v) - p['avg']) > .02: e.append(f'vidurkis {p["id"]}: {p["avg"]} prieš {sum(v) / len(v):.2f}')
        if p.get('gp') is not None and p['gp'] != len(v): e.append(f'rungtynės {p["id"]}: {p["gp"]} prieš {len(v)}')
        q = p.get('proj') or {}
        if q and not (0 <= q.get('p', 0) <= 1 and q.get('x', 0) <= q.get('e', 0) * 1.6 + 1): e.append(f'prognozė {p["id"]}')
    for h in D['odds']['history'][-1:]:
        for k, want in (('win', 1), ('next', 1), ('top3', 3)):
            z = sum(x[k][0] for x in h['teams'].values())
            if abs(z - want) > .02: e.append(f'koeficientai {k}: tikimybių suma {z:.3f}, turi būti {want}')
    ex = D['odds']['history'][-1]['teams']; own = [p['id'] for v in D['rosters'].values() for p in v]; H = [x['total'] for x in D['standings']]; nm = {(p['name'], p['club']) for p in al}
    if len({p['id'] for p in al}) != len(al): e.append('žaidėjas dviejose vietose')
    if H != sorted(H, reverse=True) or [x['pos'] for x in D['standings']] != list(range(1, len(T) + 1)): e.append('lentelės eilė')
    for x in D['rounds']:
        if x['scores'][x['winner']] != max(x['scores'].values()): e.append(f'turo nugalėtojas {x["round"]}')
    for t in T:
        A = D['advice'][t]; ids = {p['id'] for p in D['rosters'][t]}
        if len(ids) != 13 or set(A['slots']) != ids or any(s['id'] not in ids for s in A['cplan']['steps']): e.append(f'patarimo žaidėjai {t}')
        if not D.get('live') and abs(A['next'] - ex[t]['exp']) > .06: e.append(f'prognozė {t}: {A["next"]}, koeficientuose {ex[t]["exp"]}')
        for r in range(1, N + 1):   # savininkas, vieta ir taškai žaidėjo eilutėje = sudėtis
            L = D['lineups'][t].get(str(r)) or []; O = {p['name']: (p['slot'][r - 1], (p.get('ppd') or {}).get(str(r), p['pts'][r - 1])) for p in al if p['own'][r - 1] == t}
            if len(L) != 13: e.append(f'nėra sudėties {t} {r} t.')
            L = {x['name']: (x['slot'], x['pts']) for x in L if x['name'] in O or (x['name'], x.get('club')) in nm}
            if O != L: e.append(f'žaidėjų savininkai ar taškai {t} {r} t.: {[k for k in set(O) | set(L) if O.get(k) != L.get(k)][:3]}')
    X = D['proj_meta'].get('ppd') or {}; PPN = X['r'].get(str(N + 1), []) if X.get('rule', 'full') != 'full' else []   # nukeltų rungtynių klubai kitame ture: prognozė = sezono vidurkis
    for p in al:   # prognozė = lygis x tikimybė x varžovas ir aikštė x minučių perskirstymas
        q = p.get('proj') or {}
        if q.get('rr') and (q['x'] != q['rr'][0] or p['club'] not in PPN and abs(q['e'] * q['p'] * q['opp'][0] * q.get('sc', 1) - q['x']) > .1): e.append(f'prognozės dalys {p["id"]}')
    print('duomenų sumos:', e[:12] or 'geros', len(e)); return len(e)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        await pg.goto('http://localhost:8765/index.html', wait_until='domcontentloaded'); await pg.wait_for_timeout(4500); n = 0
        for r in R:
            await pg.evaluate("r=>location.hash=r", r); await pg.wait_for_timeout(450); o = await pg.evaluate(JS)
            for k, t in o['bad']: bad.setdefault(k, []).append(r + ': ' + t)
            for t in o['emp']: bad.setdefault('tuščia skiltis', []).append(r + ': ' + t)
            for sec, pl, tm, c in o['rows']:
                q = P.get(pl)
                if q and q.get('proj'):
                    for h, v in c.items():
                        x = num(v)
                        if h == f'Prognozė {N+1} t.' or h == 'Prognozė': ck(r, sec, pl, 'prognozė', x, q['proj']['x'], .06); n += 1
                        elif h in ('Vid.', 'Vidurkis', 'FPTS vid.') and not re.search('sezon|karjer|Eurolygoje|visą|visų laik|Bryant|kapiton', sec, re.I): ck(r, sec, pl, 'vidurkis', x, q.get('avg'), .06); n += 1
                        elif h in ('Tikimybė žaisti', f'Žais {N+1} t.', 'Žais') and '%' in v: ck(r, sec, pl, 'tikimybė žaisti', x, round(100 * q['proj']['p']), 1.01); n += 1
                if tm in S:
                    for h, v in c.items():
                        x = num(v)
                        if h == 'Taškai' and not re.search('Laiko|Mini', sec) and x and x > 500: ck(r, sec, tm, 'taškai', x, S[tm]['total'], .01); n += 1
                        elif h == 'Laimės lygą': ck(r, sec, tm, 'lygos koeficientas', num(v.replace('FAV|', '')), O[tm]['win'][1], .01); n += 1
                        elif h == 'Optimali sudėtis': ck(r, sec, tm, 'sudėties prognozė', x, D['advice'][tm]['next'], .06); n += 1
            if r.startswith('zaidejas-'):
                q = P[r[9:]]; st = o['st']; ck(r, 'juosta', r, 'prognozė', num(st.get(f'Prognozė {N+1} t.')), q['proj']['x'], .06); ck(r, 'juosta', r, 'tikimybė žaisti', num(st.get('Tikimybė žaisti')), None if q['club'] in ((D['proj_meta'].get('ppd') or {}).get('r') or {}).get(str(N + 1), []) else round(100 * q['proj']['p']), 1.01); n += 2
        await b.close(); print('puslapių', len(R), 'palyginta skaičių', n, 'problemų rūšių', len(bad))
        for k, v in sorted(bad.items(), key=lambda z: -len(z[1])): print(f'{len(v):4d} {k}'); [print('       ', x[:170]) for x in v[:4]]
        return len(bad)
n = data()
if sys.argv[1:] == ['duomenys']: sys.exit(n > 0)   # tik duomenys, be naršyklės
sys.exit(bool(asyncio.run(main())) or n > 0)
