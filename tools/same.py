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
        for k,u,ct in(('--html','**/index.html*','text/html; charset=utf-8'),('--data','**/data.json*','application/json')):
            if k in OPT:await pg.route(u,lambda r,q,b=open(OPT[k]).read(),c=ct:r.fulfill(body=b,content_type=c))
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
            if v!=[f1(pv(t,k)) for k in 'GFC']:bad+=1;print('NESUTAMPA pozicijų stiprumas',t,v)
        tx=await go('komandu-palyginimas',500);S0=[s['id'] for s in d['standings']];q=re.findall(r'sezono prognozė (\d+,\d) prieš (\d+,\d)',tx);await eq('komandų palyginimo pozicijos',len(q)==3 and any([[f1(pv(a,k)),f1(pv(b,k))] for k in 'GFC']==[list(x) for x in q] for a in T for b in T if a!=b),True)
        # kapitono pagalbininkas: pagal prognozę, rizikos žodis toks pat kaip Kapitono rizikos lentelėje
        await go('analitika-kapitonai',900);rz=dict(await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kapitono rizika'));return [...h.closest('section').querySelectorAll('tbody tr')].map(r=>[r.querySelector('a').getAttribute('href').slice(10),r.cells[4].textContent.trim()])}"))
        for t in T:
            await pg.evaluate("t=>localStorage.setItem('ef-me',t)",t);await go('pagalba',150);await go('mano',700);L=await pg.evaluate("()=>{const h=[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.startsWith('Kapitono pagalbininkas'));return [...h.closest('section').querySelectorAll('table.ag tbody tr')].map(r=>{const a=r.querySelector('a[href^=\"#zaidejas-\"]');return [a.getAttribute('href').slice(10),r.textContent]})}");x=[ap[i]['proj']['x'] for i,_ in L]
            await eq('kapitono pagalbininko tvarka '+t,x,sorted((p['proj']['x'] for p in d['rosters'][t] if p['proj']['p']>=.5),reverse=True)[:3])
            for i,z in L:
                if i in rz and 'gali nežaisti' not in z:await eq('kapitono rizika '+i,(' svyruoja' in z and 'vidutiniškai' not in z,'stabilus' in z),(rz[i]=='rizikingas',rz[i]=='saugus'))
        tx=await go('agentai',700);await eq('be patarimo, kiek siūlyti','Siūlyti' in tx or 'Kreditų patarėjas' in tx,False)
        print('palyginta',n,'nesutampa',bad);await b.close();return bad
sys.exit(asyncio.run(main())>0)
