"""Nukirptas ar per mažas tekstas: grafikų (svg) raidės, dvikovų vardai, žaidėjo ir komandos rungtynių eilutės.
  python3 tools/fit_test.py 390 [0/2] [puslapiai] [--html SENAS.html]   # 360, 390, 768, 1024, 1280; ~1,5 min. visi puslapiai; reikia . tools/serve.sh
Grafiko raidės bent 9 px (PC ženkliukai K ir vidurkio juostelė 8,5), nė viena neišeina už svg krašto, kur ji nukerpama."""
import json,os,sys
from playwright.sync_api import sync_playwright
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:];F=os.path.join(P,'index.html')
if '--html' in A:i=A.index('--html');F=A[i+1];del A[i:i+2]
W=int(A[0]) if A else 390;a,m=0,1
if len(A)>1 and '/' in A[1]:a,m=map(int,A.pop(1).split('/'))
R=A[1:] or (json.load(open(P+'/tools/routes.json'))+['eurolyga-istorija-tendencijos','klubas-oly','komanda-lukas'])[a::m];S=open(F).read()
J="""()=>{const o={},add=(k,t)=>{(o[k]=o[k]||[]).push(t)},vis=e=>e.checkVisibility()&&e.getClientRects().length;
document.querySelectorAll('#view svg text').forEach(e=>{if(!vis(e)||!e.textContent.trim())return;const s=e.ownerSVGElement,m=e.getScreenCTM(),v=s.getBoundingClientRect(),z=e.getBoundingClientRect();if(!v.width||!z.width)return;
const px=parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.a,m.b),k='svg.'+(s.getAttribute('class')||s.id||'');if(px<(e.matches('.kt,.avgt text')?8.4:8.95))add(k+' mažas tekstas',px.toFixed(1)+' '+e.textContent.slice(0,14));
if(getComputedStyle(s).overflow!=='visible'&&(z.right>v.right+1||z.left<v.left-1||z.bottom>v.bottom+2||z.top<v.top-2))add(k+' nukirptas',e.textContent.slice(0,20)+' '+Math.round(Math.max(z.right-v.right,v.left-z.left))+' px')});
for(const [n,q] of [['dvikovos vardas','.duc>span>b'],['rungtynių eilutė','.ss-mo b,.ss-mo small']])document.querySelectorAll('#view '+q).forEach(e=>{if(e.closest('.dpl')||!vis(e))return;if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+3)add(n+' nukirptas',e.textContent.slice(0,40))});return o}"""
bad=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':W,'height':844});er=[];g.on('pageerror',lambda e:er.append(str(e)[:160]))
    g.route('**/index.html*',lambda r:r.fulfill(body=S,content_type='text/html; charset=utf-8'));g.route('**/accounts.google.com/**',lambda r:r.abort())
    g.goto('http://localhost:8765/index.html');g.wait_for_selector('#view h3.sect',timeout=60000);g.add_style_tag(content='*{content-visibility:visible!important}');g.wait_for_timeout(2500);T={}
    for r in R:
        g.evaluate("r=>location.hash=r",r);g.wait_for_timeout(700)
        g.evaluate("document.querySelectorAll('#view .scol:not(.open)>h3.sect,#view .sclosed>h3.sect').forEach(x=>x.click());document.querySelectorAll('#view .pppanel').forEach(x=>{x.hidden=false;x.style.display='block'})");g.wait_for_timeout(350)
        for k,v in g.evaluate(J).items():bad+=len(v);T[k]=T.get(k,0)+len(v);print(r,'|',k,len(v),v[:4])
    print(W,'puslapių',len(R),'blogų',bad,T,er[:3]);b.close()
sys.exit(bool(bad or er))
