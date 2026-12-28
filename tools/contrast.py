# python3 tools/contrast.py PLOTIS light|dark [puslapiai]  (URL kintamasis: kita svetainės kopija)
# po to tas pats paspaudus mygtukus ir pakeitus temą neperkrovus puslapio; radus problemų baigiasi klaida (exit 1)
# tekstai su kontrastu < 4,5 (didelis < 3): ant vienspalvio fono pagal stilius, ant gradientų, paveikslėlių ir grafikuose (svg) pagal nuotraukos taškus po tekstu; HTML=SENAS.html kita index.html versija
import asyncio,io,json,os,re,sys
from PIL import Image
from playwright.async_api import async_playwright
W=int(sys.argv[1]);TH=sys.argv[2];R=sys.argv[3:] or json.load(open('/home/claude/eurolygos-fantasy/tools/routes.json'))+['komanda-titas','elg-2026-190']
JS="""()=>{const P=c=>{const m=c.match(/[\\d.]+/g);if(!m)return null;let v=m.map(Number);if(/^color\\(srgb/.test(c))v=[v[0]*255,v[1]*255,v[2]*255,v[3]===undefined?1:v[3]];if(v.length<4)v[3]=1;return v};
const L=c=>{const f=c.slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);const out={};
document.querySelectorAll('#view *, header *, .tabbar *').forEach(e=>{if(e.closest('svg,.pc-ovr,.pc-name')||!e.offsetParent)return;/* kortelės: tekstas ant nuotraukos */const t=[...e.childNodes].filter(n=>n.nodeType==3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!t||t.length<1)return;const s=getComputedStyle(e);if(parseFloat(s.fontSize)<1||s.visibility=='hidden')return;let op=1,st=[],n=e,img=0;while(n&&n.nodeType==1){const q=getComputedStyle(n);op*=parseFloat(q.opacity);if(q.backgroundImage!='none'&&/gradient|url/.test(q.backgroundImage))img=1;const b=P(q.backgroundColor);if(b&&b[3]>0){st.push(b);if(b[3]>=1)break}n=n.parentElement}
if(img)return;let bg=[255,255,255,1];st.reverse().forEach(b=>bg=mix(b,bg));const c0=P(s.color);if(!c0)return;c0[3]*=op;const c=mix(c0,bg);const a=L(c),b=L(bg),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);const fs=parseFloat(s.fontSize),big=fs>=24||(fs>=18.6&&+s.fontWeight>=700);const mx=Math.max(1.05/(b+.05),(b+.05)/(L([15,23,42])+.05))-.05;/* vidutinio ryškumo komandos spalva: geriausia, kas įmanoma */if(r<Math.min(mx,big?3:4.4)&&op>.6){const k=e.tagName.toLowerCase()+'.'+[...e.classList].join('.')+'<'+(e.parentElement.className&&e.parentElement.className.baseVal===undefined?e.parentElement.className:'').slice(0,24);(out[k]=out[k]||[0,r.toFixed(1),t.slice(0,18),s.color,bg.map(Math.round).slice(0,3).join()])[0]++}});return out}"""
GR=r"""()=>{const o=[];document.querySelectorAll('#view *').forEach(e=>{const sv=e.closest('svg');if(e.closest('.pc-ovr,.pc-name')||(sv&&e.tagName!=='text')||!e.checkVisibility())return;const t=[...e.childNodes].filter(n=>n.nodeType==3&&/[\p{L}\p{N}]/u.test(n.data));if(!t.length)return;let op=1,n=e,g=sv?1:0;const s=getComputedStyle(e);if(s.visibility=='hidden')return;while(n&&n.nodeType==1&&n.id!='view'){const q=getComputedStyle(n);op*=+q.opacity;if(q.backgroundImage!='none')g=1;n=n.parentElement}if(!g||op<.6)return;const r=document.createRange();r.selectNodeContents(t[0]);const b=r.getBoundingClientRect();if(b.width<3||b.height<4||b.x<0||b.right>innerWidth)return;const cx=b.x+b.width/2,cy=b.y+b.height/2;for(let a=e.parentElement;a&&a.id!='view';a=a.parentElement){if(getComputedStyle(a).overflow!='visible'){const q=a.getBoundingClientRect();if(cx<q.x||cx>q.right||cy<q.y||cy>q.bottom)return}}o.push({x:b.x,y:b.y+scrollY,w:b.width,h:b.height,c:sv?s.fill:s.color,op:op*(sv?+s.fillOpacity:1),fs:parseFloat(s.fontSize)*(sv?Math.hypot(e.getScreenCTM().a,e.getScreenCTM().b):1),fw:+s.fontWeight,k:e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'')+'<'+((sv||e.parentElement).getAttribute('class')||'').slice(0,20),t:t[0].data.trim().slice(0,18)})});return o}"""
def P(c):
    v=[float(x) for x in re.findall(r'[\d.]+',c)]
    if c.startswith('color('): v=[x*255 for x in v[:3]]+v[3:]
    return v if len(v)>3 else v+[1]
def L(c): f=[x/255/12.92 if x/255<=.03928 else ((x/255+.055)/1.055)**2.4 for x in c[:3]]; return .2126*f[0]+.7152*f[1]+.0722*f[2]
async def pix(pg,r,G):
    await pg.set_viewport_size({'width':W,'height':min(16000,await pg.evaluate('document.documentElement.scrollHeight'))}); await pg.wait_for_timeout(1800); E=await pg.evaluate(GR);  # visas puslapis lange, kad nuotrauka nepastumtų elementų
    st=await pg.add_style_tag(content='#view *{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}#view svg text{fill:transparent!important;stroke:none!important}.tabbar,header,.sdock,#aibtn,.totop{visibility:hidden!important}')
    im=Image.open(io.BytesIO(await pg.screenshot(full_page=True))).convert('RGB'); await st.evaluate('e=>e.remove()'); P2={(z['k'],z['t'],round(z['x']),round(z['y'])) for z in await pg.evaluate(GR)}; E=[z for z in E if (z['k'],z['t'],round(z['x']),round(z['y'])) in P2]; await pg.set_viewport_size({'width':W,'height':844}); G['n']+=len(E)  # tik nepajudėję tekstai
    for e in E:
        x,y=int(e['x']),int(e['y'])
        if y+e['h']>im.height: continue
        q=im.crop((x,y,int(x+e['w']),int(y+e['h']))); z=q.tobytes(); D=sorted(zip(z[::3],z[1::3],z[2::3]),key=L); bg=D[len(D)//2]; c=P(e['c']); a=c[3]*e['op']; l=[L([c[i]*a+bg[i]*(1-a) for i in range(3)]),L(bg)]; cr=(max(l)+.05)/(min(l)+.05)
        if cr<(3 if e['fs']>=24 or (e['fs']>=18.6 and e['fw']>=700) else 4.4): z=G['k'].setdefault(e['k'],[0,9,()]); z[0]+=1; z[1:]=[round(cr,2),(r,e['t'],e['c'],bg,e['fs'])] if cr<z[1] else z[1:]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':W,'height':844}); await pg.add_init_script(f"localStorage.setItem('ef-theme','{TH}')"); H=os.environ.get('HTML')
        if H: await pg.route('**/index.html*',lambda r:r.fulfill(path=H,content_type='text/html; charset=utf-8'))
        await pg.goto(os.environ.get('URL','http://localhost:8765/index.html')); await pg.wait_for_timeout(3000)
        print(await pg.evaluate("[document.documentElement.dataset.theme,getComputedStyle(document.body).backgroundColor]"))
        A={}; G={'n':0,'k':{}}
        for r in R:
            await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(650)
            for k,v in (await pg.evaluate(JS)).items():
                if k in A: A[k][0]+=v[0]; A[k].append(r) if len(A[k])<8 else 0
                else: A[k]=v+[r]
            await pix(pg,r,G)
        # paspaudimai: visi pirmi 12 matomų perjungiklių, kiekvienas matuojamas nusistovėjus spalvoms
        n0=0
        def add(r,o):
            for k,v in o.items(): A.setdefault(k,v+[r])
        for r in [x for x in R if x in ('agentai','komanda-titas','komandos','turai','eurolyga-klubai','zaidejai-paieska','zaidejas-kendrick-nunn','analitika-turai')] or R[:3]:
            await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(1200); Q="[...document.querySelectorAll('#view button.tog[aria-pressed],#view button.pinb')].filter(x=>x.offsetParent)"
            n=await pg.evaluate(Q+".length")
            for i in list(range(min(n,12)))+list(range(max(12,n-6),n)):
                if not await pg.evaluate("i=>{const b="+Q+"[i];if(b)b.click();return !!b}",i): break
                await pg.wait_for_timeout(700); n0+=1; add(f'{r} paspaudus {i}',await pg.evaluate(JS))
        # tema pasikeičia neperkrovus
        for r in R[:4]+['komanda-titas','eurolyga-tvarkarastis']:
            await pg.evaluate("t=>document.documentElement.setAttribute('data-theme',t)",TH); await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(1000)
            await pg.evaluate("t=>document.documentElement.setAttribute('data-theme',t)",'light' if TH=='dark' else 'dark'); await pg.wait_for_timeout(1500); add(r+' pakeitus temą',await pg.evaluate(JS)); await pix(pg,r+' pakeitus temą',G)
        await pg.evaluate("t=>document.documentElement.setAttribute('data-theme',t)",TH); print('paspaudimų',n0)
        for k,v in sorted(A.items(),key=lambda z:-z[1][0])[:45]: print(v[0],k,*v[1:])
        print('ant gradientų ir grafikuose',G['n'],'per mažas',sum(v[0] for v in G['k'].values()))
        for k,v in sorted(G['k'].items(),key=lambda z:-z[1][0])[:30]: print(v[0],k,v[1],*v[2])
        await b.close(); bad=len(A)+len(G['k']); print('problemų rūšių',bad); return bad
sys.exit(bool(asyncio.run(main())))
