"""Ar tas pats skaičius visuose puslapiuose vienodas. Reikia 8765 serverio. python3 tools/same.py  (prieš kiekvieną publikavimą turi rodyti 0)
Kiekvienam puslapiui: šalia komandos pavadinimo turi būti laukiama reikšmė iš data.json (kito turo prognozė, sezono tempas, šansai, kortos)."""
import asyncio,json,math,sys
from playwright.async_api import async_playwright
d=json.load(open('data.json'));T=list(d['rosters']);NM={m['id']:m['team'] for m in d['managers']};A=d['advice'];H=d['odds']['history'][-1]['teams'];C=d['cardplan'];NR=d['rounds_played']+1
f1=lambda v:(f'{math.floor(abs(v)*10+.5+1e-9)/10:.1f}').replace('.',',');exp={t:f1(A[t]['next']) for t in T};sea={t:f1(A[t]['season']) for t in T}
pc=lambda v:['<1 %'] if 0<v<.005 else [f'{math.floor(v*100+.5)} %'];card=lambda t,k:next(f1(x[k]) for x in C[t]['rows'] if x['r']==(C[t]['h2'][k] or NR))
# puslapis -> [(kas, komandos reikšmės, atstumas po pavadinimo)]
CK={'lentele':[('prognozė',lambda t:[exp[t]],70)],'eurolyga-analize':[('prognozė',lambda t:[exp[t]],40),('sezono tempas',lambda t:[sea[t]],45)],'analitika-prognozes':[('prognozė',lambda t:[exp[t]],90)],
    'galios-reitingas':[('prognozė',lambda t:[exp[t]],420)],'eurolyga-kitas':[('prognozė',lambda t:[exp[t]],70)],'koeficientai':[('šansai',lambda t:pc(H[t]['win'][0])+[f1(H[t]['win'][0]*100)+' %','<0,1 %',f'{H[t]["win"][0]*100:.2f}'.replace('.',',')],70)],
    'analitika-kortos':[('Triple Captain',lambda t:['+'+card(t,'tc')] if A[t].get('tc_free') else ['panaudota'],60),('Bench Boost',lambda t:['+'+card(t,'bb')] if A[t].get('bb_free') else ['panaudota'],170)]}
TXT="document.getElementById('view').textContent.replace(/[\\s\\u00a0]+/g,' ')"
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':900});await pg.goto('http://localhost:8765/index.html');await pg.wait_for_timeout(4000)
        async def go(r,w=700):
            await pg.evaluate("r=>location.hash=r",r);await pg.wait_for_timeout(w);return await pg.evaluate(TXT)
        def near(tx,name,vals,k):
            i=tx.find(name)
            while i>=0:
                if any(v in tx[i:i+len(name)+k+12] for v in vals):return True
                i=tx.find(name,i+1)
            return False
        for r,L in CK.items():
            tx=await go(r)
            for nm,fn,k in L:
                for t in T:
                    n+=1
                    if not near(tx,NM[t],fn(t),k):bad+=1;print('NESUTAMPA',r,nm,t,'laukta',fn(t))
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
        print('palyginta',n,'nesutampa',bad);await b.close()
asyncio.run(main())
