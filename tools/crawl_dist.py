"""Visų puslapių patikra. Iš repo šaknies: python3 -m http.server 8765 &  tada python3 tools/crawl.py <plotis> <ms puslapiui> [x = rodyti ir N-1, N-2 turo tekstus]. Spausdina tik puslapius su NaN, klaidomis, horizontaliu slinkimu, be skilčių, su tuščiu mygtuku skilčių juostoje, nukirptu protokolu ar mygtuku ant puslapio pavadinimo."""
import asyncio,json,sys
from playwright.async_api import async_playwright
D=json.load(open('data.json')); N=D['rounds_played']
R=json.load(open('tools/routes.json'))+[f'eurolyga-turas-{N}',f'eurolyga-turas-{N+1}',f'elg-2026-{10*N}']+['komanda-'+t for t in D['rosters']]
JS="""()=>{const UI=()=>{const o=[],V=document.getElementById('view');if([...V.querySelectorAll('.pnav a,.secnav a')].some(a=>!a.textContent.trim()))o.push('tuščias mygtukas');
if([...V.querySelectorAll('table.glbox')].some(t=>{const b=t.closest('.tbl');return b&&b.clientWidth&&b.scrollWidth>b.clientWidth+2}))o.push('protokolas nukirptas');
for(const h of V.querySelectorAll('h1,h2')){if(!h.checkVisibility())continue;const w=document.createTreeWalker(h,4);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const g=document.createRange();g.selectNodeContents(n);for(const r of g.getClientRects())for(const b of V.querySelectorAll('button')){if(b.contains(n)||!b.checkVisibility())continue;const q=b.getBoundingClientRect();if(Math.min(r.right,q.right)-Math.max(r.left,q.left)>1&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>6)o.push('mygtukas ant pavadinimo')}}}return [...new Set(o)]};const v=document.getElementById('view');const t=v.innerText;const m=t.match(/.{0,40}(NaN|undefined|Infinity|nepavyko|Puslapis nerastas).{0,30}/);const st=[...t.matchAll(/.{0,45}\\b(?:OLD) (tur|t\\.).{0,30}/g)].slice(0,3).map(x=>x[0]);
return {n:v.querySelectorAll('h3.sect').length,len:t.trim().length,bad:m&&m[0],w:document.documentElement.scrollWidth-innerWidth,over:[...v.querySelectorAll('.tbl')].filter(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).overflowX=='visible').length,st,ui:UI()}}""".replace("OLD",f"{N-1}|{N-2}")
NS={'apzvalgos','grafikai','kalendorius','komandos','laikrastis','mano','veikla','eurolyga-istorija-klubai'}   # puslapiai, kuriuose skilčių antraščių (h3.sect) nėra tyčia: tikrinama, ar yra tekstas
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':int(sys.argv[1]),'height':900}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200])); bad=0
        if int(sys.argv[1])<1000: await pg.add_init_script("try{localStorage.setItem('ef-me','titas');localStorage.setItem('ef-watch','elijah-bryant,carlik-jones,aliou-diarra')}catch(e){}")   # siauras ekranas: nario ir stebimų žaidėjų vaizdas, platus: svečio
        await pg.goto('http://localhost:8803/index.html',wait_until='domcontentloaded'); await pg.wait_for_timeout(3500)
        for r in R:
            await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(int(sys.argv[2]))
            o=await pg.evaluate(JS)
            pr=bool(o['bad'] or o['w']>0 or (not o['n'] and (r not in NS or o['len']<200)) or o['ui']); bad+=pr
            if pr or (len(sys.argv)>3 and o['st']): print(r,o)
        ls=await pg.evaluate("localStorage.getItem('ef-errs')"); print('puslapių',len(R),'su problemomis',bad,'klaidos',er[:5],ls)
        await b.close(); return bad+len(er)+(ls not in (None,'','[]'))
sys.exit(asyncio.run(main())>0)
