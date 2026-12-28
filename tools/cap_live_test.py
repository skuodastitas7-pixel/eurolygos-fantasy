"""Kapitono planas prieš turą (redo.capplan) ir naršyklės skaičiavimas (capSteps) turi sutapti; gyvo turo pranešimai pagal scenarijus. Reikia 8765 serverio. python3 tools/cap_live_test.py [scenarijų ekranai]"""
import asyncio,json,math,datetime,copy,sys
from playwright.async_api import async_playwright
d=json.load(open('data.json'));NR=d['rounds_played']+1;G=sorted([g for g in d['euroleague']['games'] if g[1]==NR],key=lambda g:g[2]);T0=G[0][2]
iso=lambda t:datetime.datetime.fromtimestamp(t,datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
def live(done,pts):   # done: kiek pirmos dienos rungtynių baigta, pts: {komanda: kapitono taškai}
    e=copy.deepcopy(d);cl={c for g in G[:done] for c in(g[3],g[4])};teams={}
    for t,ros in d['rosters'].items():
        rows=[]
        for p in ros:
            sl=d['advice'][t]['slots'][p['id']];first=d['advice'][t]['cplan']['steps'][0]['id']
            if sl=='C' and p['id']!=first:sl='S'
            if p['id']==first:sl='C'
            pl=p['club'] in cl;v=(pts if sl=='C' else 10) if pl else None;rows.append(dict(name=p['name'],club=p['club'],slot=sl,pts=v,counted=(v or 0)*(2 if sl=='C' else 1),played=pl))
        teams[t]=dict(pts=sum(r['counted'] for r in rows),left=sum(not r['played'] for r in rows),rows=rows)
    e['live']=dict(round=NR,read='testas',games=[dict(home=g[3],away=g[4],at=iso(g[2]),done=i<done,hs=80 if i<done else None,**{'as':70 if i<done else None}) for i,g in enumerate(G)],teams=teams,pl={})
    e['livetips']=dict(round=str(NR),odds=dict(round=NR,read='testas',sims=1,teams={t:dict(exp=v['exp'],next=v['next'],win=v['win'],top3=v['top3']) for t,v in d['odds']['history'][-1]['teams'].items()},h2h=d['odds']['history'][-1]['h2h']))
    return e
SRC=open('index.html').read().replace('function capSteps(list){','window.__T={EL:function(){return EL()},get S(){return S},capSteps:function(x){return capSteps(x)},capLive:function(x){return capLive(x)}};\nfunction capSteps(list){',1)
async def hi(rt,req):await rt.fulfill(body=SRC,content_type='text/html; charset=utf-8')
async def main():
    n1=sum(g[2]<T0+18*3600 for g in G)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);bad=0
        for nm,data,now in(('prieš turą',d,None),('žaidžia dabar',live(0,None),T0+6500),('po dienos, 40',live(n1,40),T0+16*3600),('po dienos, 5',live(n1,5),T0+16*3600),('viskas baigta',live(len(G),5),G[-1][2]+9000)):
            pg=await b.new_page(viewport={'width':390,'height':900});er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
            if now:await pg.add_init_script(f"(()=>{{const D=Date,o={now*1000}-D.now();window.Date=class extends D{{constructor(...a){{a.length?super(...a):super(D.now()+o)}}static now(){{return D.now()+o}}}}}})()")
            async def h(rt,req,dj=json.dumps(data)):await rt.fulfill(body=dj,content_type='application/json')
            await pg.route('**/data.json*',h);await pg.route('**/index.html*',hi);await pg.goto('http://localhost:8765/index.html');await pg.evaluate("localStorage.setItem('ef-me','titas')");await pg.wait_for_timeout(3500)
            if not now:
                r=await pg.evaluate("""()=>{const {EL,S,capSteps}=window.__T,gm={};EL().games.filter(g=>g[1]===EL().next_round).forEach(g=>{gm[g[3]]=gm[g[4]]=g[2]});return Object.keys(S.data.rosters).map(t=>{const a=capSteps(S.data.rosters[t].filter(p=>gm[p.club]).map(p=>({p,ts:gm[p.club]}))),b=S.data.advice[t].cplan.steps;return [t,a.map(x=>x.p.id).join(),b.map(x=>x.id).join(),Math.max(...a.map((x,i)=>Math.abs(x.min-(b[i]?b[i].min:99))))]})}""")
                for x in r:
                    ok=x[1]==x[2] and x[3]<.6;bad+=not ok;print('OK ' if ok else 'BLOGAI',x)
            else:
                print('##',nm);[print('  ',x) for x in await pg.evaluate("['titas','vakaris','tadas'].map(t=>{const e=document.createElement('div');e.innerHTML=window.__T.capLive(t);return t+': '+e.textContent})")]
                if nm!='viskas baigta':
                    for t in d['rosters']:   # riba turo metu = riba plane prieš turą
                        x=await pg.evaluate("t=>{const e=document.createElement('div');e.innerHTML=window.__T.capLive(t);return e.textContent}",t);m=d['advice'][t]['cplan']['steps'][0]['min'];k=[str(math.ceil(m+j)) for j in(-.1,0,.1)]
                        if len(d['advice'][t]['cplan']['steps'])>1 and not any(' '+q+' FPTS' in x or 'nei '+q+'.' in x for q in k):bad+=1;print('  RIBA',t,m,x)
                for rt in('mano','turo-patarejas','komanda-titas','lentele','turai'):
                    await pg.evaluate("r=>location.hash=r",rt);await pg.wait_for_timeout(900);t=await pg.evaluate("document.getElementById('view').innerText")
                    if 'NaN' in t or 'undefined' in t:bad+=1;print('  NaN',rt)
                await pg.evaluate("location.hash='turo-patarejas'");await pg.wait_for_timeout(1500);await pg.screenshot(path=f'/tmp/cl{now}.png')
            print('  klaidos',er);bad+=len(er);await pg.close()
        print('problemų',bad);await b.close();return bad
sys.exit(asyncio.run(main())>0)
