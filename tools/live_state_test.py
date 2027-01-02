"""Ar turo metu visi puslapiai rodo tą pačią turo prognozę ir šansus. Trys imituotos būsenos: prieš turą, po pirmos dienos, po visų rungtynių.
Taip pat ar nemaišomi baigti turai su vykstančiu: klubų FPTS, galios reitingas, Eurolygos lentelės prognozė, tvarkaraštis, klubų forma.
data.json nekeičiamas (būsenos tik atmintyje). Reikia 8765 serverio.
  python3 tools/live_state_test.py            (visos būsenos, ~90 s)
  python3 tools/live_state_test.py diena      (viena: pries, diena, pabaiga)
  python3 tools/live_state_test.py nukeltos   (kito turo vienos rungtynės nukeltos po 20 dienų: prieš turą, po pirmos dienos, skyrus vidurkius, po turo ir dar vieno)
  ... --html SENAS.html                       (kita index.html versija)"""
import asyncio,copy,datetime,json,math,os,random,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import live
import el_stats
from playwright.async_api import async_playwright
fin=json.load(open('data.json'));NR=fin['rounds_played']+1;H0=fin['odds']['history'][-1]['teams'];TM={m['id']:m for m in fin['managers']}
G=sorted([g for g in fin['euroleague']['games'] if g[1]==NR],key=lambda g:g[2]);iso=lambda t:datetime.datetime.fromtimestamp(t,datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
CARD='emilis'   # ši komanda imituotame ture naudoja Bench Boost
GR={};OFF=[]   # nukeltų rungtynių žaidėjams BN skirti vidurkiai ir tos rungtynės
def state(k,seed=5):
    """turo būsena, kai baigta k rungtynių: sudėtys mūsų siūlomos, taškai atsitiktiniai, skaičiuoja tools/live.py"""
    rnd=random.Random(seed);d=copy.deepcopy(fin);P=[p for r in fin['rosters'].values() for p in r]+fin['free_agents']
    pts={p['id']:(None if rnd.random()>((p.get('proj') or {}).get('q') or .9) else round(max(-5,rnd.gauss(p['avg'] or 5,9)),1)) for p in P}
    res=[(a,b+(a==b)) for a,b in((rnd.randint(70,95),rnd.randint(70,95)) for _ in G)];cl={c for g in G[:k] for c in g[3:5]};lu={};cur=[];prev=[];sp=lambda f:dict(firstName=f.split(' ',1)[0],middleName=None,lastName=f.split(' ',1)[-1])
    for t,ros in d['rosters'].items():
        S=d['advice'][t]['slots'];s=0;L=[]
        for p in ros:
            v=pts[p['id']] if p['club'] in cl else GR.get(p['id']);s+=(v or 0)*live.mult(S[p['id']],t==CARD);L.append(dict(cardIdentifier=live.CI[S[p['id']]],captain=S[p['id']]=='C',player=dict(sp(p['full']),fantasy_pts=v)))
        lu[t]={'players':L};ft=dict(id=t,title=TM[t]['team'],wildcards=[dict(identifier='boost_bench',fantasyRound=NR-1)] if t==CARD else []);b=d['totals'][str(NR-1)][t];prev.append(dict(pointsTotal=b,fantasyTeam=ft));cur.append(dict(pointsTotal=b+s if k else 0,fantasyTeam=ft))
    pl=[dict(sp(p['full']),f=pts[p['id']],a=((p['total'] or 0)+pts[p['id']])/((p['gp'] or 0)+1)) for p in P if p['club'] in cl and pts[p['id']] is not None]   # vidurkis jau su šiuo turu, kaip BasketNews
    games=[dict(home=g[3],away=g[4],at=iso(g[2]),done=i<k,hs=res[i][0] if i<k else None,**{'as':res[i][1] if i<k else None}) for i,g in enumerate(G)]+[dict(home=g[3],away=g[4],at=iso(g[2]),done=False,hs=None,**{'as':None}) for g in OFF]
    live.run(d,dict(round=NR,read='testas',sc=dict(prev=prev,cur=cur),lu=lu,pl=pl,games=games));return d
n1=sum(g[2]<G[0][2]+18*3600 for g in G);ST={'pries':(None,None),'diena':(n1,G[0][2]+16*3600),'pabaiga':(len(G),G[-1][2]+9000)}
f1=lambda v:f'{math.floor(abs(v)*10+.5+1e-9)/10:.1f}'.replace('.',',');pc=lambda v:'<1 %' if 0<v<.005 else f'{math.floor(v*100+.5)} %'
TXT="(()=>{const w=document.createTreeWalker(document.getElementById('view'),4);let n,q=[];while(n=w.nextNode()){const x=n.textContent.replace(/[\\s\\u00a0]+/g,' ').trim();if(x)q.push(x)}return q.join('|')})()"
# puslapiai, kur sena linija rodoma tyčia (šalia parašyta „prieš turą“)
OLD={'koeficientai','galios-reitingas'}
finds=lambda t,v:re.finditer(r'(?<![\d,])'+re.escape(v)+r'(?!\d|,\d)',t)
def has(t,v):return re.search(r'(?<![\d,])'+re.escape(v)+r'(?!\d|,\d)',t)
HT=sys.argv[sys.argv.index('--html')+1] if '--html' in sys.argv else 'index.html'
HK='function roundGrades(r){';SRC=open(HT).read();assert SRC.count(HK)==1;SRC=SRC.replace(HK,'window.__G={coach:coachData,lab:labStats,av:function(){return allPlayers().map(function(p){return [p.id,avgR(p)]})}};\n'+HK)
AL=[p for r in fin['rosters'].values() for p in r]+fin['free_agents'];num=lambda s:float(re.search(r'[−-]?\d+(?:,\d+)?',s)[0].replace('−','-').replace(',','.'));mean=lambda v:sum(v)/len(v);nn=lambda v:[x for x in v if x is not None]
def last(p):return next((r for r in range(NR-1,0,-1) if p['pts'][r-1] is not None and (p.get('min') or [None]*NR)[r-1]!=0),0)
low=lambda c:c.lower().replace('ž','z')
def clubf():
    """klubo žaidėjų ir varžovų FPTS per rungtynes iš baigtų turų, nepriklausomai nuo svetainės kodo"""
    P=[p for r in fin['rosters'].values() for p in r]+fin['free_agents'];A={};B={};n={};at=lambda p,r:(p.get('cl') or {}).get(str(r)) or p['club']
    S={}
    for p in P:
        for i,v in enumerate(p['pts']):
            if v is not None:S[at(p,i+1),i+1]=S.get((at(p,i+1),i+1),0)+v
    for g in fin['euroleague']['games']:
        if g[1]<NR and g[5] is not None:
            for c,o in((g[3],g[4]),(g[4],g[3])):A[c]=A.get(c,0)+S.get((c,g[1]),0);B[c]=B.get(c,0)+S.get((o,g[1]),0);n[c]=n.get(c,0)+1
    return {c:(A[c]/n[c],B[c]/n[c]) for c in A}
def power():
    """galios reitingas: 60 % paskutinių 3 turų, 25 % sezono, 15 % prognozės prieš turą"""
    S={t:[r['scores'][t] for r in fin['rounds']] for t in H0};return sorted(H0,key=lambda t:-(.6*sum(S[t][-3:])/3+.25*sum(S[t])/len(S[t])+.15*H0[t]['exp']))
async def main(which):
    bad=0;n=0;RT=[r for r in json.load(open('tools/routes.json')) if not r.startswith(('elp-','eurolyga-istorija','apzvalg','elg-','zaidejas-'))]+['prizai',f'eurolyga-turas-{NR}','komanda-martynas','komanda-emilis']
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for nm in which:
            k,now=ST[nm];d=fin if k is None else state(k);LP=(d.get('live') or {}).get('pl') or {}
            if k:   # BN paraiškoje buvusiam, bet nežaidusiam ar dar nebaigusiam duoda 0
                ZR=max((p for p in fin['free_agents'] if p['id'] in LP and last(p)==NR-1 and len(nn(p['pts']))>=8),key=lambda p:p['avg'])['id'];LP[ZR]=[0,None,None]
                # laisvasis agentas, kurio formos rodyklę šio turo rezultatas apverstų, jei vidurkis būtų jau su juo
                fdf=lambda p:mean(nn(p['pts'][-3:]))-mean(nn(p['pts'])) if nn(p['pts'][-3:]) else 9
                LIM=next(z for z in (1.4,2,3,5) if any(p['id'] in LP and p['id']!=ZR and last(p)==NR-1 and len(nn(p['pts'][-3:]))==3 and len(nn(p['pts']))>=5 and 0<=fdf(p)<z and p['proj']['p']>=.5 for p in d['free_agents']))
                AR=max((p for p in d['free_agents'] if p['id'] in LP and p['id']!=ZR and last(p)==NR-1 and len(nn(p['pts'][-3:]))==3 and len(nn(p['pts']))>=5 and 0<=fdf(p)<LIM and p['proj']['p']>=.5),key=lambda p:p['proj']['season']);LP[AR['id']]=[-30,None,None];AR['avg']=((AR['total'] or 0)-30)/((AR['gp'] or 0)+1)
            O=(H0 if k is None else d['livetips']['odds']['teams']);dj=json.dumps(d);nb=bad
            pg=await b.new_page(viewport={'width':1280,'height':900},timezone_id='Europe/Vilnius');er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
            if now:await pg.add_init_script(f"(()=>{{const D=Date,o={now*1000}-D.now();window.Date=class extends D{{constructor(...a){{a.length?super(...a):super(D.now()+o)}}static now(){{return D.now()+o}}}}}})()")
            await pg.add_init_script("localStorage.setItem('ef-me','titas')")
            async def h(rt,req):await rt.fulfill(body=dj,content_type='application/json')
            await pg.route('**/data.json*',h)
            async def hh(rt,req):await rt.fulfill(body=SRC,content_type='text/html; charset=utf-8')
            await pg.route('**/index.html*',hh)
            await pg.route('**/accounts.google.com/**',lambda r:r.abort());await pg.goto('http://localhost:8765/index.html',wait_until='domcontentloaded');await pg.wait_for_function("document.getElementById('view').innerText.length>500",timeout=40000);await pg.wait_for_timeout(1200)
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
            # klubų FPTS: žaidėjų taškai yra tik iš baigtų turų, todėl ir rungtynės tik iš jų
            for c,(fa,fb) in clubf().items():
                await go('klubas-'+low(c),130);v=await pg.evaluate("[...document.querySelectorAll('#view dl.strip.an div')].filter(x=>/^(Klubo žaidėjai|Leidžia varžovams)/.test(x.textContent)).map(x=>x.querySelector('dd').firstChild.textContent.trim())")
                ck(v==[f1(fa),f1(fb)],'klubo FPTS',c,v,(f1(fa),f1(fb)))
            # galios reitingas turo metu nesikeičia, pradžios puslapyje tas pats
            await go('galios-reitingas',500);PW=power();v=await pg.evaluate("[...document.querySelectorAll('.pwjump a')].map(a=>a.getAttribute('href').split('~pw-')[1])");ck(v==PW,'galios reitingas',v,PW)
            t=await go('galios-reitingas',300);[ck(('Kito turo prognozė|' if k is None else f'Prognozė prieš {NR} turą|')+PRE[u] in t,'galios reitingo prognozė',u,PRE[u]) for u in H0]
            await go('lentele',600);v=await pg.evaluate("(()=>{const s=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Galios reitingas'));return s?[...s.parentElement.querySelectorAll('.data p a[href^=\"#komanda-\"]')].map(a=>a.getAttribute('href').slice(9)).slice(0,3):[]})()");ck(v==PW[:3],'galios reitingas pradžioje',v,PW[:3])
            # Eurolygos lentelės prognozė iš tų pačių rezultatų kaip lentelė
            e=d['euroleague'];o={tuple(z[:3]) for z in d['x5']['otg']};w=el_stats.sim(d,{g[0] for g in e['games'] if (g[1],g[3],g[4]) in o})[0];q=d['x5']['sim'];ck(q==w,'Eurolygos lentelės prognozė pasenusi','liko',q['left'],w['left'],[(c,q['clubs'][c]['top6'],w['clubs'][c]['top6']) for c in q['clubs'] if abs(q['clubs'][c]['top6']-w['clubs'][c]['top6'])>.05][:5])
            ck(set(q.get('pairs') or {})=={x['ca']+'>'+x['cb'] for x in d.get('bets_open') or [] if x.get('kind')=='el'},'klubų lažybų poros',q.get('pairs'));ck(d['x5']['lines']==fin['x5']['lines'],'linijos prieš turą pakeistos')
            # tvarkaraščio stulpelis = turas, vidurkiai iš tų pačių langelių
            await go('eurolyga-tvarkarastis',500);v=await pg.evaluate("(()=>{const r=[...document.querySelectorAll('.schr')],n=x=>+(x||'').replace('−','-').replace(',','.').replace(/[^-\\d.]/g,'');return [[...r[0].children].slice(1,-2).map(x=>parseInt(x.textContent)),r.slice(1).map(x=>[x.querySelector('.schnm a').getAttribute('href').slice(8),[...x.children].slice(1,-2).map(y=>y.querySelector('.ox b')?.textContent),[...x.querySelectorAll('.ox em')].map(y=>n(y.textContent)),[...x.querySelectorAll('.sche .eff')].map(y=>n(y.textContent))])]})()")
            rr0=min(g[1] for g in e['games'] if g[5] is None);op={(c,g[1]):x for g in e['games'] for c,x in((g[3],g[4]),(g[4],g[3]))};ck(v[0]==list(range(rr0,rr0+5)),'tvarkaraščio turai',v[0]);cs={low(c):c for c in e['clubs']}
            for c,ob,ef,m in v[1]:ck(ob==[op[cs[c],r] for r in v[0]] and abs(sum(ef[:3])/3-m[0])<.11 and abs(sum(ef)/len(ef)-m[1])<.11,'tvarkaraštis',c,ob,ef,m)
            # klubo „artimiausi turai“ ir jų vidurkis be jau sužaisto turo
            for c,kb in e['clubs'].items():
                left=sorted((g for g in e['games'] if c in g[3:5] and g[5] is None),key=lambda g:g[1])[:5];ck([x[0] for x in kb['next']]==[g[1] for g in left] and abs(kb['ease3']-(sum(x[3] for x in kb['next'][:3])/3-1))<2e-4,'artimiausi turai',c,kb['next'],kb['ease3'])
                z=d['x5']['clubs'][c];ck(z['after_win'][1]+z['after_loss'][1]==kb['m']-1 and sum(x>0 for x in z['margin'])==kb['w'],'klubo pergalės ir po pergalės / pralaimėjimo',c,z['after_win'],z['after_loss'],kb['w'],kb['m'])
            await go('eurolyga-klubai',700);v=await pg.evaluate("[...document.querySelectorAll('#view table.fhm tbody tr')].map(r=>[[...r.querySelectorAll('.fh.w')].length+'–'+[...r.querySelectorAll('.fh.l')].length,r.cells[r.cells.length-1].textContent])");ck(len(v)==20,'formos žemėlapis',len(v));[ck(x==y,'formos žemėlapis',x,y) for x,y in v]
            # sudėties vidurkis iš tų pačių žaidėjų vidurkių, kortų balas be vykstančio turo
            for m in d['managers']:ck(m['roster_avg']==round(mean([p['avg'] or 0 for p in d['rosters'][m['id']]]),2),'sudėties vidurkis',m['id'],m['roster_avg'])
            cg={t:sum(s['gain'] for s in fin['specials'] if s['team']==t) for t in H0};ck(k is None or any(s.get('live') for s in d['specials']),'testas be kortos');v=await pg.evaluate("[Object.fromEntries(window.__G.coach().map(x=>[x.id,x.cards])),Object.fromEntries(Object.entries(window.__G.lab().st).map(([t,x])=>[t,x.cardGain]))]")
            for x in v:ck(all(abs(x[t]-cg[t])<.01 for t in cg),'kortų balas su vykstančiu turu',x,cg)
            # formos rodyklė lygina su vidurkiu iš tų pačių baigtų turų
            FT="[...document.querySelectorAll('#view table')].flatMap(t=>{const H=[...(t.tHead?.rows[0]?.cells||[])].map(c=>c.textContent.trim()),i=H.findIndex(x=>/^Forma/.test(x));return i<0?[]:[...t.tBodies[0].rows].map(r=>[r.querySelector('a[href^=\"#zaidejas-\"]')?.getAttribute('href').slice(10),r.cells[i]?.textContent])})";await go('zaidejai-reitingas',900);v=await pg.evaluate(FT);await go('agentai',900);v+=await pg.evaluate(FT);ck(not k or AR['id'] in [x[0] for x in v],'bandomasis laisvasis agentas nerodomas',k and AR['id']);by={p['id']:p for p in AL};m=0
            for i,x in v:
                if not i or not x or '–' in x:continue
                q=nn(by[i]['pts']);df=mean(nn(by[i]['pts'][-3:]))-mean(q);m+=1;ck(('▲' in x)==(df>=1.5-1e-9) and ('▼' in x)==(df<=-1.5+1e-9),'formos rodyklė',i,x,round(df,2))
            ck(m>25,'formos stulpelis nerastas',m)
            for i,x in await pg.evaluate('window.__G.av()'):ck(not nn(by[i]['pts']) or abs(x-mean(nn(by[i]['pts'])))<.006,'vidurkis iš baigtų turų',i,x)
            # klubų forma ir fantasy taškai: abu iš baigtų turų
            await go('eurolyga-klubai',700);v=await pg.evaluate("(()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Klubų forma ir fantasy'));return [...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#klubas-\"]').getAttribute('href').slice(8),[...r.querySelectorAll('.fm')].map(x=>x.textContent)])})()");ck(len(v)==20,'klubų formos lentelė',len(v))
            for c,x in v:ck(x==['P' if r[3]>r[4] else 'Pr' for r in fin['euroleague']['clubs'][cs[c]]['results'][-5:]],'klubo forma su vykstančiu turu',c,x)
            # artimiausių 3 turų varžovai be jau sužaisto
            t=await go('zaidejai-paieska',700);v=await pg.evaluate("[...document.querySelectorAll('#view tbody tr')].map(r=>[r.querySelector('a[href^=\"#zaidejas-\"]')?.getAttribute('href').slice(10),(r.textContent.match(/varžovai ([+−][\\d,]+)/)||[])[1]]).filter(x=>x[0]&&x[1])");ck(len(v)>20,'paieškos varžovai',len(v))
            for i,x in v:o=by[i]['proj']['opp'][int(by[i]['club'] in lk):][:3];ck(abs(num(x)-(mean(o)-1)*100)<.06,'varžovai 3 turams',i,x,round((mean(o)-1)*100,2))
            # žaidėjo puslapis: forma, tipinės rungtynės ir vidurkis iš tų pačių turų; nežaidžiančiam be vėlesnių 0 min. nulių; gyvas 0 dar nieko nereiškia
            J=[p for p in AL if len(nn(p['pts']))>=5 and NR-1-last(p)>=2 and 0<last(p) and nn(p['pts'][last(p):]) and not (LP.get(p['id']) or [0])[0]][:2];ck(J,'nėra nežaidusio su 0 min.');W=sorted((p for p in AL if (LP.get(p['id']) or [0])[0] and len(nn(p['pts']))>=8 and last(p)==NR-1),key=lambda p:-abs(LP[p['id']][0]-mean(nn(p['pts'][-5:]))))[:5] if k else []
            for p in J+W+([by[ZR]] if k else []):
                s=await go('zaidejas-'+p['id'],600);l=last(p);q=nn(p['pts'][:l]) if p in J else nn(p['pts'])+([LP[p['id']][0]] if p in W else []);x=re.search(r'(Pask\. 5 rungt\. iki \d+ t\.|Forma, pask\. 5 rungt\.)\|([−-]?\d+,\d)\|Sezono vidurkis',s);ck(x and abs(num(x[2])-mean(q[-5:]))<.051,'forma',p['id'],x and x[0],round(mean(q[-5:]),2))
                if p in J:ck(f'Paskutinį kartą žaidė {l} ture' in s,'forma: kada žaidė',p['id']);continue
                h=sorted(q[-10:]);md=(h[len(h)//2]+h[(len(h)-1)//2])/2;x=re.search(r'Įprastas turas\|([−-]?\d+,\d)',s);ck(x and abs(num(x[1])-md)<.051,'tipinės rungtynės',p['id'],x and x[1],md)
            print(nm,'patikrinta',n,'nesutampa',bad-nb,'klaidos',er[:3]);bad+=len(er);await pg.close()
        print('iš viso nesutampa',bad);await b.close();return bad
async def nukeltos():
    """Nukeltų rungtynių klubų žaidėjai gauna sezono vidurkį: be datos, be „laukia“, ne praleistas turas."""
    global fin,G,GR,OFF,NR,H0
    import redo,model3,spread,fin as F,el_live
    from lineup import opt
    keep=(fin,G,NR,H0);bad=0;n=0;d=copy.deepcopy(fin);d['live']=d['livetips']=None;d['injuries'].pop('lock',None)
    def ck(ok,*a):
        nonlocal bad,n;n+=1
        if not ok:bad+=1;print('  NESUTAMPA nukeltos',*a)
    ow=lambda c:sum(p['club']==c and (p['avg'] or 0)>=12 for v in d['rosters'].values() for p in v)
    g0=max((g for g in d['euroleague']['games'] if g[1]==NR),key=lambda g:min(ow(g[3]),ow(g[4])));C2=set(g0[3:5]);old=g0[2];g0[2]=max(g[2] for g in G)+20*86400;d['x5']['postponed']=[[g0[0],NR,old,g0[3],g0[4],g0[2]]]
    redo.statuses(d);model3.apply(d);z=spread.run(d);redo.advice(d,z);redo.odds(d);redo.capplan(d,z);redo.ptop(d,z);redo.checks(d)
    real=sorted((g for g in d['euroleague']['games'] if g[1]==NR and g is not g0),key=lambda g:g[2]);LT=real[-1][2];P={p['id']:p for v in list(d['rosters'].values())+[d['free_agents']] for p in v}
    for p in P.values():
        if p['club'] in C2:ck(p['proj']['x']==round(p['avg'] or 0,2),'prognozė = vidurkis',p['id'],p['proj']['x'],p['avg'])
    for t,a in d['advice'].items():ck(all(s['ts']<=LT and bool(s.get('ppd'))==(P[s['id']]['club'] in C2) for s in a['cplan']['steps']),'kapitono plane data po turo',t,a['cplan']['steps'])
    dt=datetime.datetime.fromtimestamp(g0[2],datetime.UTC);M3=['sausio','vasario','kovo','balandžio','gegužės','birželio','liepos','rugpjūčio','rugsėjo','spalio','lapkričio','gruodžio'];LATE=f'{M3[dt.month-1]} {dt.day} d.'
    fin=d;G=real;OFF=[g0];H0=d['odds']['history'][-1]['teams'];nd=sum(g[2]<G[0][2]+18*3600 for g in G);S={'pries':(d,None,G[0][2]-86400)}
    try:
        for nm,k,gr in(('diena',nd,{}),('skirta',len(G),{i:round((p['avg'] or 0)*4)/4 for i,p in P.items() if p['club'] in C2})):
            GR=gr;S[nm]=(state(k),k,(G[0][2]+16*3600) if k==nd else G[-1][2]+9000)
        for nm in('diena','skirta'):
            e=S[nm][0];L=e['live'];cl={c for g in G[:S[nm][1]] for c in g[3:5]};ck(len(L['games'])==len(G),'gyvame ture nukeltos rungtynės',nm)
            for t,T in L['teams'].items():
                rw=T['rows'];ck(T['left']==sum(r['club'] not in cl|C2 and r['slot']!='I' for r in rw),'dar žais',nm,t,T['left']);ck(all(r['played']==(r['club'] in cl or nm=='skirta' and bool(r['pts'])) for r in rw),'žaidė',nm,t)
                w=sum((P[i]['proj']['x'])*live.mult(r['slot'],t==CARD) for i,p in P.items() if p['club'] in C2 for r in rw if r['name']==p['name'] and r['club']==p['club'] and not r['played'])
                if nm=='skirta':ck(abs(e['livetips']['odds']['teams'][t]['exp']-T['pts']-w)<.11,'po turo laukiama = BN suma',t,e['livetips']['odds']['teams'][t]['exp'],T['pts'])
                else:ck(abs(T.get('ppd',0)-w)<.02,'laukiamas vidurkis',t,T.get('ppd'),w)
            ck(not any(P[i]['club'] in C2 for i in L['pl']),'skirtas vidurkis laikomas rungtynėmis',nm)
        # užbaigtas turas ir dar vienas
        src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fin_test.py')).read();ns=dict(json=json,fin=F,random=random);exec(src[src.index('CI = {'):src.index('def left')],ns);e=copy.deepcopy(d)
        for r in(NR,NR+1):
            if not any(h['before']==r for h in e['odds']['history']):e['odds']['history'].append({'before':r,'teams':H0})
            ns['R']=r;raw,_,_=ns['fake'](e,r,C2 if r==NR else ());F.finish(e,raw,r);redo.hindsight(e);model3.apply(e);S['po' if r==NR else 'po2']=(copy.deepcopy(e),None,None)
    finally:fin,G,NR,H0=keep;GR={};OFF=[]
    SR=open(HT).read().replace(HK,'window.__G=function(c){return eval(c)};\n'+HK)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for nm,(e,k,now) in S.items():
            pg=await b.new_page(viewport={'width':1280,'height':900},timezone_id='Europe/Vilnius');er=[];pg.on('pageerror',lambda x:er.append(str(x)[:200]))
            if now:await pg.add_init_script(f"(()=>{{const D=Date,o={now*1000}-D.now();window.Date=class extends D{{constructor(...a){{a.length?super(...a):super(D.now()+o)}}static now(){{return D.now()+o}}}}}})()")
            async def h1(rt,req,dj=json.dumps(e)):await rt.fulfill(body=dj,content_type='application/json')
            async def h2(rt,req):await rt.fulfill(body=SR,content_type='text/html; charset=utf-8')
            await pg.route('**/data.json*',h1);await pg.route('**/index.html*',h2);await pg.route('**/accounts.google.com/**',lambda r:r.abort());await pg.goto('http://localhost:8765/index.html#pagalba',wait_until='domcontentloaded');await pg.wait_for_function("window.__G&&__G('!!S.data')",timeout=40000);await pg.wait_for_timeout(1200)
            async def go(r,w=900):await pg.evaluate("r=>{location.hash=r}",r);await pg.wait_for_timeout(w);return await pg.evaluate(TXT)
            Q={p['id']:p for v in list(e['rosters'].values())+[e['free_agents']] for p in v};me=max(e['rosters'],key=lambda t:sum(p['club'] in C2 for p in e['rosters'][t]))
            if nm=='pries':
                r=await pg.evaluate("""()=>{const gm={};__G('EL()').games.filter(g=>g[1]===__G('EL()').next_round).forEach(g=>{gm[g[3]]=gm[g[4]]=g[2]});const d=__G('S').data;return Object.keys(d.rosters).map(t=>{const a=__G('capSteps')(d.rosters[t].filter(p=>gm[p.club]).map(p=>({p,ts:gm[p.club]})));return [t,a.map(x=>[x.p.id,x.ts])]})}""")
                for t,a in r:ck(a==[[s['id'],s['ts']] for s in e['advice'][t]['cplan']['steps']],'capSteps ir redo.capplan',t,a,e['advice'][t]['cplan']['steps'])
                for r in('eurolyga-kitas','lentele','eurolyga-prognoze'):
                    t=await go(r,1500);t=re.sub(r'perkeltos į '+LATE,'','' if r=='eurolyga-prognoze' else t);ck(LATE not in t,'nukelta data puslapyje',r,t[max(0,t.find(LATE)-80):t.find(LATE)+20])
                i=next(p['id'] for p in e['rosters'][me] if p['club'] in C2);t=await go('zaidejas-'+i);ck('gaus vidurkį' in t and not re.search(r'žais \d+ %',t[:3000]),'žaidėjo puslapyje ne „gaus vidurkį“',i)
            if nm in('diena','skirta'):
                T=e['live']['teams'];C=[p['name'] for p in e['rosters'][me] if p['club'] in C2];li=await pg.evaluate("t=>{const x=document.createElement('div');__G('S').luv='tbl';x.innerHTML=__G('teamLive')(t);return [x.textContent,[...x.querySelectorAll('li,.bnc-card')].map(y=>y.textContent)]}",me)
                for c in C:
                    q=[x for x in li[1] if c in x];ck(q and not any('laukia' in x for x in q),'„laukia“',nm,c,q[:1])
                ck(LATE not in li[0] and 'NaN' not in li[0],'gyvo turo tekstas',nm);ck(await pg.evaluate("__G('rndDone()')")==(nm=='skirta'),'turas baigtas',nm)
                for t in T:x=await pg.evaluate("t=>{const x=document.createElement('div');x.innerHTML=__G('capLive')(t);return x.textContent}",t);ck(not re.search(datetime.datetime.fromtimestamp(g0[2],datetime.UTC).strftime('%m-%d')+'|NaN|undefined',x),'capLive',nm,t,x)
                sd=await pg.evaluate("t=>__G('fcSd')(t)",me);ck(nm!='skirta' or sd<1,'svyravimas po turo',sd)
            if nm in('po','po2'):
                v=await pg.evaluate("()=>{const x=document.createElement('div');x.innerHTML=__G('returnSection()');return [...x.querySelectorAll('a[href^=\"#zaidejas-\"]')].map(a=>a.getAttribute('href').slice(10))}");ck(not [i for i in v if Q[i]['club'] in C2 and Q[i]['min'][NR-2]],'grįžta į rikiuotę',nm,v)
                v=await pg.evaluate("()=>__G('allPlayers()').flatMap(p=>__G('absences')(p).filter(a=>a.from<=%d&&a.to>=%d&&a.n===1).map(()=>p.id))"%(NR,NR));ck(not [i for i in v if Q[i]['club'] in C2],'praleistas turas',nm,v[:4])
            if nm=='po2':   # grįžusio ar nežaidžiančio lyderio atvejai: nukeltas turas ne praleidimas
                at=lambda p,r:(p.get('cl') or {}).get(str(r),p['club']);PP=el_live.ppd(e);R=e['rounds_played'];mean5=lambda p:mean(nn(p['pts'])) if len(nn(p['pts']))>=5 else None;cr=cm=0
                for c in e['euroleague']['clubs']:
                    for r in range(2,R+1):
                        q=r-1
                        while q and (c,q) in PP:q-=1
                        if (c,r) in PP or not q:continue
                        ps=[p for p in Q.values() if at(p,r)==c];ky=[p for p in ps if nn(p['pts']) and mean(nn(p['pts']))>=12];bk=[p for p in ky if p['pts'][r-1] is not None and p['pts'][q-1] is None and len(nn(p['pts'][:q-1]))>=2];gn=[p for p in ky if p['pts'][r-1] is None and len(nn(p['pts'][:r-1]))>=3]
                        m=sum(p not in bk and p['pts'][r-1] is not None and mean5(p) is not None for p in ps);cr+=m if bk else 0;cm+=m if gn and not bk else 0
                x=await pg.evaluate("()=>{const r=__G('retCalc()');return [r.ret[0],r.mis[0]]}");ck(x==[cr,cm],'lyderio grįžimai ir nebuvimai',x,[cr,cm])
                fp=lambda p,r:p['pts'][r-1] if p['pts'][r-1] is not None else (p.get('ppd') or {}).get(str(r),0)
                for p in [p for p in e['rosters'][me] if p['club'] in C2][:3]:
                    w=sum(fp(p,r) for r in range(1,R+1) if p['own'][r-1]==me);await go('zaidejas-'+p['id'],1200);x=await pg.evaluate("t=>{const s=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kiek atnešė')).closest('section');return [...s.querySelectorAll('tbody tr')].find(r=>r.querySelector('a[href=\"#komanda-'+t+'\"]')).cells[2].textContent.replace(/[\\s\\u00a0]/g,'')}",me);ck(abs(num(x)-w)<.011,'kiek atnešė',p['id'],x,w)
                dv=await pg.evaluate("()=>{const x=document.createElement('div');x.innerHTML=__G('draftVsNow()');return [...x.querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),r.cells[1].textContent.replace(/[\\s\\u00a0]/g,'')])}")
                for t,x in dv:
                    L=[]
                    for y in e['draft']:
                        if y['id']==t:
                            q=[p for p in Q.values() if p['name']==y['name'] and p['club']==y['club']] or [p for p in Q.values() if p['name']==y['name']]
                            if q:L.append(q[0])
                    w=sum(opt(L,lambda p:fp(p,r) or 0)[0] for r in range(1,R+1));ck(abs(num(x)-w)<.02,'drafto komanda',t,x,round(w,2))
            ck(not er,'klaidos',nm,er[:3]);await pg.close()
        await b.close()
    print('nukeltos patikrinta',n,'nesutampa',bad);return bad
if __name__=='__main__':
    W=[a for a in sys.argv[1:] if a in ST or a=='nukeltos'] or list(ST)+['nukeltos'];B=0
    if [a for a in W if a in ST]:B+=asyncio.run(main([a for a in W if a in ST]))
    if 'nukeltos' in W:B+=asyncio.run(nukeltos())
    sys.exit(B>0)
