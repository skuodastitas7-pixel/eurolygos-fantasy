# šviesus režimas: tekstai su kontrastu < 4,5 (didelis < 3); ir pločio patikra
import asyncio,json,sys
from playwright.async_api import async_playwright
W=int(sys.argv[1]);TH=sys.argv[2];R=sys.argv[3:] or json.load(open('/home/claude/eurolygos-fantasy/tools/routes.json'))+['komanda-titas','elg-2026-190']
JS="""()=>{const P=c=>{const m=c.match(/[\\d.]+/g);if(!m)return null;let v=m.map(Number);if(/^color\\(srgb/.test(c))v=[v[0]*255,v[1]*255,v[2]*255,v[3]===undefined?1:v[3]];if(v.length<4)v[3]=1;return v};
const L=c=>{const f=c.slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);const out={};
document.querySelectorAll('#view *, header *, .tabbar *').forEach(e=>{if(e.closest('svg')||!e.offsetParent)return;const t=[...e.childNodes].filter(n=>n.nodeType==3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!t||t.length<1)return;const s=getComputedStyle(e);if(parseFloat(s.fontSize)<1||s.visibility=='hidden')return;let op=1,st=[],n=e,img=0;while(n&&n.nodeType==1){const q=getComputedStyle(n);op*=parseFloat(q.opacity);if(q.backgroundImage!='none'&&/gradient|url/.test(q.backgroundImage))img=1;const b=P(q.backgroundColor);if(b&&b[3]>0){st.push(b);if(b[3]>=1)break}n=n.parentElement}
if(img)return;let bg=[255,255,255,1];st.reverse().forEach(b=>bg=mix(b,bg));const c0=P(s.color);if(!c0)return;c0[3]*=op;const c=mix(c0,bg);const a=L(c),b=L(bg),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);const fs=parseFloat(s.fontSize),big=fs>=24||(fs>=18.6&&+s.fontWeight>=700);if(r<(big?3:4.4)&&op>.6){const k=e.tagName.toLowerCase()+'.'+[...e.classList].join('.')+'<'+(e.parentElement.className&&e.parentElement.className.baseVal===undefined?e.parentElement.className:'').slice(0,24);(out[k]=out[k]||[0,r.toFixed(1),t.slice(0,18),s.color,bg.map(Math.round).slice(0,3).join()])[0]++}});return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':W,'height':844}); await pg.add_init_script(f"localStorage.setItem('ef-theme','{TH}')"); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(3000)
        print(await pg.evaluate("[document.documentElement.dataset.theme,getComputedStyle(document.body).backgroundColor]"))
        A={}
        for r in R:
            await pg.evaluate("r=>location.hash=r",r); await pg.wait_for_timeout(650)
            for k,v in (await pg.evaluate(JS)).items():
                if k in A: A[k][0]+=v[0]; A[k].append(r) if len(A[k])<8 else 0
                else: A[k]=v+[r]
        for k,v in sorted(A.items(),key=lambda z:-z[1][0])[:45]: print(v[0],k,*v[1:])
        await b.close()
asyncio.run(main())
