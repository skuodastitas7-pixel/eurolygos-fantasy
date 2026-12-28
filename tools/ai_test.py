"""AI asistento įrankių išvestis turi sutapti su svetainės patarimais. Reikia 8765 serverio. --html SENAS.html tikrina kitą index.html."""
import asyncio,json,math,os,sys
from playwright.async_api import async_playwright
d=json.load(open('data.json'))
SRC=open(sys.argv[sys.argv.index('--html')+1] if '--html' in sys.argv else 'index.html').read().replace('function capSteps(list){','window.__A=function(n,a){return Promise.resolve(AI_TOOLS.filter(function(t){return t.name===n})[0].execute(a))};window.__A=(function(f){return function(n,a){try{return f(n,a)}catch(e){return Promise.reject(e)}}})(window.__A);\nwindow.__R=function(){return aiRules()};\nfunction capSteps(list){',1)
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
        # neatpažintas klubas, savininkas ar keliems tinkanti pavardė: klaida su galimais, o ne visas sąrašas
        P=[p for r in d['rosters'].values() for p in r]+d['free_agents'];cn=lambda c:sum(p['club']==c for p in P)
        def ck(ok,*a):
            nonlocal bad
            if not ok:bad+=1;print('  AI',*a)
        for q,c in {'Barcelona':'BAR','Barselona':'BAR','Žalgirio':'ŽAL','Paryžius':'PBB','Makabi':'MTA','Olimpiakas':'OLY','Milanas':'EA7','Real':'RMB','VIRT':'VIRT'}.items():
            o=await T('search_players',dict(club=q));ck(o.get('count')==cn(c),'search_players klubas',q,o.get('count'),cn(c));o=await T('injuries',dict(club=q));ck(all(z['club']==c for z in o.get('list',[1])),'injuries',q);o=await T('club_detail',dict(club=q));ck(o.get('code')==c,'club_detail',q,o.get('code') or o.get('ERR'))
        for n,a,w in (('search_players',dict(club='Monaco'),'ŽAL Žalgiris'),('search_players',dict(club='Belgradas'),'PAR'),('injuries',dict(club='Tel Aviv'),'HTA'),('club_detail',dict(club='xyz'),'ŽAL'),('search_players',dict(owner='Tomas'),'titas'),('fantasy_team',dict(team='Tomas'),'titas'),('el_history',dict(kind='team',query='xyz'),'Žalgiris'),
                      ('player_detail',dict(player='Jones'),'Carlik Jones (PAR'),('player_detail',dict(player=''),'nerastas'),('player_detail',dict(player='Doncic'),'nerastas')):
            o=await T(n,a);ck(w in (o.get('ERR','') if isinstance(o,dict) else ''),n,a,'turi būti klaida su sąrašu:',str(o)[:160])
        o=await T('search_players',dict(owner='Tito'));ck(o.get('count')==len(d['rosters']['titas']),'savininkas Tito',o.get('count'));o=await T('search_players',dict(owner='laisvasis agentas'));ck(o.get('count')==len(d['free_agents']),'laisvieji agentai',o.get('count'))
        o=await T('el_history',dict(kind='team',query='Žalgirio'));ck(isinstance(o,list) and len(o)>20 and {z['team'] for z in o}=={'Žalgiris'},'istorija Žalgirio',str(o)[:120])
        for q,i in {'Lo':'maodo-lo','Vezenkovas':'aleksandr-vezenkov','RJ Cole':'r-j-cole','Bryant':'elijah-bryant','Hayes-Davis':'nigel-hayes-davis'}.items():
            o=await T('player_detail',dict(player=q));ck((o.get('summary') or {}).get('id')==i,'pavardė',q,o.get('ERR') or o['summary']['id'])
        for p in P:   # visas vardas ir id visada randa tą patį žaidėją
            if (await T('player_detail',dict(player=p['full']))).get('summary',{}).get('id')!=p['id']:ck(False,'visas vardas',p['full'])
        # mainai: tikri savininkai ir patikimumas kaip svetainėje
        rs=d['rosters'];a1,a2=rs['titas'][:2];b1,b2=rs['martynas'][:2];fa=d['free_agents'][0];E=lambda **k:T('trade_eval',dict(team_a='titas',**k));I=d['proj_meta']['ideas'];pr=lambda z:f"{math.floor(z['ok']*100+.5)} %"
        for a,w in ((dict(a_gives=[b1['id']],a_gets=[a1['id']],team_b='martynas'),'martynas'),(dict(a_gives=[a1['id']],a_gets=[b1['id']]),'martynas'),(dict(a_gives=[a1['id']],a_gets=[b1['id']],team_b='vakaris'),'martynas'),(dict(a_gives=[a1['id']],a_gets=[fa['id']],team_b='martynas'),'laisvasis agentas'),(dict(a_gives=[fa['id']],a_gets=[b1['id']],team_b='martynas'),'laisvasis agentas'),(dict(a_gives=[a1['id']],a_gets=[b1['id']],team_b='Tomas'),'nerasta'),(dict(a_gives=[a1['id']],a_gets=[]),'bent po vieną')):
            o=await E(**a);ck(w in o.get('ERR',''),'trade_eval turi būti klaida',a,str(o)[:140])
        for a,w in ((dict(a_gives=[a1['id']],a_gets=[b1['id']],team_b='martynas'),pr(I['1'])),(dict(a_gives=[a1['id'],a2['id']],a_gets=[b1['id'],b2['id']],team_b='martynas'),pr(I['2'])),(dict(a_gives=[a1['id']],a_gets=[fa['id']]),pr(d['proj_meta']['fa']))):
            o=await E(**a);ck(w in o.get('reliability','') and '90 %' not in o['reliability'],'patikimumas',w,o.get('reliability') or o.get('ERR'));ck(bool(o.get('b'))==('team_b' in a),'antra pusė',a)
        R=await pg.evaluate('window.__R()');ck('viena korta' in R and '0 min' in R and 'Triple Captain' in R and not __import__('re').search('kiek siūlyti|kreditų patarėj',R,2),'sisteminis tekstas',R[:200])
        # brūkšneliai, kableliai, linksniai, taškai
        for q,i in {'Nigel Williams Goss':'nigel-williams-goss','Hayes Davis':'nigel-hayes-davis','Luwawu Cabarrot':'timothe-luwawu-cabarrot','Larkin, Shane':'shane-larkin','Williams-Goss, Nigel':'nigel-williams-goss','T.J. Shorts':'tj-shorts-ii','Valančiūno':'jonas-valanciunas','Vezenkovas':'aleksandr-vezenkov'}.items():
            o=await T('player_detail',dict(player=q));ck((o.get('summary') or {}).get('id')==i,'vardas',q,o.get('ERR','')[:80]);o=await T('search_players',dict(query=q));ck([z['id'] for z in o['players']]==[i],'search_players query',q,[z['id'] for z in o['players']])
        for p in P:
            a=p['full'].split(' ',1);o=await T('player_detail',dict(player=a[1]+', '+a[0]));ck((o.get('summary') or {}).get('id')==p['id'],'Pavardė, Vardas',a,o.get('ERR','')[:80])
        for q,c in {'Olimpia':'EA7','Olimpia Milano':'EA7','Olimpija':'OLY','Olympiakos':'OLY','Olimpiako':'OLY','Pirėjo Olimpiakas':'OLY','Bayern-Munchen':'BAY'}.items():o=await T('club_detail',dict(club=q));ck(o.get('code')==c,'klubas',q,o.get('code') or o.get('ERR','')[:80])
        for w in('FA','none',' ','','laisvasis agentas'):o=await E(a_gives=[a1['id']],a_gets=[fa['id']],team_b=w);ck(o.get('b',1) is None and pr(d['proj_meta']['fa']) in o.get('reliability',''),'team_b = nėra komandos',repr(w),o.get('ERR','')[:80])
        o=await E(a_gives=a1['id'],a_gets=fa['id']);ck('ERR' not in o,'trade_eval su eilute vietoj sąrašo',o.get('ERR'))
        for q,w in {'Tel Aviv':{'Hapoel TA','Maccabi Tel-Aviv'},'Hapoel Tel Aviv':{'Hapoel TA'},'Makabi':{'Maccabi Tel-Aviv'},'Olimpia':{'EA7 Milano'},'Lietuvos rytas':{'Rytas'},'Monako':{'Monaco Basket'},'CSKA':{'CSKA'}}.items():o=await T('el_history',dict(kind='team',query=q));ck(isinstance(o,list) and {z['team'] for z in o}==w,'istorija',q,o if isinstance(o,dict) else {z['team'] for z in o})
        # turo metu: turai, forma, vidurkis ir prognozė iš tų pačių rungtynių
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import live_state_test as LS
        ld=LS.state(LS.n1);LP=ld['live']['pl'];lk={c for g in LS.G[:LS.n1] for c in g[3:5]};NR=LS.NR;rd=lambda v:math.floor(v*10+.5+1e-9)/10;nn=LS.nn;z0=max((p for p in ld['free_agents'] if (LP.get(p['id']) or [0])[0] and LS.last(p)==NR-1),key=lambda p:p['avg'])['id'];LP[z0]=[0,None,None]
        async def h(rt,req,dj=json.dumps(ld)):await rt.fulfill(body=dj,content_type='application/json')
        await pg.route('**/data.json*',h);await pg.reload();await pg.wait_for_function('window.__A&&document.querySelectorAll("#view h3.sect").length>2',timeout=40000);await pg.wait_for_timeout(1500)
        L=[p for v in ld['rosters'].values() for p in v[:4]]+[next(p for p in ld['free_agents'] if p['id']==z0)]
        for p in L:
            o=await T('player_detail',dict(player=p['id']));s=o['summary'];q=p['proj'];y=p['club'] in lk;e=LP.get(p['id']);v=nn(p['pts'])+([e[0]] if e and e[0] is not None else []);f=nn(p['pts'])+([e[0]] if e and e[0] else [])
            ck(len(nn([z['fpts'] for z in o['rounds']]))==s['gp'] and nn([z['fpts'] for z in o['rounds']])==v and abs(sum(v)-s['total'])<.02 and (p['id']==z0 or abs(sum(v)/len(v)-s['avg'])<.06),'turo metu turai ir vidurkis',p['id'],s,v[-3:])
            ck(abs(s['form3']-sum(f[-3:])/len(f[-3:]))<.051,'turo metu forma',p['id'],s['form3'],f[-3:]);w=q['rr'][1] if y else q['x'];ck(abs(s['proj_next']-w)<.051 and s['proj_round']==NR+y and o['proj_by_round'][0]['r']==NR+y and (s['play_prob'] is None)==y,'turo metu prognozė',p['id'],s['proj_next'],w)
        o=await T('search_players',dict(sort_by='proj_next',limit=40));v=[z['proj_next'] for z in o['players']];ck(v==sorted(v,reverse=True),'rikiavimas pagal prognozę turo metu',v)
        print('problemų',bad+len(er),er);await b.close();return bad+len(er)
sys.exit(asyncio.run(main())>0)
