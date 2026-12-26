import json,sys,unicodedata
sys.path.insert(0,'/home/claude/eurolygos-fantasy/tools')
from lineup import opt
D='/home/claude/eurolygos-fantasy/'
raw=json.load(open('/home/claude/fix/r19_final.json')); A=json.load(open('/tmp/fin19a.json'))
d=json.load(open(D+'data.json')); dx=json.load(open(D+'data-x.json'))
R=19; LU=A['LU']; score=A['score']
import re
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('.','').replace("'",'').replace('-',' ').replace(',',' ').strip()
    return re.sub(r'\s+(jr|ii|iii|iv)$','',re.sub(r'\s+',' ',s))
allp=[p for t in d['rosters'] for p in d['rosters'][t]]+d['free_agents']
P={p['id']:p for p in allp}
byfull={norm(p['full']):p for p in allp}
def site_of(first,middle,last):
    for nm in (' '.join(x for x in [first,middle,last] if x), first+' '+last):
        if norm(nm) in byfull: return byfull[norm(nm)]
    ln=norm(last); c=[p for p in allp if norm(p['full']).endswith(' '+ln) and norm(p['full'])[0]==norm(first)[0]]
    return c[0] if len(c)==1 else None
BN={}
for r in raw['pl']:
    sp=site_of(r['firstName'],r['middleName'],r['lastName'])
    if sp: BN[sp['id']]=r
print('bn matched',len(BN),'of',len(raw['pl']), 'site players',len(allp))
# box
BXC={'HAPOEL IBI TEL AVIV':'HTA','ARMANI OLIMPIA MILAN':'EA7','ANADOLU EFES ISTANBUL':'EFS','VALENCIA BASKET':'VAL','FC BAYERN MUNICH':'BAY','PARIS BASKETBALL':'PBB','FENERBAHCE TARFIN ISTANBUL':'FEN','CRVENA ZVEZDA MERIDIANBET BELGRADE':'CZV','REAL MADRID':'RMB','FC BARCELONA':'BAR','BESIKTAS FUZUL ISTANBUL':'BJK','PANATHINAIKOS AKTOR ATHENS':'PAO','ZALGIRIS KAUNAS':'ŽAL','DUBAI BASKETBALL':'DUB','KOSNER BASKONIA VITORIA-GASTEIZ':'BKN','MACCABI RAPYD TEL AVIV':'MTA','VIRTUS BOLOGNA':'VIRT','PARTIZAN MOZZART BET BELGRADE':'PAR','OLYMPIACOS PIRAEUS':'OLY','LDLC ASVEL VILLEURBANNE':'ASV'}
BOX={}; unbox=[]
for c,b in raw['bx'].items():
    for tm in b['teams']:
        club=BXC[tm['team']]
        for row in tm['pl']:
            nm=row[0]; last,first=[x.strip() for x in nm.split(',',1)] if ',' in nm else (nm,'')
            cand=[p for p in allp if p['club']==club and norm(p['full']).endswith(norm(last)) ]
            if len(cand)>1: cand=[p for p in cand if norm(p['full'])[0]==norm(first)[:1]]
            if len(cand)!=1:
                cand=[p for p in allp if norm(p['full'])==norm(first+' '+last)]
            if len(cand)==1: BOX[cand[0]['id']]=(c,club,row)
            else: unbox.append((nm,club))
print('box matched',len(BOX),'unmatched',unbox)
def secs(m):
    if not m or m=='DNP': return 0
    a,b=m.split(':'); return int(a)*60+int(b)
json.dump({'BN':BN,'BOX':BOX},open('/tmp/fin19b.json','w'),ensure_ascii=False)
