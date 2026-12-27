import asyncio,json,sys
from playwright.async_api import async_playwright
R=[r for r in dict.fromkeys(json.load(open('/home/claude/eurolygos-fantasy/tools/routes.json'))+['komanda-titas','zaidejas-elijah-bryant','elp-861529'])]
if len(sys.argv)>2: R=sys.argv[2:]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':844}); c=await pg.context.new_cdp_session(pg); await pg.goto(sys.argv[1]); await pg.wait_for_timeout(6000); await c.send('Emulation.setCPUThrottlingRate',{'rate':4}); T=[]
        for r in R:
            t=await pg.evaluate("""r=>new Promise(z=>{const t=performance.now();location.hash=r;let last=t,n=0;const o=new PerformanceObserver(l=>{for(const e of l.getEntries())last=Math.max(last,e.startTime+e.duration)});o.observe({entryTypes:['longtask']});requestAnimationFrame(()=>requestAnimationFrame(()=>{const f=performance.now()-t;setTimeout(()=>{o.disconnect();z([Math.round(f),Math.round(last-t)])},700)}))})""",r); T.append((t[0],t[1],r))
        T.sort(reverse=True); print(T[:16]); print('mediana',sorted(x[0] for x in T)[len(T)//2]); await b.close()
asyncio.run(main())
