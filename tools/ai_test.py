"""AI asistento įrankių išvestis turi sutapti su svetainės patarimais. Reikia 8765 serverio."""
import asyncio,json
from playwright.async_api import async_playwright
d=json.load(open('data.json'))
SRC=open('index.html').read().replace('function capSteps(list){','window.__A=function(n,a){return Promise.resolve(AI_TOOLS.filter(function(t){return t.name===n})[0].execute(a))};\nfunction capSteps(list){',1)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
        async def hi(rt,req):await rt.fulfill(body=SRC,content_type='text/html; charset=utf-8')
        await pg.route('**/index.html*',hi);await pg.goto('http://localhost:8765/index.html');await pg.wait_for_function('window.__A&&document.querySelectorAll("#view h3.sect").length>2',timeout=40000);await pg.wait_for_timeout(1500);bad=0
        for t in d['rosters']:
            o=await pg.evaluate("t=>window.__A('fantasy_team',{team:t})",t);A=d['advice'][t];s=o['captain_plan']['steps']
            ok=[x['player']['id'] for x in s]==[x['id'] for x in A['cplan']['steps']] and o['proj_next']==A['next'] and (o['cards']['triple_captain']=='panaudota' or o['cards']['triple_captain']['best_round']==d['cardplan'][t]['h2']['tc']);bad+=not ok
        print(json.dumps({k:o[k] for k in o if k!='roster'},ensure_ascii=False)[:2600])
        r=d['rosters'];x=await pg.evaluate("a=>window.__A('trade_eval',a)",dict(team_a='titas',team_b='vakaris',a_gives=[next(p['full'] for p in r['titas'] if p['pos']=='G')],a_gets=[next(p['full'] for p in r['vakaris'] if p['pos']=='G')]))
        print(x);bad+=abs(x['a']['next_before']-d['advice']['titas']['next'])>.11
        x=await pg.evaluate("a=>window.__A('site_insights',a)",dict(topic='patterns'));print(len(x['tested']),x['no_effect']);print('problemų',bad+len(er),er);await b.close()
asyncio.run(main())
