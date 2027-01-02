"""Ar tas pats skaičius visuose puslapiuose vienodas. Reikia 8765 serverio. python3 tools/same.py  (prieš kiekvieną publikavimą turi rodyti 0)
Kiekvienam puslapiui: komandos eilutėje turi būti laukiama reikšmė iš data.json (kito turo prognozė, sezono tempas, šansai, kortos); klubų reitingai abiejuose puslapiuose.
  python3 tools/same.py jautrumas   (kiek svetimos komandos reikšmių patikra praleistų)
  python3 tools/same.py --html SENAS.html --data SENAS.json   (kita versija: ar patikra randa senas klaidas)"""
import asyncio,json,math,re,sys
from playwright.async_api import async_playwright
OPT={k:sys.argv[sys.argv.index(k)+1] for k in('--html','--data') if k in sys.argv}
d=json.load(open(OPT.get('--data','data.json')));T=list(d['rosters']);NM={m['id']:m['team'] for m in d['managers']};A=d['advice'];H=d['odds']['history'][-1]['teams'];C=d['cardplan'];NR=d['rounds_played']+1
f1=lambda v:(f'{math.floor(abs(v)*10+.5+1e-9)/10:.1f}').replace('.',',');exp={t:f1(A[t]['next']) for t in T};sea={t:f1(A[t]['season']) for t in T}
pc=lambda v:['<1 %'] if 0<v<.005 else [f'{math.floor(v*100+.5)} %'];card=lambda t,k:next(f1(x[k]) for x in C[t]['rows'] if x['r']==(C[t]['h2'][k] or NR))
# puslapis -> [(kas, komandos reikšmės)]
CK={'lentele':[('prognozė',lambda t:[exp[t]])],'eurolyga-analize':[('prognozė',lambda t:[exp[t]]),('sezono tempas',lambda t:[sea[t]])],'analitika-prognozes':[('prognozė',lambda t:[exp[t]])],
    'galios-reitingas':[('prognozė',lambda t:[exp[t]])],'eurolyga-kitas':[('prognozė',lambda t:[exp[t]])],'koeficientai':[('šansai',lambda t:pc(H[t]['win'][0])+[f1(H[t]['win'][0]*100)+' %']+(['<0,1 %'] if H[t]['win'][0]<.001 else [])+[f'{H[t]["win"][0]*100:.2f}'.replace('.',',')])],
    'analitika-kortos':[('Triple Captain',lambda t:['+'+card(t,'tc')] if A[t].get('tc_free') else ['panaudota']),('Bench Boost',lambda t:['+'+card(t,'bb')] if A[t].get('bb_free') else ['panaudota'])]}
# eilutės, kuriose minima tik ši komanda; reikšmė turi stovėti atskirai (ne 1,5 vietoj 11,5)
ROW="""t=>{const own=n=>new Set([...n.querySelectorAll('a[href^="#komanda-"]')].map(q=>q.getAttribute('href').slice(9).split('~')[0])),o=new Set();for(const x of document.querySelectorAll('#view a[href^="#komanda-'+t+'"]')){let e=x.closest('tr,li,.pcard,.trow')||x.parentElement;while(e.parentElement&&e.parentElement.id!='view'&&own(e.parentElement).size<2)e=e.parentElement;if(own(e).size<2)o.add(e)}return [...o].map(e=>{const w=document.createTreeWalker(e,4);let n,q=[];while(n=w.nextNode())q.push(n.textContent);return q.join('|').replace(/[\\s\\u00a0]+/g,' ')})}"""
inrow=lambda rows,vals:any(re.search(r'(?<![\d,])'+re.escape(v)+r'(?!\d|,\d)',x) for x in rows for v in vals)
num=lambda s:float(re.search(r'[−-]?\d+(?:,\d+)?',s)[0].replace('−','-').replace(',','.'));slug=lambda c:c.lower().replace('ž','z')
TXT="document.getElementById('view').textContent.replace(/[\\s\\u00a0]+/g,' ')"
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':900});
        SRC=open(OPT.get('--html','index.html')).read();HK='function roundGrades(r){';assert SRC.count(HK)==1;SRC=SRC.replace(HK,'window.__G={rg:roundGrades,sec:roundGradeSection,coach:coachData,on:onCourt,all:allPlayers,an:analysis,vc:valueCurve,rec:recordHunt,pi:p=>PIDX[p]};\n'+HK)   # svetainės funkcijos patikroms be puslapio
        await pg.route('**/index.html*',lambda r,q:r.fulfill(body=SRC,content_type='text/html; charset=utf-8'))
        if '--data' in OPT:await pg.route('**/data.json*',lambda r,q,b=open(OPT['--data']).read():r.fulfill(body=b,content_type='application/json'))
        await pg.goto('http://localhost:8765/index.html');await pg.wait_for_timeout(4000)
        async def go(r,w=700):
            await pg.evaluate("r=>location.hash=r",r);await pg.wait_for_timeout(w);return await pg.evaluate(TXT)
        for r,L in CK.items():
            await go(r,900);rw={t:await pg.evaluate(ROW,t) for t in T}
            for nm,fn in L:
                if sys.argv[1:]==['jautrumas']:
                    q=[(t,u) for t in T for u in T if t!=u and not set(fn(t))&set(fn(u))];print(r,nm,'nepagauta',sum(inrow(rw[t],fn(u)) for t,u in q),'iš',len(q))
                for t in T:
                    n+=1
                    if not inrow(rw[t],fn(t)):bad+=1;print('NESUTAMPA',r,nm,t,'laukta',fn(t))
        for t in T:   # asmeniniai puslapiai
            await pg.evaluate("t=>localStorage.setItem('ef-me',t)",t);tx=await go('pagalba',150);tx=await go('mano',800)
            for nm,v in(('prognozė',f'turo prognozė{exp[t]}'),('streso testas',f'pagal prognozes: {exp[t]} FPTS'),('šansai','Šansai'+pc(H[t]['win'][0])[0])):
                n+=1
                if v not in tx:bad+=1;print('NESUTAMPA mano',nm,t,'laukta',v)
            tx=await go('turo-patarejas~'+t,800);n+=2
            if f'turui{exp[t]}' not in tx:bad+=1;print('NESUTAMPA patikra prognozė',t,exp[t])
            s=A[t]['cplan']
            if f"{f1(s['v'])} FPTS" not in tx:bad+=1;print('NESUTAMPA patikra kapitono planas',t,s['v'])
            tx=await go('komandu-palyginimas',400)
        # klubų tempas ir reitingai: Klubų ir klubo puslapiai = euroleague.clubs.adv
        K={slug(c):k['adv'] for c,k in d['euroleague']['clubs'].items()};await go('eurolyga-klubai',900);Z=await pg.evaluate("()=>{const t=[...document.querySelectorAll('#view table')].find(t=>/Puolimo reitingas/.test(t.tHead?.textContent));return [...t.tBodies[0].rows].map(r=>[r.querySelector('a').getAttribute('href').slice(8),...[...r.cells].slice(3,7).map(c=>c.textContent)])}")
        for i,(c,*v) in enumerate(Z):
            if i%7==0:   # klubo puslapio juosta
                await go('klubas-'+c);w=await pg.evaluate("()=>['Tempas','Puolimo reitingas','Gynybos reitingas','Skirtumas'].map(n=>[...document.querySelectorAll('#view dl > div')].find(x=>x.querySelector('dt')?.textContent.trim()==n)?.querySelector('dd').textContent||'999')")
            for k,x,y in zip(('poss','ortg','drtg','net'),v,w if i%7==0 else v):
                n+=1
                if abs(num(x)-K[c][k])>.051 or abs(num(y)-K[c][k])>.051:bad+=1;print('NESUTAMPA klubas',c,k,x,y,'laukta',K[c][k])
        # mainai: skaičius ir kreditai Mainų puslapyje ir Analitikoje; prizų kelio šansas; minutės žaidėjo puslapyje ir agentų lentelėje
        TR=[x for g in d['transfers'] for x in g['deals'] if x['kind']=='trade' and not x.get('undo')];CR=d['credits']['teams'];sg=lambda v:('+' if v>0 else '−' if v<0 else '')+str(abs(v))
        TB="t=>{const T=[...document.querySelectorAll('#view table')].find(x=>x.tHead?.textContent.replace(/\\s/g,'').startsWith(t));return T?[...T.tBodies[0].rows].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),...[...r.cells].slice(1).map(c=>c.textContent.replace(/[\\s\\u00a0]+/g,''))]):[]}"
        tx=await go('mainai',900);A1={x[0]:x[1:] for x in await pg.evaluate(TB,'KomandaMainaiLaimėti')};n+=1
        if not re.search(f'Iš viso ?{len(TR)} ?įvykusių',tx):bad+=1;print('NESUTAMPA mainai iš viso, laukta',len(TR))
        await go('analitika-mainai',1200);A2={x[0]:x[1:] for x in await pg.evaluate(TB,'KomandaMainųBalansas')}
        for t in T:
            c=sum(t in(x['a'],x['b']) for x in TR);n+=3
            if A1.get(t,['']*3)[0]!=str(c) or A2.get(t,[''])[0]!=str(c):bad+=1;print('NESUTAMPA mainų skaičius',t,A1.get(t),A2.get(t),'laukta',c)
            if A1.get(t,['']*3)[2]!=sg(CR[t]['tin']-CR[t]['tout']):bad+=1;print('NESUTAMPA mainų kreditai',t,A1.get(t),'laukta',sg(CR[t]['tin']-CR[t]['tout']))
        await go('analitika-sezonas',1200);A3={x[0]:x[1] for x in await pg.evaluate(TB,'KomandaIki3vietos')}
        for t in T:
            if 'top3:'+pc(H[t]['top3'][0])[0].replace(' ','') not in A3.get(t,''):bad+=1;print('NESUTAMPA prizų kelias',t,A3.get(t),H[t]['top3'][0])
        ap={p['id']:p for v in d['rosters'].values() for p in v}|{p['id']:p for p in d['free_agents']};zero=[i for i,p in ap.items() if (p.get('bs') or [0])[0] and any(m==0 for m,v in zip(p['min'],p['pts']) if v is not None)][:6]
        for i in zero:
            tx=await go('zaidejas-'+i,500);n+=1;z=[m or 0 for m,v in zip(ap[i]['min'],ap[i]['pts']) if v is not None];w=sum(z)/len(z);g=set(re.findall(r'Minutės ?(\d+,\d)',tx))
            if len(g)!=1 or abs(num(min(g))-w)>.07:bad+=1;print('NESUTAMPA minutės',i,g,'laukta',w)
        async def eq(nm,x,w):
            nonlocal bad,n
            n+=1
            if x!=w:bad+=1;print('NESUTAMPA',nm,'yra',str(x)[:160],'laukta',str(w)[:160])
        SEC="n=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith(n));return h?h.closest('section').textContent.replace(/[\\s\\u00a0]+/g,' '):''}"
        first={m['id']:m['first'] for m in d['managers']};R=NR-1;al=list(ap.values());pn=lambda v:('+' if math.floor(v*10+.5+1e-9)>=0 else '−')+f1(abs(math.floor(v*10+.5+1e-9)/10))
        # kortų kalendorius = turų prognozė
        for t in T:
            await go('analitika-kortos',150);await pg.evaluate("t=>document.querySelector('#view [data-cpt=\"'+t+'\"]').click()",t);await pg.wait_for_timeout(250)
            v=await pg.evaluate("()=>{const t=[...document.querySelectorAll('#view table')].find(t=>/^TurasSudėtis/.test(t.tHead?.textContent.replace(/\\s/g,'')));return t?[...t.tBodies[0].rows].map(r=>r.cells[1].textContent.trim()):[]}")
            await eq('kortų kalendoriaus sudėtis '+t,v,[f1(x) for x in A[t]['per']])
        # trenerio mainų balansas = Mainų laimėtojų lentelė
        await go('analitika-sudetys',900);cs=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Trenerio įvertinimas'));return [...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),r.querySelector('[title^=\"Mainai: \"]').title.slice(8)])}")
        for t,v in cs:x,w=(num(re.sub(r'\s','',z)) for z in(v,A2[t][1]));await eq('trenerio mainų balansas '+t,x if abs(x-w)>.11 else w,w)
        # rinkos indeksas be atšauktų mainų
        U={(g['round'],k) for g in d['transfers'] for k,x in enumerate(g['deals']) if x.get('undo')};mvn=lambda p:sum((m[0],m[1]) not in U for m in p['moves']);await go('analitika-mainai',900)
        mi=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Žaidėjų rinkos indeksas'));return [...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a').getAttribute('href').slice(10),+r.lastElementChild.textContent])}")
        await eq('rinkos indeksas',mi,[[i,mvn(ap[i])] for i,_ in mi]);await eq('rinkos indekso viršūnė',[x[1] for x in mi],sorted(map(mvn,al),reverse=True)[:len(mi)])
        # turo įvertinimas: antraštėje arčiausiai maksimumo buvusi sudėtis
        ef={t:next(x['act']/x['opt'] for x in d['hindsight'][t] if x['r']==R) for t in T};bw=' ir '.join(first[s['id']] for s in d['standings'] if ef[s['id']]>max(ef.values())-1e-9);await go('turai',900);tx=await pg.evaluate(SEC,f'{R} turo įvertinimas')
        await eq('turo įvertinimo antraštė',bool(re.search('sudėliojo '+bw+r'\b',tx)),True);tx=await go('laikrastis',700);await eq('laikraščio turo treneris',bool(re.search('Turo treneris ?'+bw+' surinko',tx)),True)
        # turo antraštė ir pažymys visiems turams; trenerio įvertinimas: laisvieji agentai iš sudėčių, kortos, svoriai, lygiems vidutinė vieta
        T1=[s['id'] for s in d['standings']];HS={(t,x['r']):x for t in T for x in d['hindsight'][t]}
        def gr(v,asc=False):return {t:10-(sum((v[u]<v[t]) if asc else (v[u]>v[t]) for u in v)+(sum(v[u]==v[t] for u in v)-1)/2)*9/(len(v)-1) for t in v}
        J=await pg.evaluate("R=>{const o={};for(let r=1;r<=R;r++){const e=document.createElement('div');e.innerHTML=window.__G.sec(r);o[r]=[e.querySelector('p.data').textContent.replace(/[\\s\\u00a0]+/g,' '),Object.fromEntries(window.__G.rg(r).map(x=>[x.id,x.g]))]}return o}",R)
        for r in range(1,R+1):
            e={t:HS[t,r]['act']/HS[t,r]['opt'] for t in T1};mx=max(e.values());ls=max(HS[t,r]['lost'] for t in T1);w1=' ir '.join(first[t] for t in T1 if mx-e[t]<1e-9);z1=J[str(r)][0]
            await eq(f'{r} turo antraštė',(f'sudėliojo {w1} (' in z1,any(f'paliko {first[t]} (' in z1 for t in T1 if HS[t,r]['lost']==ls)),(True,True))
            a1,b1=gr(e),gr({t:HS[t,r]['cap_lost'] for t in T1},True);await eq(f'{r} turo pažymys (sudėtis ×2, kapitonas ×1)',[t for t in T1 if abs(J[str(r)][1][t]-(2*a1[t]+b1[t])/3)>1e-6],[])
        fa=dict.fromkeys(T,0)
        for p in al:
            mv=[m for m in p['moves'] if (m[0],m[1]) not in U]
            for k,m in enumerate(mv):
                if not m[2] and m[3]:fa[m[3]]+=sum(x['counted'] or 0 for r in range(m[0],min(mv[k+1][0] if k+1<len(mv) else 99,R+1)) if p['own'][r-1]==m[3] for x in d['lineups'][m[3]][str(r)] if x['name']==p['name'])
        CO={x['id']:x for x in await pg.evaluate("()=>window.__G.coach()")};await eq('trenerio laisvųjų agentų taškai',{t:round(CO[t]['fa'],2) for t in T},{t:round(fa[t],2) for t in T})
        CG={t:sum(s['gain'] for s in d['specials'] if s['team']==t) for t in T};await eq('trenerio kortų taškai',{t:round(CO[t]['cards'],2) for t in T},{t:round(CG[t],2) for t in T})
        su=lambda t,k:sum(x[k] or 0 for x in d['hindsight'][t]);G5=dict(eff=gr({t:su(t,'act')/su(t,'opt') for t in T}),cap=gr({t:round(su(t,'cap_lost'),6) for t in T},True),cards=gr({t:round(CG[t],6) for t in T}),trade=gr({t:CO[t]['trade'] for t in T}),fa=gr({t:round(fa[t],6) for t in T}))
        for k in G5:await eq('trenerio balas '+k,[t for t in T if abs(CO[t]['g_'+k]-G5[k][t])>1e-6],[])
        await eq('trenerio bendras balas (sudėtis ×2)',[t for t in T if abs(CO[t]['total']-(2*G5['eff'][t]+sum(G5[k][t] for k in('cap','cards','trade','fa')))/6)>1e-6],[])
        # 0 min. = nežaidė
        OC=await pg.evaluate("R=>Object.fromEntries(window.__G.all().map(p=>[p.id,Array.from({length:R},(_,i)=>window.__G.on(p,i+1)?1:0).join('')]))",R)
        await eq('žaidė aikštėje (0 min. = ne)',[i for i,p in ap.items() if OC[i]!=''.join(str(int(v is not None and m!=0)) for v,m in zip(p['pts'],p['min']))],[])
        # klubų FPTS iš tuometinių klubų: el. protokolų klubas (hist/g), ne dabartinis
        CS={};HG=json.load(open('hist/g/2026.json'));gid={v:g for g in d['euroleague']['games'] for v in[d['euroleague']['bx'].get(str(g[0]))] if v}
        for g in HG['g']:
            for k in(0,1):
                for x in g[10+k]:
                    p=ap.get(HG['site'].get(x[0]));c=gid[g[0]][3+k]
                    if p and p['pts'][g[3]-1] is not None:CS[c]=CS.get(c,0)+p['pts'][g[3]-1]
        AN=await pg.evaluate("()=>Object.fromEntries(Object.entries(window.__G.an().C).map(([k,v])=>[k,v.cf]))");await eq('klubo žaidėjų FPTS per rungtynes',[(c,round(AN[c],1),round(CS[c]/R,1)) for c in CS if abs(AN[c]-CS[c]/R)>.06],[])
        for c in('HTA','CZV'):
            tx=await go('klubas-'+slug(c),600);await eq('klubo puslapio FPTS '+c,f'kartu surenka {f1(CS[c]/R)} FPTS' in tx,True)
        # klubą keitusio žaidėjo puslapis: kiekvieno turo rungtynės iš protokolų; vienas PIR
        for i,p in ap.items():
            if not p.get('cl') and i not in('jared-butler','kamar-baldwin','chris-silva'):continue
            await go('zaidejas-'+i,600);h=await pg.evaluate("()=>[...document.querySelectorAll('#view .ssc-c')].map(a=>a.getAttribute('href'))");w={g[3]:f'#elg-2026-{g[0]}' for g in HG['g'] for x in g[10]+g[11] if HG['site'].get(x[0])==i};await eq('žaidėjo grafiko rungtynės '+i,{r:h[r-1] for r in w},w)
        for i in list(dict.fromkeys(['elijah-bryant','kamar-baldwin','chris-silva']+[p['id'] for p in sorted((p for p in al if p.get('bs')),key=lambda p:-(p['avg'] or 0))[:12]])):
            await go('zaidejas-'+i,500);b1=ap[i]['bs'];z=set(await pg.evaluate("()=>{const v=document.querySelector('#view').textContent.replace(/[\\s\\u00a0]+/g,' ');return [...v.matchAll(/(?:Naudingumas \\(PIR\\)|PIR per rungtynes) ?([−-]?\\d+,\\d)/g)].map(m=>m[1])}"));await eq('PIR '+i,sorted(z),[f1(b1[10]/b1[0])])
        # istorija: nuoroda į panaikintą raktą veda į sujungtą žaidėją, žurnale abi dalys; geriausias sezonas; žaidėjas be Sofascore profilio
        HJ=json.load(open('hist.json'));SM,AG=HJ['gl']['same'],HJ['gl']['agg'];BS=json.load(open('data-x.json'))['elhist']['best'][0]
        for k in('eAFC','eAQU','eAIP','e009661'):
            await go('elp-'+k,2500);v=await pg.evaluate("()=>[document.querySelector('#view h2.page').firstChild.textContent,[...document.querySelectorAll('#view .glrounds summary small')].reduce((s,x)=>s+parseInt(x.textContent),0),/undefined|NaN/.test(document.getElementById('view').innerText)]");b0=SM.get(k,k);await eq('istorijos nuoroda '+k,v,[ap[next((i for i in HJ['site'] if str(HJ['site'][i])==b0 and i in ap),'')]['full'] if any(str(HJ['site'][i])==b0 and i in ap for i in HJ['site']) else HJ['players'].get(b0,['?'])[0],AG.get(b0,[0])[0],False])
        tx=await go('elp-eAKK',1500);await eq('istorijos žaidėjas be Sofascore profilio','35,3' in tx and 'nerastas' not in tx,True)
        tx=await go('eurolyga-istorija-rekordai',1500);tx=await pg.evaluate(SEC,'Geriausi visų laikų fantasy sezonai');await eq('geriausias istorijos sezonas',BS[2] in tx[:400] and f1(BS[6]) in tx[:400],True)
        # prognozė ir faktas be kortų taškų
        G=lambda t,r:sum(s['gain'] for s in d['specials'] if s['team']==t and s['round']==r);HB={h['before']:h['teams'] for h in d['odds']['history'] if h['before']<=R};df=lambda t,r:d['rounds'][r-1]['scores'][t]-G(t,r)-HB[r][t]['exp']
        await go('turai',700);sv=await pg.evaluate("r=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith(r+' turas: prognozė'));return Object.fromEntries([...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),r.lastElementChild.textContent.trim()]))}",R)
        await eq('turo prognozė ir faktas',sv,{t:pn(df(t,R)) for t in sv})
        await go('koeficientai',900);ov=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Prognozuota ir surinkta'));return Object.fromEntries([...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),r.lastElementChild.textContent.trim()]))}")
        await eq('vid. nuokrypis nuo prognozės',ov,{t:pn(sum(df(t,r) for r in HB)/len(HB)) for t in ov})
        # pozicijų stiprumas: komandos puslapis, komandų poreikiai, palyginimas
        pv=lambda t,k:sum(sorted([p['proj']['season'] for p in d['rosters'][t] if p['pos']==k],reverse=True)[:3 if k=='C' else 4]);avp={k:sum(pv(t,k) for t in T)/len(T) for k in 'GFC'}
        await go('analitika-mainai',900);nd=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Komandų poreikiai'));return Object.fromEntries([...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a[href^=\"#komanda-\"]').getAttribute('href').slice(9),[...r.cells].slice(1,4).map(c=>c.textContent)]))}")
        for t in T:
            w=[pv(t,k)/avp[k]-1 for k in 'GFC'];n+=2
            if any(abs(num(x)-100*y)>.55 for x,y in zip(nd[t],w)):bad+=1;print('NESUTAMPA komandų poreikiai',t,nd[t],[round(100*y,1) for y in w])
            await go('komanda-'+t,500);v=await pg.evaluate("()=>[...document.querySelectorAll('#view .ps-v')].map(x=>x.firstChild.textContent.trim())")
            if len(v)!=3 or any(abs(num(x)-pv(t,k))>.0501 for x,k in zip(v,'GFC')):bad+=1;print('NESUTAMPA pozicijų stiprumas',t,v)
        tx=await go('komandu-palyginimas',500);S0=[s['id'] for s in d['standings']];q=re.findall(r'sezono prognozė (\d+,\d) prieš (\d+,\d)',tx);await eq('komandų palyginimo pozicijos',len(q)==3 and any(all(abs(num(x)-pv(u,k))<=.0501 for k,z in zip('GFC',q) for x,u in zip(z,(a,b))) for a in T for b in T if a!=b),True)
        # kapitono pagalbininkas: pagal prognozę, rizikos žodis toks pat kaip Kapitono rizikos lentelėje
        await go('analitika-kapitonai',900);rz=dict(await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kapitono rizika'));return [...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a').getAttribute('href').slice(10),r.cells[4].textContent.trim()])}"))
        for t in T:
            await pg.evaluate("t=>localStorage.setItem('ef-me',t)",t);await go('pagalba',150);await go('mano',700);L=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kapitono pagalbininkas'));return [...h.closest('section').querySelectorAll('table.ag tbody tr')].map(r=>{const a=r.querySelector('a[href^=\"#zaidejas-\"]');return [a.getAttribute('href').slice(10),r.textContent]})}");x=[ap[i]['proj']['x'] for i,_ in L]
            await eq('kapitono pagalbininko tvarka '+t,x,sorted((p['proj']['x'] for p in d['rosters'][t] if p['proj']['p']>=.5),reverse=True)[:3])
            for i,z in L:
                if i in rz and 'gali nežaisti' not in z:await eq('kapitono rizika '+i,(' svyruoja' in z and 'vidutiniškai' not in z,'stabilus' in z),(rz[i]=='rizikingas',rz[i]=='saugus'))
        tx=await go('agentai',700);await eq('be patarimo, kiek siūlyti','Siūlyti' in tx or 'Kreditų patarėjas' in tx,False)
        # laikraščio rinka: naujausi mainai (prieš paskutinį turą ir po jo), kaip veiklos puslapyje
        nt=[x for g in sorted((g for g in d['transfers'] if g['round']>=R),key=lambda g:g['round']) for x in g['deals'] if not x.get('undo')];tr=[x for x in nt if x['kind']=='trade'][-3:];fn={m['id']:m['name'].split()[0] for m in d['managers']};tx=await go('laikrastis',700)
        await eq('laikraščio mainai',[f"{fn[x['a']]} ir {fn[x['b']]} ({', '.join(x['a_gives'])} už {', '.join(x['b_gives'])})" in tx for x in tr],[True]*len(tr));await eq('laikraščio laisvieji agentai',f"Laisvųjų agentų ėjimų: {sum(x['kind']!='trade' for x in nt)}." in tx,True)
        # seniai nežaidusiam (0 min. = nežaidė) dabartinės formos nėra
        def lastp(p):return next((r for r in range(R,0,-1) if p['pts'][r-1] is not None and (p.get('min') or [None]*R)[r-1]!=0),0)
        for p in al:
            if sum(v is not None for v in p['pts'])<5:continue
            l=lastp(p);v=await pg.evaluate("i=>window.__G.vc(window.__G.pi(i))",p['id']);await eq('forma '+p['id'],(f'Paskutinį kartą žaidė {l} ture' in v,'Dabar žaidžia' in v and R-l>=2),(R-l>=2,False))
        # paaiškinimai, kurie buvo netikri
        tx=await go('eurolyga-prognoze',600);await eq('lygiųjų paaiškinimas kaip el_stats.tie','tarpusavio pergalių, tada tarpusavio taškų skirtumo ir tik tada bendro skirtumo' in tx,True)
        pf=sum(x['act']>=x['opt']-.01 for v in d['hindsight'].values() for x in v);tx=await go('sprendimai',600);await eq('„niekas nepasieks“, nors pasiekta '+str(pf)+' k.','niekas nepasieks' in tx and pf>0,False)
        # kapitonų suvestinėje ir raiščio uždarbis bei dažniausias kapitonas; tos pačios lentelės nekartojamos kitur
        tx=await go('analitika-kapitonai',900);J=await pg.evaluate("()=>{const s=[...document.querySelectorAll('#view h3.sect')].find(h=>h.textContent.startsWith('Kapitonų suvestinė')).closest('section'),h=[...s.querySelectorAll('thead th')].map(x=>x.textContent.trim());return [...s.querySelectorAll('tbody tr')].map(r=>Object.fromEntries([...r.cells].map((c,i)=>[h[i],i==1?c.querySelector('a').getAttribute('href').slice(9):c.textContent.trim()])))}")
        for x in J:
            t=x['Komanda'];L=[p for r in range(1,R+1) for p in d['lineups'][t][str(r)] if p['slot'] in('C','T')];c={}
            for p in L:c[p['name']]=c.get(p['name'],0)+1
            m=re.match(r'(.*)\s\((\d+)\)$',x.get('Dažniausias',''));await eq('kapitonų suvestinė '+t,[num(re.sub(r'\s','',x.get('Uždirbta raiščiu','0'))),bool(m) and c.get(m[1])==int(m[2])==max(c.values())],[round(sum((p['counted'] or 0)-(p['pts'] or 0) for p in L),2),True])
        # mėgstamiausias kapitonas komandos puslapyje = suvestinė; kapitono rekordas = Analitika (abu su Triple Captain)
        FV={x['Komanda']:re.sub(r'[\s\u00a0]+',' ',x.get('Dažniausias','')) for x in J}
        for t in T:
            await go('komanda-'+t,500);v=await pg.evaluate("()=>{const x=[...document.querySelectorAll('#view dl > div')].find(x=>x.querySelector('dt')?.textContent.trim()=='Mėgstamiausias kapitonas');return x?x.querySelector('dd').textContent.replace(/[\\s\\u00a0]+/g,' '):''}");await eq('mėgstamiausias kapitonas '+t,re.sub(r' (\d+) k\.$',r' (\1)',v),FV.get(t))
        cr=max(p['counted'] or 0 for t in T for r in range(1,R+1) for p in d['lineups'][t][str(r)] if p['slot'] in('C','T'));v=await pg.evaluate("()=>{const e=document.createElement('div');e.innerHTML=window.__G.rec();const x=[...e.querySelectorAll('dl > div')].find(x=>x.querySelector('dt').textContent=='Kapitono rekordas');return x?x.querySelector('dd').firstChild.textContent:''}");await eq('kapitono rekordas (Rekordų medžioklė)',num(v),cr)
        tx=await go('analitika-kapitonai',900);v=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kapitonų rekordai'));return h?[...h.closest('section').querySelectorAll('td')].map(c=>c.textContent):[]}");await eq('kapitono rekordas = Analitika',any(re.search(r'(?:Triple Captain: |įskaityta )'+re.escape(('%g'%cr).replace('.',','))+r'(?!\d|,)',x) for x in v),True)
        await eq('kapitonų paaiškinimas kaip redo.hindsight','geriausias startinio penketo žaidėjas' in tx,True)
        for r,z in(('analitika-kapitonai','Raiščio sąskaita'),('analitika-prognozes','Geriausios prognozės:'),('analitika-pasiekimai','Serijų kalendorius'),('analitika-kortos','Kortų laiko juosta')):await eq('dublis '+z,z in await go(r,600),False)
        print('palyginta',n,'nesutampa',bad);await b.close();return bad
sys.exit(asyncio.run(main())>0)
