"""Telefono ar planšetės pasukimas: lentelės kaip atidarius iš naujo, slinkimo vieta ta pati, rašomas tekstas ir atviras langas lieka. python3 tools/rot_test.py  (~2,5 min., 0 = gerai)"""
from playwright.sync_api import sync_playwright
import sys
H="()=>[...document.querySelectorAll('#view table')].filter(t=>t.offsetWidth).map(t=>[t.className.split(' ').filter(x=>/^(kct|tcard|dfit|cpk|krow)$/.test(x)).sort().join('.'),t.querySelectorAll('thead th.kh').length,Math.max(0,t.parentNode.scrollWidth-t.parentNode.clientWidth)].join())"
T="()=>{const x=[...document.querySelectorAll('#view section[id]')].filter(x=>x.getBoundingClientRect().height&&x.getBoundingClientRect().bottom>90)[0];const b=x.getBoundingClientRect();return [x.id,((90-b.top)/b.height).toFixed(2),scrollY]}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); bad=0
    def pg(w,r):
        g=b.new_page(viewport={'width':w,'height':844}); g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.route('**/accounts.google.com/**',lambda z:z.abort()); g.goto('http://localhost:8765/index.html#'+r); g.wait_for_selector('#view h3.sect',timeout=40000); g.wait_for_timeout(2500); return g
    for a,z in((844,390),(390,1280),(390,844)):
        for r in ('turai','eurolyga-prognoze','zaidejas-kendrick-nunn','elg-2026-190'):
            g=pg(a,r); s=g.evaluate("()=>{const h=[...document.querySelectorAll('#view section[id]')].filter(x=>x.offsetHeight);h[Math.min(2,h.length-1)].scrollIntoView();scrollBy(0,60)}"); g.wait_for_timeout(300); t0=g.evaluate(T); g.set_viewport_size({'width':z,'height':844}); g.wait_for_timeout(1500); x=g.evaluate(H); t1=g.evaluate(T); g.close(); g=pg(z,r); y=g.evaluate(H); g.close(); S=lambda q:[z for z in q if not z.endswith(',0,0')]; ok=S(x)==S(y) and t0[0]==t1[0] and abs(float(t0[1])-float(t1[1]))<.06; bad+=not ok; print(a,z,r,'vienoda' if ok else [(m,n) for m,n in zip(x,y) if m!=n][:5],t0,t1,flush=True)
    # rasymas ir langas
    g=pg(844,'nauja-lyga'); q=g.locator('#view input[type=text]:visible,#view input:not([type]):visible,#view textarea:visible').first; q.click(); g.keyboard.type('abc'); g.set_viewport_size({'width':390,'height':844}); g.wait_for_timeout(1200); g.keyboard.type('def'); v=q.input_value(); bad+=v!='abcdef'; print('rašymas',v); g.close()
    g=pg(844,'turai'); g.click('#srch-btn'); g.wait_for_timeout(400); g.keyboard.type('titas'); g.set_viewport_size({'width':390,'height':844}); g.wait_for_timeout(1500); v=g.evaluate("[document.getElementById('srch').hidden,document.getElementById('srch-in').value,document.activeElement.id]"); bad+=v!=[False,'titas','srch-in']; print('paieška',v); g.keyboard.press('Escape'); g.wait_for_timeout(1500); v=g.evaluate(H); bad+=not v or 'kct' not in v[0]; print('uždarius',v[:3]); g.close()
    print('blogų',bad); b.close()
sys.exit(bool(bad))
