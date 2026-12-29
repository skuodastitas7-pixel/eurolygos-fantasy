"""Nutrūkęs data-x.json: tylus siuntimas ne klaida (puslapis pats bando iš naujo), o nepavykus rodomas „Bandyti dar kartą“, kuris veikia.
Eurolygos rungtynių ir klubų istorijos (elg-, elc-) puslapiai data-x.json neskaito: be jo atrodo lygiai taip pat, atsidaro jo nelaukdami.
python3 tools/xfail_test.py [--html SENAS.html]  (~2 min., reikia . tools/serve.sh, 0 = gerai)"""
import os,sys
from playwright.sync_api import sync_playwright
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=sys.argv[sys.argv.index('--html')+1] if '--html' in sys.argv else os.path.join(P,'index.html');S=open(F).read();U='http://localhost:8765/index.html';bad=0
V="()=>{const v=document.getElementById('view');return [v.querySelectorAll('h3.sect').length,v.textContent.length,!!v.querySelector('#retry-x'),v.getAttribute('aria-busy'),v.textContent.slice(0,60)]}"
def ok(n,c,x=''):
    global bad
    bad+=not c;print('' if c else 'BLOGAI',n,x)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def page(st):
        g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page();g.on('pageerror',lambda e:ok('klaida',False,str(e)[:150]));g.route('**/index.html*',lambda r:r.fulfill(body=S,content_type='text/html; charset=utf-8'));g.route('**/accounts.google.com/**',lambda r:r.abort())
        def x(r):
            st['n']+=1
            if st['n']<=st['fail']:r.abort()
            else:r.continue_()
        g.route('**/data-x.json',x);return g
    for r in ('zaidimai','eurolyga-istorija','zaidejas-elijah-bryant','analitika-kategorijos','elp-861529'):
        st=dict(n=0,fail=1);g=page(st);g.goto(U+'#lentele');g.wait_for_selector('#view h3.sect',timeout=60000);g.wait_for_timeout(2600)
        g.evaluate("r=>location.hash=r",r);g.wait_for_timeout(3000);v=g.evaluate(V);ok('nutrūkus tyliam siuntimui atsidaro '+r,st['n']>=2 and v[1]>1000 and not v[2],[st['n']]+v[:3]);g.context.close()
    st=dict(n=0,fail=99);g=page(st);g.goto(U+'#zaidejas-elijah-bryant');g.wait_for_timeout(6000);v=g.evaluate(V);ok('visai nesant ryšio rodomas mygtukas',v[2],v);k=st['n'];g.wait_for_timeout(2500);ok('be mygtuko nebesiunčia',st['n']-k<=1,st['n']-k);st['fail']=0
    if v[2]:g.click('#retry-x');g.wait_for_timeout(3000);v=g.evaluate(V);ok('mygtukas veikia',v[1]>1000 and not v[2],v)
    st['fail']=99;g.evaluate("location.hash='lentele'");g.wait_for_timeout(1500);ok('kiti puslapiai veikia',g.evaluate(V)[0]>3);g.context.close()
    # elg-, elc-: turinys be data-x.json toks pat, puslapis jos nelaukia
    for r in ('elg-2026-190','elg-2026-132','elg-2005-10','elc-3501','elc-3543'):
        T=[]
        for f in (0,99):
            st=dict(n=0,fail=f);g=page(st);g.goto(U+'#'+r);g.wait_for_timeout(5500);T.append(g.evaluate("()=>document.getElementById('view').textContent"));g.context.close()
        ok(r+' be data-x.json toks pat',T[0]==T[1] and len(T[0])>1000,[len(x) for x in T])
    # nutrūkęs hist.json: prašymas nekartojamas, mygtukas atkuria
    H=dict(n=0,fail=1);g=b.new_context(viewport={'width':390,'height':844}).new_page()
    def hh(r):
        H['n']+=1;r.abort() if H['fail'] else r.continue_()
    g.route(lambda u:'localhost' not in u,lambda r:r.abort());g.route('**/hist.json*',hh);g.goto(U+'#elg-2026-190');g.wait_for_timeout(6000);n=H['n'];ok('nutrūkęs hist.json nekartojamas',n<=3 and g.locator('#retry-h').count()==1,n)
    H['fail']=0;g.click('#retry-h');g.wait_for_timeout(4000);ok('hist.json mygtukas veikia',len(g.evaluate("document.getElementById('view').textContent"))>2000);g.context.close()
    print('blogų',bad);b.close()
sys.exit(bool(bad))
