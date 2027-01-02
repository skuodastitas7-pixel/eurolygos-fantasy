"""Paieškos patikra. python3 tools/search_test.py [SENAS.html]  (linksniai, klubai, bendrapavardžiai, klausimai, meniu pavadinimai; 0 = gerai)
python3 tools/search_test.py lyginti SENAS.html  parodo užklausas, kurių atsakymas pasikeitė, nors anksčiau kas nors buvo rasta"""
import json,sys
from playwright.sync_api import sync_playwright
R='/home/claude/eurolygos-fantasy/'
CL={"PAO":["Panathinaikos","Panatinaiko"],"CZV":["Crvena zvezda","Zvezdos"],"VAL":["Valencia","Valencijos"],"FEN":["Fenerbahce","Fenerbahčės"],"OLY":["Olympiacos","Olimpiako"],"DUB":["Dubai","Dubajaus"],"BAR":["Barcelona","Barselonos"],"RMB":["Real Madrid","Realo"],"HTA":["Hapoel","Hapoelio"],"ŽAL":["Žalgiris","Žalgirio"],"PAR":["Partizan","Partizano"],"EFS":["Efes","Efeso"],"BJK":["Besiktas","Bešiktašo"],"PBB":["Paris","Paryžiaus"],"VIRT":["Virtus","Bolonijos"],"ASV":["ASVEL","Asvelio"],"BAY":["Bayern","Bajerno"],"MTA":["Maccabi","Makabi"],"EA7":["Milano","Milano Olimpijos"],"BKN":["Baskonia","Baskonijos"]}
JS=r"""CL=>{const S=c=>__x(c),n=S('srNorm'),smart=S('srSmartSafe'),find=S('srFind'),ps=S('allPlayers()').filter(p=>p.avg!=null);
const last=p=>{const a=n(p.name).split(' ').filter(x=>!/^(jr|sr|ii|iii|iv|v)\.?$/.test(x));return a[a.length-1]};
const form=l=>{let m;if(m=l.match(/^(.*[^aeiouy])(as|is|us|ys)$/))return [m[1]+(m[2]==='as'?'o':m[2]==='us'?'aus':'io')];return /[aeiouy]$/.test(l)?[]:[l+'as',l+'o']};
const cnt={};ps.forEach(p=>{const l=last(p);cnt[l]=(cnt[l]||0)+1});const o={vardininkas:[0,0,[]],linksniai:[0,0,[]],kieno:[0,0,[]],bendrapavardziai:[0,0,[]],vadovai:[0,0,[]],klubai:[0,0,[]],kada_klubas:[0,0,[]]};
const add=(k,ok,q)=>{o[k][1]++;ok?o[k][0]++:o[k][2].push(q)};
ps.forEach(p=>{const l=last(p),r='zaidejas-'+p.id;if(l.length>2)add('vardininkas',find(l).some(e=>e.r===r),l);form(l).forEach(f=>add('linksniai',find(f).some(e=>e.r===r),f));
const a=smart('kieno '+l).filter(e=>e.r.indexOf('zaidejas-')===0);if(cnt[l]===1)add('kieno',a.length&&a[0].r===r,l+'>'+(a[0]&&a[0].t));else add('bendrapavardziai',a.some(e=>e.r===r),p.name)});
const FM={titas:'tito',vakaris:'vakario',dovydas:'dovydo',lukas:'luko',martynas:'martyno',tadas:'tado',aidenas:'aideno',dominykas:'dominyko',emilis:'emilio',kornelijus:'kornelijaus'};
for(const id in FM)[id,FM[id]].forEach(f=>['vieta','kapitonas','blogiausias turas','sansai'].forEach(q=>{const a=smart(f+' '+q);add('vadovai',a.length&&(a[0].t.indexOf(S('team')(id))>=0||a[0].r==='komanda-'+id||a[0].r==='mano'),f+' '+q)}));
for(const c in CL)CL[c].forEach(f=>{const a=smart(f+' centrai'),s=S('cSh')(c),b=smart('kada žaidžia '+f);add('klubai',a.length&&a[0].t.indexOf('('+s+')')>=0,f+'>'+(a[0]&&a[0].t));add('kada_klubas',!S('elIndex().next')[c]||(b.length&&b[0].t.indexOf(s+': ')===0),f+'>'+(b[0]&&b[0].t))});
return o}"""
RUN="Q=>Q.map(q=>{let a=__x('srSmartSafe')(q),f=__x('srFind')(q);return [q,a.map(e=>e.t+' #'+e.r),f.map(e=>e.t+' #'+e.r)]})"
def page(p,f):
    h=open(f).read(); a="function srNorm(s)"; assert h.count(a)==1; h=h.replace(a,"window.__x=function(c){return eval(c)};\n"+a)
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=b.new_page(viewport={'width':1200,'height':900})
    g.route('**/index.html*',lambda r:r.fulfill(body=h,content_type='text/html; charset=utf-8')); g.route('**/accounts.google.com/**',lambda r:r.abort())
    g.add_init_script("localStorage.setItem('ef-me','titas')"); g.goto('http://localhost:8765/index.html',wait_until='domcontentloaded')
    g.wait_for_function("window.__x&&__x('!!S.data')&&document.querySelector('#view h3.sect')",timeout=60000); g.wait_for_timeout(2500)
    g.evaluate("document.getElementById('srch-btn').click()"); g.wait_for_function("__x('!!SRCH.sect&&!!S.hj&&!!S.reviews')",timeout=60000); g.wait_for_timeout(300)
    return b,g
def queries(g):
    Q=g.evaluate("""()=>{const o=[];__x('allPlayers()').forEach(p=>{o.push(p.name,p.full||p.name,'kada žaidžia '+p.name,'kieno '+p.name)});__x('S.data').managers.forEach(m=>{['','kapitonas','geriausias turas','blogiausias turas','vieta','taškai','šansai','mainai kiek','dvikovos'].forEach(z=>o.push((m.first+' '+z).trim(),(m.team+' '+z).trim()))});Object.values(__x('EL().clubs')).forEach(c=>['','centrai','gynėjai','puolėjai','traumos','tvarkaraštis'].forEach(z=>o.push((c.short+' '+z).trim(),(c.name+' '+z).trim())));__x('SR_PAGES').forEach(p=>o.push(p[1]));__x('SRCH.sect').forEach(e=>o.push(e.t));return [...new Set(o)]}""")
    return Q+['laisvi centrai','laisvi gynėjai 20+','mano puolėjai','kitų centrai','turo rekordas','rekordai','kas laimėjo 19 turą','kas paskutinis 19 ture','19 turas','20 turas','Dovydas vs Titas','Aidenas prieš Luką','kas mano kapitonas','mano vieta','mano mainai kiek','laisvas centras iš Olympiacos','kapitonas','traumos','taisyklės','draftas','kreditai','prizai','triple captain','bench boost','kitas turas','kada kitas turas','kada prasideda turas','kas laimės lygą','geriausi laisvi žaidėjai','tada','veikla','mano komanda']
with sync_playwright() as p:
    b,g=page(p,sys.argv[1] if len(sys.argv)==2 else R+'index.html')
    if len(sys.argv)>2:
        Q=queries(g); N=g.evaluate(RUN,Q); b.close(); b,g=page(p,sys.argv[2]); O=g.evaluate(RUN,Q); b.close(); k=0
        for (q,a,f),(_,a0,f0) in zip(N,O):
            if (a0 or f0) and (a!=a0 or f!=f0): k+=1; print(repr(q),'|',a0[:2],len(f0),'->',a[:2],len(f))
        print('užklausų',len(Q),'pasikeitė',k,'nieko nerado: prieš',sum(not(x[1] or x[2]) for x in O),'dabar',sum(not(x[1] or x[2]) for x in N)); sys.exit()
    bad=0; o=g.evaluate(JS,CL)
    MIN={'linksniai':.97,'kieno':.99}
    for k,(x,n,no) in o.items():
        ok=x>=n*MIN.get(k,1); bad+=not ok; print('' if ok else 'BLOGAI',k,x,'iš',n,no[:8])
    N=g.evaluate("__x('S.data.rounds_played')"); T=g.evaluate("r=>{const x=__x('S.data').rounds.find(z=>+z.round===r);return ['dovydas','vakaris'].map(t=>[__x('team')(t),__x('n')(x.scores[t])])}",5)
    C=lambda i:g.evaluate("i=>__x('team')(i)",i); cap=g.evaluate("()=>__x('lineupOf')('titas',5).find(z=>z.slot==='C').name")
    # užklausa: [ko laukiama pradžioje], ko neturi būti niekur; „f“ = tarp paprastų rezultatų
    for q,w,no in [('Vakario 5 turo taškai',f'{T[1][0]}, 5 turas: {T[1][1]}',0),('Dovydo 5 turo taškai',f'{T[0][0]}, 5 turas: {T[0][1]}',0),('Dovydo rekordas',T[0][0]+' geriausias turas',0),('turo rekordas','Turo rekordas',0),(f'kas laimėjo {N} turą',f'{N} turą laimėjo',0),
        ('Luko Lekavičiaus rekordas','Lukas Lekavi',C('lukas')),('Val Sabak kapitonas','Siūlomas kapitonas',0),('Luko rekordas',C('lukas')+' geriausias',0),('Tito 5 turo kapitonas',C('titas')+', 5 turo kapitonas: '+cap,0),(f'Tito {N+1} turo kapitonas','Siūlomas kapitonas',0),(f'Tito {N+1} turas',C('titas')+f', {N+1} turas: dar ne',0),('Tito 38 turas',C('titas')+', 38 turas: dar ne',0),('Tito 60 turas','60 turo nėra',0),
        ('Luko centrai',f"Centrai ({C('lukas')})",0),('Vakario centrai',f"Centrai ({C('vakaris')})",0),('Barsos centrai','Centrai (Barça)',0),('Monako gynėjai','Monaco Basket šį sezoną Eurolygoje nežaidžia',0),('kieno Williams','N. Williams-Goss','Willis'),
        ('Stambulo centrai','Centrai (Fenerbahçe, Anadolu Efes, Beşiktaş)',0),('Belgrado gynėjai','Gynėjai (Partizan Mozzart, Crvena zvezda)',0),('Atėnų puolėjai','Puolėjai (Panathinaikos)',0),('Pirėjo centrai','Centrai (Olympiacos)',0),('Miuncheno centrai','Centrai (Bayern)',0),('Vitorijos centrai','Centrai (Baskonia)',0),('Tel Avivo centrai','Centrai (Hapoel TA, Maccabi',0),('kada žaidžia Stambulas','Fenerbahçe: ',0)]:
        a=g.evaluate(RUN,[q])[0][1]; x=w.split('(')
        ok=bool(a) and (a[0].startswith(w) or (len(x)>1 and a[0].startswith(x[0]) and sorted(x[1].strip(')').split(', '))==sorted(a[0].split('(')[1].split(')')[0].split(', ')))) or (q.startswith('kada žaidžia Stam') and len(a)==3) or (q.startswith('Tel') and 'Hapoel' in a[0] and 'Maccabi' in a[0]); ok=ok and not(no and any(no in z for z in a)); bad+=not ok; print('' if ok else 'BLOGAI',q,a[:1])
    for q in ('Luko','Lukas','Tito','Dovydui'):
        i={'L':'lukas','T':'titas','D':'dovydas'}[q[0]]; a=g.evaluate(RUN,[q])[0][2]; ok=any(z.endswith('#komanda-'+i) for z in a[:5]); bad+=not ok; print('' if ok else 'BLOGAI',q,a[:2])
    # kiekvienas meniu pavadinimas randa savo puslapį tarp 3 pirmų
    N=g.evaluate("()=>{const o=[];__x('NAV').forEach(x=>x.items.forEach(i=>{const a=__x('srFind')(i[1]),r=__x('navHref')(i[0]).slice(1);o.push([i[1],a.findIndex(e=>e.r===r)+1,a.length])}));return o}")
    no=[x for x in N if not 0<x[1]<=3]; bad+=bool(no); print('BLOGAI' if no else '','meniu pavadinimai',len(N)-len(no),'iš',len(N),no[:16])
    # vardas ir įprastas žodis: jei tikslaus atsakymo nėra, rodoma komanda ar žaidėjas
    G=dict(titas='Tito',vakaris='Vakario',dovydas='Dovydo',lukas='Luko',martynas='Martyno',tadas='Tado',aidenas='Aideno',dominykas='Dominyko',emilis='Emilio',kornelijus='Kornelijaus'); no=[]; k=0
    for z in ('mainai','komanda','sudėtis','žaidėjai','kreditai','traumos'):
        for i,(q,a,f) in zip(G,g.evaluate(RUN,[v+' '+z for v in G.values()])): k+=1; any(e.endswith(('#komanda-'+i,'~'+i)) or (i=='titas' and e.endswith('#mano')) for e in (a+f)[:3]) or no.append(q)
    bad+=bool(no); print('BLOGAI' if no else '','vadovas ir žodis',k-len(no),'iš',k,no[:8]); no=[]; k=0
    P=g.evaluate("()=>__x('allPlayers()').filter(p=>p.cur&&p.avg!=null).map(p=>[p.name.split(' ').slice(1).join(' '),'zaidejas-'+p.id])")
    for z in ('prognozė','trauma','vidurkis'):
        for x,(q,a,f) in zip(P,g.evaluate(RUN,[x[0]+' '+z for x in P])): k+=1; any(e.endswith('#'+x[1]) for e in (a+f)[:5]) or no.append(q)
    ok=len(no)<=k*.02; bad+=not ok; print('' if ok else 'BLOGAI','žaidėjas ir žodis',k-len(no),'iš',k,no[:8],[(q,(a+f)[:3]) for q,a,f in g.evaluate(RUN,no[:4])])
    # pirmas atsakymas: pagrindinis puslapis ir tikslus vardas prieš panašų
    for q,w in (('lentelė','#lentele'),('Willis statistika','#zaidejas-derek-willis')):
        _,a,f=g.evaluate(RUN,[q])[0]; ok=(a+f)[:1] and (a+f)[0].endswith(w); bad+=not ok; print('' if ok else 'BLOGAI','pirmas',q,(a+f)[:2])
    # klubo traumos = traumų sąrašas; žaidėjo rekordas = geriausios jo rungtynės, bendrapavardžiai visi; „mano ...“ niekada netuščia; turo kapitonas ir su Triple Captain
    D=json.load(open(R+'data.json')); AL=[x for v in list(D['rosters'].values())+[D['free_agents']] for x in v]; no=[]; k=0
    for c,F in CL.items():
        for q,a,f in g.evaluate(RUN,[x+' traumos' for x in F]): k+=1; w={'zaidejas-'+x['id'] for x in AL if x['club']==c and x.get('inj')}; {e.split('#')[-1] for e in a if '#zaidejas-' in e}==w or no.append((q,len(a)-1,len(w)))
    bad+=bool(no); print('BLOGAI' if no else '','klubo traumos',k-len(no),'iš',k,no[:8]); no=[]
    SN=lambda n:[z for z in n.split(' ') if z.rstrip('.').lower() not in('jr','sr','ii','iii','iv','v')][-1]; PP=[x for x in AL if x.get('avg') is not None and any(v is not None for v in x['pts'])]
    for form in ('last','full'):
        for x,(q,a,f) in zip(PP,g.evaluate(RUN,[(SN(x['name']) if form=='last' else x['full'])+' rekordas' for x in PP])):
            b0=max(v for v in x['pts'] if v is not None); e=[z for z in a if z.endswith('#zaidejas-'+x['id'])]; v=f'{b0:.2f}'; want=f'{int(abs(b0)*10+.5+1e-9)/10:.1f}'.replace('.',','); (e and want in e[0]) or no.append((q,a[:2]))
    ok=len(no)<=2*len(PP)*.02; bad+=not ok; print('' if ok else 'BLOGAI','žaidėjo rekordas',2*len(PP)-len(no),'iš',2*len(PP),no[:10])
    for q,w in (('Bacot rekordas','#zaidejas-armando-bacot'),('Armando Bacot rekordas','#zaidejas-armando-bacot'),('Bar Timor rekordas','#zaidejas-bar-timor'),('Nunn rekordas','#zaidejas-kendrick-nunn'),('Tito rekordas','-titas'),('turo rekordas','#eurolyga-kitas')):
        _,a,f=g.evaluate(RUN,[q])[0]; ok=bool(a) and a[0].endswith(w); bad+=not ok; print('' if ok else 'BLOGAI','rekordas',q,a[:2])
    for q,w in (('Armando Bacot traumos','#zaidejas-armando-bacot'),('Bar Timor traumos','#zaidejas-bar-timor'),('Barcelonos traumos','#eurolyga-traumos')):
        _,a,f=g.evaluate(RUN,[q])[0]; ok=(a+f)[:1] and (a+f)[0].endswith(w); bad+=not ok; print('' if ok else 'BLOGAI','traumos',q,(a+f)[:2])
    a=g.evaluate(RUN,['Jones rekordas'])[0][1]; w=sum(SN(x['name'])=='Jones' for x in PP); ok=len(a)==w; bad+=not ok; print('' if ok else 'BLOGAI','bendrapavardžių rekordai',len(a),'iš',w)
    no=[q for q,a,f in g.evaluate(RUN,['mano '+z for z in ('mainai','komanda','sudėtis','žaidėjai','kreditai','traumos','rekordas','kortos','prognozė','tvarkaraštis','statistika')]) if not a+f]; bad+=bool(no); print('BLOGAI' if no else '','„mano ...“ tuščių',no)
    no=[]; k=0
    for t,L in D['lineups'].items():
        for (r,l),(q,a,f) in zip(L.items(),g.evaluate(RUN,[G[t]+' '+r+' turo kapitonas' for r in L])): k+=1; c=next(x for x in l if x['slot'] in('C','T')); (a and c['name'] in a[0] and r+' turo kapitonas' in a[0]) or no.append((q,a[:1]))
    bad+=bool(no); print('BLOGAI' if no else '','turo kapitonas',k-len(no),'iš',k,no[:5])
    # apžvalgos atėjo vėliausiai, paieška jau atidaryta
    f=g.evaluate("()=>{const r=__x('S.reviews');__x('S.reviews=null;SRCH.idx=null;0');__x('srFind')('5 turo apzvalga');window.__r=r;const i=document.getElementById('srch-in');i.value='5 turo apzvalga';__x('srRender()');const a=document.querySelectorAll('.srch-it[href*=apzvalga]').length;__x('S.reviews=window.__r;revShow();0');return [a,document.querySelectorAll('.srch-it[href*=apzvalga-]').length]}")
    ok=f[0]==0 and f[1]>0; bad+=not ok; print('' if ok else 'BLOGAI','vėliau atėjusios apžvalgos',f)
    # be pasirinktos komandos „mano ...“ veda į Mano komanda (ten pasirenkama)
    me=g.evaluate("localStorage.getItem('ef-me')"); g.evaluate("()=>{localStorage.removeItem('ef-me');__x('SRCH.idx=null;0')}"); no=[(q,(a+f)[:1]) for q,a,f in g.evaluate(RUN,['mano mainai','mano kreditai','mano traumos']) if not any(e.endswith('#mano') for e in (a+f)[:2])]; g.evaluate("m=>localStorage.setItem('ef-me',m)",me); bad+=bool(no); print('BLOGAI' if no else '','„mano ...“ be komandos',no)
    print('blogų',bad); b.close()
sys.exit(bool(bad))
