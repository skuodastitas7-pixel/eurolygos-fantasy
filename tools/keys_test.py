"""Klaviatūra: langai (paieška, komandos nuotrauka, lygos, skilties nuotrauka, AI) ir lentelių rikiavimas. Perpiešus puslapį fokusas lieka ant to paties valdiklio. python3 tools/keys_test.py [SENAS.html]  (0 = gerai)"""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=b.new_page(viewport={'width':1280,'height':800}); bad=[]; er=[]
    g.on('pageerror',lambda e:er.append(str(e)[:150])); g.route('**/accounts.google.com/**',lambda r:r.abort())
    g.add_init_script("window.claude={use:n=>Promise.resolve(n==='sample'?{limits:()=>Promise.resolve({})}:n==='user'?{id:()=>Promise.resolve('t')}:null)}")
    def ok(n,c): print('' if c else 'BLOGAI',n); c or bad.append(n)
    vis=lambda s:g.evaluate("s=>{const e=document.querySelector(s);return !!e&&!e.hidden&&e.getClientRects().length>0}",s)
    foc=lambda s:g.evaluate("s=>!!document.activeElement.closest(s)",s)
    def dlg(n,btn,box,wait=600,trap=True):
        g.wait_for_selector(btn,timeout=20000); g.locator(btn).first.focus(); g.keyboard.press('Enter')
        try: g.wait_for_selector(box,state='visible',timeout=60000)
        except Exception: ok(n+' atsidaro',False); return
        g.wait_for_timeout(wait); ok(n+': fokusas lange',foc(box))
        if trap:
            t=1
            for k in ['Tab']*14+['Shift+Tab']*16: g.keyboard.press(k); t=t and foc(box)
            ok(n+': Tab lieka lange',bool(t))
        g.keyboard.press('Escape'); g.wait_for_timeout(500); ok(n+': Esc uždaro',not vis(box)); ok(n+': fokusas grįžta',foc(btn.split(':visible')[0]))
    if len(sys.argv)>1: g.route('**/index.html*',lambda r:r.fulfill(path=sys.argv[1],content_type='text/html; charset=utf-8'))
    g.goto('http://localhost:8765/index.html'); g.wait_for_selector('#view h3.sect',timeout=60000); g.wait_for_timeout(3000)
    dlg('paieška','#srch-btn','#srch'); dlg('lygos','#lg-btn','#lgdlg'); dlg('AI','#aibtn','#aipanel',trap=False)
    g.evaluate("location.hash='komanda-titas'"); g.wait_for_timeout(2500); dlg('komandos nuotrauka','[data-tphoto]:visible','#tphdlg',1500)
    g.evaluate("location.hash='turai'"); g.wait_for_timeout(2500); dlg('skilties nuotrauka','#view h3.sect .snapb:visible','#snap-sheet',800)
    T="()=>{const t=[...document.querySelectorAll('#view table.ag')].filter(t=>t.offsetParent)[0];return [...t.tBodies[0].rows].map(r=>r.cells[0].textContent).join('|')}"
    V="()=>{const k=document.querySelector('#view th[aria-sort]').cellIndex,t=[...document.querySelectorAll('#view table.ag')].filter(t=>t.offsetParent)[0];return [...t.tBodies[0].rows].filter(r=>!r.classList.contains('sum')).map(r=>parseFloat(r.cells[k].textContent.replace(/\\s/g,'').replace('−','-').replace(',','.')))}"
    a=g.evaluate(T); h=g.locator('#view table.ag thead th:visible').nth(2); h.focus(); g.keyboard.press('Enter'); c=g.evaluate(T); v=g.evaluate(V)
    ok('rikiavimas Enter: žyma',h.get_attribute('aria-sort')=='descending'); ok('rikiavimas Enter: eilutės nuo didžiausio',c!=a and len(v)>5 and v==sorted(v,reverse=True))
    g.keyboard.press('Space'); v=g.evaluate(V); ok('rikiavimas tarpu: žyma',h.get_attribute('aria-sort')=='ascending'); ok('rikiavimas tarpu: eilutės nuo mažiausio',g.evaluate(T)!=c and v==sorted(v))
    # pasirinkus klaviatūra puslapis perpiešiamas: fokusas ir slinkimo vieta lieka
    for r,s in [('analitika-patikra','[data-lct]'),('lentele','[data-str]'),('komandu-palyginimas','[data-tcmp]'),('analitika-saveika','[data-oop]'),('eurolyga-turas-14','select:not([data-lct])'),('eurolyga-traumos','[data-injall]'),('koeficientai','[data-ohk][aria-pressed=false]'),('menuo','[data-month][aria-pressed=false]'),('turai','[data-rft][aria-pressed=false]'),('zaidejai-paieska','[data-ff][aria-pressed=false]'),('zaidejai-reitingas','[data-rkmore]'),('komanda-titas','[data-luv][aria-pressed=false]'),('analitika-kortos','[data-cpt][aria-pressed=false]'),('analitika-lenteles','[data-labt]'),('analitika-vietos','[data-labtm]'),('analitika-zaidejai','[data-fh][aria-pressed=false]'),('analitika-teisejai','[data-refsort][aria-pressed=false]')]:
        g.evaluate("r=>location.hash=r",r); g.wait_for_timeout(1300); g.evaluate("s=>{const e=[...document.querySelectorAll('#view '+s)][0],c=e&&e.closest('.scol:not(.open)');if(c)c.querySelector('h3').click()}",s); g.wait_for_timeout(150); l=g.locator('#view '+s+':visible'); n='fokusas perpiešus: '+r+' '+s
        if not l.count(): ok(n+' (nėra valdiklio)',False); continue
        l.first.focus(); K="()=>{const a=document.activeElement;return a.tagName+[...a.attributes].filter(x=>/^data-(?!ink)/.test(x.name)).map(x=>x.name+x.value)}"; k=g.evaluate(K); y=g.evaluate("scrollY"); sel=k.startswith('SELECT'); u=sel and g.evaluate("()=>{const a=document.activeElement;return a.selectedIndex===a.length-1}")
        g.keyboard.press(('ArrowUp' if u else 'ArrowDown') if sel else 'Enter'); g.wait_for_timeout(900)
        k2=g.evaluate(K); ok(n+('' if k2==k or r=='eurolyga-turas-14' else ' -> '+k2[:40]),(k2.startswith('SELECT') if r=='eurolyga-turas-14' else k2==k) and (r=='eurolyga-turas-14' or abs(g.evaluate("scrollY")-y)<80))
    ok('be klaidų '+str(er),not er); print('blogų',len(bad)); b.close()
sys.exit(bool(bad))
