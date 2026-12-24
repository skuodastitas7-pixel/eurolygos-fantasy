import json,sys
f='data.json';d=json.load(open(f))
P={p['id']:p for t in d['rosters'] for p in d['rosters'][t]}
deals=[
 dict(kind='trade',round=20,date='12-24 13:17',a='titas',b='aidenas',a_gives=['Clark III'],b_gives=['Dorsey'],a_pays=-200,undo=None,net_a=200,
      ids=(['jimmy-clark-iii'],['tyler-dorsey'])),
 dict(kind='trade',round=20,date='12-24 21:54',a='emilis',b='aidenas',a_gives=['Francisco','Fernando','Sedekerskis','Washington Jr.'],b_gives=['Baldwin IV','Tavares','Petrusev','Hayes'],a_pays=0,undo=None,net_a=0,
      ids=(['sylvain-francisco','bruno-fernando','tadas-sedekerskis','duane-washington-jr'],['wade-baldwin-iv','walter-tavares','filip-petrusev','killian-hayes'])),
 dict(kind='trade',round=20,date='12-24 23:58',a='titas',b='vakaris',a_gives=['Nunn','Horton-Tucker','Gach'],b_gives=['Jones','Weiler-Babb','Okeke'],a_pays=-528,undo=None,net_a=528,
      ids=(['kendrick-nunn','talen-horton-tucker','both-gach'],['chris-jones','nick-weiler-babb','chuma-okeke'])),
]
grp={'round':20,'label':'Po 19 turo','fa_date':'12-24 23:58','deals':[]}
for i,x in enumerate(deals):
    ga,gb=x.pop('ids')
    for pid in ga: P[pid]['moves'].append([20,i,x['a'],x['b']])
    for pid in gb: P[pid]['moves'].append([20,i,x['b'],x['a']])
    for pid,src,dst in [(p,x['a'],x['b']) for p in ga]+[(p,x['b'],x['a']) for p in gb]:
        r=d['rosters'][src]; pl=[p for p in r if p['id']==pid][0]; r.remove(pl); d['rosters'][dst].append(pl)
    grp['deals'].append(x)
    ts=d['transfer_stats']
    for t,net in ((x['a'],x['net_a']),(x['b'],-x['net_a'])):
        ts[t]['trades']+=1; ts[t]['trade_net']+=net; ts[t]['total']=ts[t]['trade_net']-ts[t]['fa_spent']
    d['transfer_records']['trades_count']+=1
d['transfers'].insert(0,grp)
C=d['credits']['teams']
C['titas']['tin']+=728; C['aidenas']['tout']+=200; C['vakaris']['tout']+=528
bn={'lukas':257,'titas':736,'aidenas':33,'tadas':200,'dominykas':735,'dovydas':361,'vakaris':133,'emilis':127,'martynas':270,'kornelijus':310}
for t,c in C.items():
    c['bal']=bn[t]; assert 1000-c['fa']+c['tin']-c['tout']==c['bal'],t
d['credits']['updated']='2026-12-25'
for t in d['rosters']: print(t,len(d['rosters'][t]))
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
