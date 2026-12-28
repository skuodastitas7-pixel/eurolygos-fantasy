"""Skiltys: ar nuoroda ir paieška nuveda į ATVERTĄ skiltį, ar atidarytos skilties lentelės telpa.
  python3 tools/sect_test.py nuorodos            # 390 px, #puslapis~skiltis (~1,5 min.)
  python3 tools/sect_test.py paieska 390         # visos paieškos skiltys (~2 min.)
  python3 tools/sect_test.py lenteles 768 [0/3]  # suskleistos skiltys atidaromos paspaudus (~2 min.), 390, 768, 1024, 1280 (telefone 9+ stulpelių lentelės slenkamos į šoną tyčia, jos neskaičiuojamos)
  ... --html /tmp/old.html                       # kita index.html versija
Reikia . tools/serve.sh. Radus klaidų baigiasi kodu 1."""
import json,os,sys
from playwright.sync_api import sync_playwright
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:];F=os.path.join(P,'index.html')
if '--html' in A:i=A.index('--html');F=A[i+1];del A[i:i+2]
K=A[0] if A else 'nuorodos';W=int(A[1]) if len(A)>1 else 390;a,m=map(int,(A[2] if len(A)>2 else '0/1').split('/'))
S=open(F).read();q="function srNorm(s)";assert S.count(q)==1;S=S.replace(q,"window.__x=function(c){return eval(c)};\n"+q)
# skiltis atverta (turinys matomas) ir jos antraštė lango viršuje
OK="s=>{if(!s)return 'nėra';const r=s.getBoundingClientRect(),h=s.querySelector('h3.sect');if(!r.height)return 'nematoma';if(s.matches('.sclosed,.scol:not(.open)')||(h&&h.getAttribute('aria-expanded')==='false'))return 'suskleista';return r.top<-50||r.top>innerHeight-120&&scrollY+innerHeight<document.documentElement.scrollHeight-5?'ne ten '+Math.round(r.top):''}"
def slow(g,ms=110):  # laukia, kol nustos judėti (4 vienodi matavimai iš eilės; vieta dar taisoma iki 0,9 s)
    y=None;k=0
    for _ in range(40):
        g.wait_for_timeout(ms);z=g.evaluate("[scrollY,document.documentElement.scrollHeight,document.getElementById('view').getAttribute('aria-busy')].join()")
        k=k+1 if z==y and not z.endswith('true') else 0;y=z
        if k==4:return
bad=n=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':W,'height':844});er=[];g.on('pageerror',lambda e:er.append(str(e)[:160]))
    g.route('**/index.html*',lambda r:r.fulfill(body=S,content_type='text/html; charset=utf-8'));g.route('**/accounts.google.com/**',lambda r:r.abort())
    g.goto('http://localhost:8765/index.html');g.wait_for_selector('#view h3.sect',timeout=60000);g.wait_for_timeout(3000);go=lambda r:g.evaluate("r=>location.hash=r",r)
    if K=='nuorodos':
        for base in ['komanda-titas','komanda-vakaris','zaidejas-kendrick-nunn','zaidejas-jonas-valanciunas','klubas-zal','analitika-turai','analitika-sezonas']:
            go(base);g.wait_for_timeout(900);slow(g);x=0
            for i in g.evaluate("[...document.querySelectorAll('#view section[id]')].filter(x=>x.querySelector(':scope>h3.sect')).map(x=>x.id)"):
                go('taisykles');g.wait_for_timeout(120);go(base+'~'+i);g.wait_for_timeout(250);slow(g);o=g.evaluate("i=>("+OK+")(document.getElementById(i))",i);n+=1
                if o:x+=1;print('BLOGAI',base,i,o)
            bad+=x
        h=b.new_page(viewport={'width':W,'height':844});h.route('**/index.html*',lambda r:r.fulfill(body=S,content_type='text/html; charset=utf-8'));h.route('**/accounts.google.com/**',lambda r:r.abort())
        for r,i in (('komanda-titas','s-kapitonai-ir-suolas'),('zaidejas-kendrick-nunn','s-kiekvienas-turas')):   # tiesiogiai atidaryta nuoroda (be ankstesnio puslapio)
            h.goto('about:blank');h.goto('http://localhost:8765/index.html#'+r+'~'+i);h.wait_for_selector('#view h3.sect',timeout=60000);h.wait_for_timeout(2500);slow(h);o=h.evaluate("i=>("+OK+")(document.getElementById(i))",i);n+=1;bad+=bool(o);print('BLOGAI' if o else '','tiesiogiai',r,i,o)
    elif K=='paieska':
        g.evaluate("document.getElementById('srch-btn').click()");g.wait_for_function("__x('!!SRCH.sect')",timeout=60000);g.evaluate("__x('srClose()')")
        for r,t in g.evaluate("()=>__x('SRCH.sect').map(e=>[e.r,e.t])")[a::m]:
            g.evaluate("([r,t])=>{window.__e=__x('SRCH.sect').find(z=>z.r===r&&z.t===t);__x('srGo(window.__e)')}",[r,t]);g.wait_for_timeout(120);slow(g,90)
            o=g.evaluate("t=>("+OK+")(([...document.querySelectorAll('#view h3.sect')].find(x=>__x('secTitle')(x).trim()===t)||[...document.querySelectorAll('#view h3.sect')].find(x=>x.textContent.trim().indexOf(t)===0)||document.body).closest('section'))",t);n+=1
            if o:bad+=1;print('BLOGAI',r,'|',t,'|',o)
    else:
        L=0
        for r in [r for r in json.load(open(P+'/tools/routes.json')) if r!='draftas'][a::m]:
            go(r);g.wait_for_timeout(600);slow(g)
            if not g.evaluate("()=>{document.querySelectorAll('#view .tbl>table').forEach(t=>t.dataset.v0=t.offsetWidth?1:0);const h=[...document.querySelectorAll('#view section.scol>h3.sect[aria-expanded=false]')];h.forEach(x=>x.click());return h.length}"):continue
            g.wait_for_timeout(450);x=g.evaluate("()=>[...document.querySelectorAll('#view section.scol .tbl>table')].filter(t=>t.offsetWidth&&t.dataset.v0=='0'&&!(innerWidth<720&&t.tHead&&t.tHead.rows[t.tHead.rows.length-1].cells.length>8&&!t.matches('.kct,.tcard'))).map(t=>[t.parentNode.scrollWidth-t.parentNode.clientWidth,t.closest('section').querySelector('h3').innerText.split('\\n')[0],innerWidth<720&&t.matches('.kct')?80:2])");n+=len(x)
            z=[q for q in x if q[0]>q[2]]
            if z:bad+=len(z);print('BLOGAI',r,z)
    print(K,W,'patikrinta',n,'blogų',bad,er[:3]);b.close()
sys.exit(bool(bad or er))
