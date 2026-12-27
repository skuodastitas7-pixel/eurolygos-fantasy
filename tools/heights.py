import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':844}); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3500)
        for r in sys.argv[1:]:
            await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(2500)
            print('==',r,await pg.evaluate("document.documentElement.scrollHeight/844"))
            print(await pg.evaluate("()=>{const f=(e,d)=>[...e.children].filter(x=>x.offsetHeight>60).map(x=>'  '.repeat(d)+x.tagName+'.'+String(x.className).slice(0,30)+' '+x.offsetHeight+' '+(x.querySelector('h3,h4')?.textContent||'').slice(0,50)+(d<3&&x.offsetHeight>900?'\\n'+f(x,d+1).join('\\n'):''));return f(document.getElementById('view'),0).join('\\n')}"))
        await b.close()
asyncio.run(main())
