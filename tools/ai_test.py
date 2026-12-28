"""AI asistento įrankių išvestis turi sutapti su svetainės patarimais. Reikia 8765 serverio."""
import asyncio,json,sys
from playwright.async_api import async_playwright
d=json.load(open('data.json'))
SRC=open('index.html').read().replace('function capSteps(list){','window.__A=function(n,a){return Promise.resolve(AI_TOOLS.filter(function(t){return t.name===n})[0].execute(a))};window.__A=(function(f){return function(n,a){try{return f(n,a)}catch(e){return Promise.reject(e)}}})(window.__A);\nfunction capSteps(list){',1)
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
        x=await pg.evaluate("a=>window.__A('site_insights',a)",dict(topic='patterns'));print(len(x['tested']),x['no_effect'])
        # istorijos sezonas: visi rašymo būdai, neatpažintas grąžina klaidą su sąrašu
        T=lambda n,a:pg.evaluate("([n,a])=>window.__A(n,a).catch(e=>({ERR:e.message}))",[n,a])
        for s,w in{'22/23':'22/23','2022/23':'22/23','2022-23':'22/23','2022–2023':'22/23','2022/2023':'22/23','2022-2023 m. sezonas':'22/23','2223':'22/23','2023':'22/23','2000':'00/01','':'26/27','2022/24':None,'1995/96':None,'praeitas':None,'2050':None}.items():
            o=await T('el_history',dict(kind='season',query=s));ok=(o.get('season')==w and (s not in('2023','2000') or o.get('note'))) if w else ('ERR' in o and '22/23' in o['ERR']);bad+=not ok
            if not ok or s=='2023':print('sezonas',repr(s),o.get('season'),o.get('note'),o.get('ERR','')[:80])
        o=await T('el_history',dict(kind='top_games'));bad+=not all(len(g['season'])==5 and g['season'][2]=='/' for g in o) or o[0]['season']!='23/24';print(o[0])
        # aprašymuose pažadėti laukai tikrai grąžinami
        o=await T('euroleague_standings',{});bad+=not(len(o['columns'])==len(o['table'][0]) and any(abs(r[5])>1 for r in o['table']));print(o['columns'],o['table'][0])
        o=await T('site_insights',dict(topic='luck'));bad+=not all(isinstance(z['fpts_over_projection'],(int,float)) for z in o['teams']);print(o['teams'][0])
        # virš prognozių be kortų taškų, mainų balansas = Mainų puslapio
        N=d['rounds_played'];nm={m['team']:m['id'] for m in d['managers']};G=lambda t,r:sum(s['gain'] for s in d['specials'] if (s['team'],s['round'])==(t,r));HB={h['before']:h['teams'] for h in d['odds']['history'] if h['before']<=N}
        for z in o['teams']:bad+=abs(z['fpts_over_projection']-sum(d['rounds'][r-1]['scores'][nm[z['team']]]-G(nm[z['team']],r)-HB[r][nm[z['team']]]['exp'] for r in HB))>.11
        o=await T('site_insights',dict(topic='coach'));w=sum(z['trades_net'] for z in o['season']);bad+=abs(w)>.6;print('mainų balansų suma',round(w,2));mx=max(z['lineup_pct'] for z in o['last_round']);print('turo maksimumas',mx)
        o=await T('player_detail',dict(player=d['rosters']['titas'][0]['id']));bad+=len(o['proj_by_round'])!=38-d['rounds_played'];o=await T('club_detail',dict(club='ŽAL'));bad+=not(o['fpts_allowed_per_game'] or {}).get('G');print(o['fpts_allowed_per_game'])
        print('problemų',bad+len(er),er);await b.close();return bad+len(er)
sys.exit(asyncio.run(main())>0)
