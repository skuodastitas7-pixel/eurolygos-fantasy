"""Ar turo metu visi puslapiai rodo tą pačią turo prognozę ir šansus. Trys imituotos būsenos: prieš turą, po pirmos dienos, po visų rungtynių.
data.json nekeičiamas (būsenos tik atmintyje). Reikia 8765 serverio.
  python3 tools/live_state_test.py            (visos būsenos, ~90 s)
  python3 tools/live_state_test.py diena      (viena: pries, diena, pabaiga)"""
import asyncio,copy,datetime,json,math,os,random,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import live
from el_live import el_update
from playwright.async_api import async_playwright
fin=json.load(open('data.json'));NR=fin['rounds_played']+1;H0=fin['odds']['history'][-1]['teams'];TM={m['id']:m for m in fin['managers']}
G=sorted([g for g in fin['euroleague']['games'] if g[1]==NR],key=lambda g:g[2]);iso=lambda t:datetime.datetime.fromtimestamp(t,datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
def state(k,seed=5):
    """turo būsena, kai baigta k rungtynių: sudėtys mūsų siūlomos, taškai atsitiktiniai, skaičiuoja tools/live.py"""
    rnd=random.Random(seed);d=copy.deepcopy(fin);P=[p for r in fin['rosters'].values() for p in r]+fin['free_agents']
    pts={p['id']:(None if rnd.random()>((p.get('proj') or {}).get('q') or .9) else round(max(-5,rnd.gauss(p['avg'] or 5,9)),1)) for p in P}
    res=[(a,b+(a==b)) for a,b in((rnd.randint(70,95),rnd.randint(70,95)) for _ in G)];cl={c for g in G[:k] for c in g[3:5]};lu={};cur=[];prev=[];sp=lambda f:dict(firstName=f.split(' ',1)[0],middleName=None,lastName=f.split(' ',1)[-1])
    for t,ros in d['rosters'].items():
        S=d['advice'][t]['slots'];s=0;L=[]
        for p in ros:
            v=pts[p['id']] if p['club'] in cl else None;s+=(v or 0)*live.mult(S[p['id']],False);L.append(dict(cardIdentifier=live.CI[S[p['id']]],captain=S[p['id']]=='C',player=dict(sp(p['full']),fantasy_pts=v)))
        lu[t]={'players':L};ft=dict(id=t,title=TM[t]['team'],wildcards=[]);b=d['totals'][str(NR-1)][t];prev.append(dict(pointsTotal=b,fantasyTeam=ft));cur.append(dict(pointsTotal=b+s if k else 0,fantasyTeam=ft))
    pl=[dict(sp(p['full']),f=pts[p['id']],a=p['avg']) for p in P if p['club'] in cl]
    games=[dict(home=g[3],away=g[4],at=iso(g[2]),done=i<k,hs=res[i][0] if i<k else None,**{'as':res[i][1] if i<k else None}) for i,g in enumerate(G)]
    live.build(d,dict(round=NR,read='testas',sc=dict(prev=prev,cur=cur),lu=lu,pl=pl,games=games));el_update(d,{(g['home'],g['away']):(g['hs'],g['as']) for g in games if g['done']},NR);return d
n1=sum(g[2]<G[0][2]+18*3600 for g in G);ST={'pries':(None,None),'diena':(n1,G[0][2]+16*3600),'pabaiga':(len(G),G[-1][2]+9000)}
f1=lambda v:f'{math.floor(abs(v)*10+.5+1e-9)/10:.1f}'.replace('.',',');pc=lambda v:'<1 %' if 0<v<.005 else f'{math.floor(v*100+.5)} %'
TXT="(()=>{const w=document.createTreeWalker(document.getElementById('view'),4);let n,q=[];while(n=w.nextNode()){const x=n.textContent.replace(/[\\s\\u00a0]+/g,' ').trim();if(x)q.push(x)}return q.join('|')})()"
# puslapiai, kur sena linija rodoma tyčia (šalia parašyta „prieš turą“)
OLD={'koeficientai'}
finds=lambda t,v:re.finditer(r'(?<![\d,])'+re.escape(v)+r'(?!\d|,\d)',t)
def has(t,v):return re.search(r'(?<![\d,])'+re.escape(v)+r'(?!\d|,\d)',t)
async def main(which):
    bad=0;n=0;RT=[r for r in json.load(open('tools/routes.json')) if not r.startswith(('elp-','eurolyga-istorija','apzvalg','elg-','zaidejas-'))]+['prizai',f'eurolyga-turas-{NR}','komanda-martynas','komanda-emilis']
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for nm in which:
            k,now=ST[nm];d=fin if k is None else state(k);O=(H0 if k is None else d['livetips']['odds']['teams']);dj=json.dumps(d);nb=bad
            pg=await b.new_page(viewport={'width':1280,'height':900},timezone_id='Europe/Vilnius');er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
            if now:await pg.add_init_script(f"(()=>{{const D=Date,o={now*1000}-D.now();window.Date=class extends D{{constructor(...a){{a.length?super(...a):super(D.now()+o)}}static now(){{return D.now()+o}}}}}})()")
            await pg.add_init_script("localStorage.setItem('ef-me','titas')")
            async def h(rt,req):await rt.fulfill(body=dj,content_type='application/json')
            await pg.route('**/data.json*',h);await pg.route('**/accounts.google.com/**',lambda r:r.abort());await pg.goto('http://localhost:8765/index.html',wait_until='domcontentloaded');await pg.wait_for_function("document.getElementById('view').innerText.length>500",timeout=40000);await pg.wait_for_timeout(1200)
            async def go(r,w=350):
                await pg.evaluate("r=>{location.hash=r}",r);await pg.wait_for_timeout(w);return await pg.evaluate(TXT)
            def ck(ok,*a):
                nonlocal bad,n;n+=1
                if not ok:bad+=1;print('  NESUTAMPA',nm,*a)
            E={t:f1(v['exp']) for t,v in O.items()};PRE={t:f1(H0[t]['exp']) for t in H0}
            for r in RT:   # niekur neturi likti senos prognozės ar klaidų
                t=await go(r);ck(not re.search('NaN|undefined',t),r,'NaN')
                if k and r not in OLD:
                    for u in H0:
                        if PRE[u] not in E.values() and abs(O[u]['exp']-H0[u]['exp'])>1 and any(re.search('prognoz[^|]*\\|?[^|]{0,8}$|'+re.escape(TM[u]['team'])+r'\|[^|]*\|?[^|]*\|?$|'+TM[u]['name'].split()[0]+r'[^|]*\|$',t[max(0,m.start()-90):m.start()]) for m in finds(t,PRE[u])):
                            i=has(t,PRE[u]).start();ck(False,r,u,'sena prognozė',PRE[u],'|',t[max(0,i-60):i+30])
                if k==len(G) and re.search('ribos trūksta|turas prasideda',t):ck(False,r,'po turo rašo:',re.search('.{40}(ribos trūksta|turas prasideda).{20}',t)[0])
            for u in H0:   # ta pati prognozė ir turo šansas visur
                await pg.evaluate("t=>localStorage.setItem('ef-me',t)",u);await go('pagalba',120);t=await go('mano',700);w=pc(O[u]['next'][0]);lg=pc(O[u]['win'][0]);q=t.replace('< 1 %','<1 %')
                ck(f'turo prognozė|{E[u]}' in q,'mano',u,'prognozė',E[u]);ck('Šansai|'+lg in q,'mano',u,'lygos šansas',lg)
                m=re.search(r'Kiek reikia laimėti turą.{0,140}?([\d,]+)\|tavo (?:prognozė|rezultatas)\|(<?[\d,]+ %|\d+)\|(?:šansas laimėti|vieta ture)',q);ck(m and m[1]==E[u] and m[2]==(w if k!=len(G) else str(1+sum(v['exp']>O[u]['exp'] for v in O.values()))),'mano „Kiek reikia“',u,m and m.groups(),(E[u],w))
                t=await go('komanda-'+u,300);ck(f'turo prognozė|{E[u]}' in t,'komanda',u,E[u])
                t=await go('turo-patarejas~'+u,500);ck(has(t,E[u]),'patikra / komanda',u,E[u])
            t=await go('lentele',600);[ck(has(t,v),'lentele',u,v) for u,v in E.items()]
            t=await go('koeficientai',600);[ck(has(t,v) or k is None,'koeficientai',u,v) for u,v in E.items()]
            t=await go('eurolyga-analize',600);[ck(has(t,v),'eurolyga-analize',u,v) for u,v in E.items()]
            t=await go('eurolyga-kitas',600);[ck(has(t,'prognozė '+v),'rekordų medžioklė',u,v) for u,v in E.items()]
            # prognozių puslapio turo pergalės šansai iš tos pačios linijos
            R9=await pg.evaluate("()=>{location.hash='analitika-prognozes';return new Promise(z=>setTimeout(()=>{const t=[...document.querySelectorAll('#view table')].find(t=>/Laimėti turą/.test(t.tHead?.textContent)&&/Prognozė/.test(t.tHead.textContent));z(t?[...t.tBodies[0].rows].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),r.cells[2].textContent,r.cells[3].textContent.replace(/\\s/g,' ')]):[])},900))}")
            ck(len(R9)==len(H0),'prognozių lentelė nerasta')
            for u,x,w in R9:ck(x==E[u] and w==pc(O[u]['next'][0]),'analitika-prognozes',u,(x,w),(E[u],pc(O[u]['next'][0])))
            # kortų kalendoriaus šio turo eilutė = turo prognozė
            await go('analitika-kortos',600)
            for u in H0:
                v=await pg.evaluate("t=>{document.querySelector('#view [data-cpt=\"'+t+'\"]').click();return new Promise(z=>setTimeout(()=>{const t=[...document.querySelectorAll('#view table')].find(t=>/^TurasSudėtis/.test(t.tHead?.textContent.replace(/\\s/g,'')));z(t?t.tBodies[0].rows[0].cells[1].textContent.trim():null)},200))}",u);ck(v==E[u],'kortų kalendorius',u,v,E[u])
            # varžovas šalia turo prognozės = to turo varžovas; kapitono kandidatai dar nežaidę
            opp={c:o for g in G for c,o in((g[3],g[4]),(g[4],g[3]))};lk={c for g in G[:k or 0] for c in g[3:5]};PL={p['id']:p for r in d['rosters'].values() for p in r}|{p['id']:p for p in d['free_agents']};sl=lambda c:c.lower().replace('ž','z')
            for r,hd in(('eurolyga-analize','Kitas'),('agentai','Kitas'),('eurolyga-kitas','Varžovas')):
                rows=await pg.evaluate("([r,hd])=>{location.hash=r;return new Promise(z=>setTimeout(()=>{const o=[];document.querySelectorAll('#view table').forEach(t=>{const H=[...(t.tHead?.rows[0]?.cells||[])].map(c=>c.textContent.trim()),i=H.indexOf(hd);if(i<0||!H.some(x=>/^Prognozė/.test(x)))return;[...t.tBodies[0].rows].forEach(w=>{const p=w.querySelector('a[href^=\"#zaidejas-\"]'),c=w.cells[i]?.querySelector('a[href^=\"#klubas-\"]');if(p&&c)o.push([p.getAttribute('href').slice(10),c.getAttribute('href').slice(8)])})});z(o)},900))}",[r,hd])
                ck(len(rows)>8,r,'varžovų stulpelis nerastas',len(rows))
                for i,c in rows:ck(i in PL and sl(opp[PL[i]['club']])==c,r,i,'varžovas',c,'turo varžovas',opp[PL[i]['club']])
            cap=await pg.evaluate("()=>{location.hash='mano';return new Promise(z=>setTimeout(()=>{const s=[...document.querySelectorAll('#view h3.sect')].find(x=>/Kapitono pagalbininkas/.test(x.textContent));z(s?[...s.closest('section').querySelectorAll('table a[href^=\"#zaidejas-\"]')].map(a=>a.getAttribute('href').slice(10)):[])},900))}")
            for i in cap:ck(PL[i]['club'] not in lk,'kapitono kandidatas jau žaidęs',i)
            print(nm,'patikrinta',n,'nesutampa',bad-nb,'klaidos',er[:3]);bad+=len(er);await pg.close()
        print('iš viso nesutampa',bad);await b.close();return bad
if __name__=='__main__':sys.exit(asyncio.run(main(sys.argv[1:] or list(ST)))>0)
