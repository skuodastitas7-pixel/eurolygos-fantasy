"""Spaudžia visų puslapių jungiklius ir tikrina, ar neatsirado „[object“, „undefined“, „NaN“ ir ar lentelių eilutės turi tiek langelių, kiek antraštė.
  python3 tools/click.py 1280 0/4            # ketvirtadalis maršrutų (0/4 ... 3/4), 390 telefonui; reikia 8765 serverio (. tools/serve.sh)
  python3 tools/click.py 1280 0/1 zaidejai   # tik nurodyti puslapiai
  python3 tools/click.py 1280 0/1 zaidejai --html /tmp/old.html   # kita index.html versija
Radus klaidų baigiasi kodu 1 (12-28: dvi funkcijos plRow tuo pačiu vardu sugadino Žaidėjai > Lentelė)."""
import json,sys,os,re,collections
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:];f=os.path.join(ROOT,'index.html')
if '--html' in A:i=A.index('--html');f=A[i+1];del A[i:i+2]
W=int(A[0]) if A else 1280;a,b_=map(int,(A[1] if len(A)>1 else '0/1').split('/'));R=A[2:] or [r for r in json.load(open(os.path.join(ROOT,'tools/routes.json'))) if not r.startswith(('elp-','elg-'))][a::b_]
S=open(f).read()
# to paties lygio dvigubos funkcijos (vėlesnė tyliai pakeičia ankstesnę)
dup=[k for k,v in collections.Counter(re.findall(r'^function (\w+)\(',S,re.M)).items() if v>1]
J="""()=>{const v=document.getElementById('view'),o=[];const m=v.textContent.match(/.{0,30}(\\[object|NaN|undefined|Infinity).{0,20}/);if(m)o.push(m[0]);
v.querySelectorAll('table').forEach(t=>{const h=t.tHead&&t.tHead.rows[t.tHead.rows.length-1];if(!h||!t.tBodies[0])return;const n=r=>[...r.cells].reduce((a,c)=>a+c.colSpan,0),k=n(h);if([...t.tHead.rows].some(r=>[...r.cells].some(c=>c.rowSpan>1)))return;const b=[...t.tBodies[0].rows].filter(r=>!r.querySelector('[rowspan]')&&!r.matches('.kd,.sum')&&n(r)!==k&&r.cells.length>1);if(b.length)o.push('langeliai '+k+'/'+n(b[0])+' '+h.textContent.slice(0,40))});return o}"""
Q="[...document.querySelectorAll('#view button[aria-pressed]')].filter(x=>x.offsetParent&&!x.matches('.pinb'))"
bad=len(dup);n=0
if dup:print('dvigubos funkcijos',dup)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':W,'height':900});er=[];g.on('pageerror',lambda e:er.append(str(e)[:160]))
    g.route('**/index.html*',lambda r:r.fulfill(body=S,content_type='text/html; charset=utf-8'));g.route('**/accounts.google.com/**',lambda r:r.abort());g.goto('http://localhost:8765/index.html');g.wait_for_timeout(3000)
    for r in R:
        g.evaluate("r=>location.hash=r",r);g.wait_for_timeout(500);k=g.evaluate(Q+".length");seen=set()
        x=g.evaluate(J)
        if x:print(r,'-',x);bad+=1
        for i in range(min(k,40)):
            t=g.evaluate("i=>{const b="+Q+"[i];if(!b)return null;const t=b.textContent.trim().slice(0,30)+JSON.stringify({...b.dataset});b.click();return t}",i)
            if not t:break
            g.wait_for_timeout(130);n+=1;x=g.evaluate(J)
            if x and str(x) not in seen:seen.add(str(x));bad+=1;print(r,'paspaudus',t,x)
    bad+=len(er);print('paspausta',n,'blogų',bad,er[:5]);b.close()
sys.exit(bad>0)
