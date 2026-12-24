import json,datetime
raw=json.load(open('/home/claude/fix/r19_final.json')); B=json.load(open('/tmp/fin19b.json'))
D='/home/claude/eurolygos-fantasy/'
j=json.load(open(D+'hist/g/2026.json'))
assert not any(g[3]==19 for g in j['g'])
nm2fc={v[0].upper():k for k,v in j['tm'].items()}; nm2fc['BESIKTAS FUZUL ISTANBUL']='BES'
d=json.load(open('/tmp/d19f.json'))
P={p['id']:p for t in d['rosters'] for p in d['rosters'][t]}; P.update({p['id']:p for p in d['free_agents']})
gts={(g[3],g[4]):g[2] for g in d['euroleague']['games'] if g[1]==19}
BXC={'HAPOEL IBI TEL AVIV':'HTA','ARMANI OLIMPIA MILAN':'EA7','ANADOLU EFES ISTANBUL':'EFS','VALENCIA BASKET':'VAL','FC BAYERN MUNICH':'BAY','PARIS BASKETBALL':'PBB','FENERBAHCE TARFIN ISTANBUL':'FEN','CRVENA ZVEZDA MERIDIANBET BELGRADE':'CZV','REAL MADRID':'RMB','FC BARCELONA':'BAR','BESIKTAS FUZUL ISTANBUL':'BJK','PANATHINAIKOS AKTOR ATHENS':'PAO','ZALGIRIS KAUNAS':'ŽAL','DUBAI BASKETBALL':'DUB','KOSNER BASKONIA VITORIA-GASTEIZ':'BKN','MACCABI RAPYD TEL AVIV':'MTA','VIRTUS BOLOGNA':'VIRT','PARTIZAN MOZZART BET BELGRADE':'PAR','OLYMPIACOS PIRAEUS':'OLY','LDLC ASVEL VILLEURBANNE':'ASV'}
row2site={(c,row[1].strip()):sid for sid,(c,club,row) in B['BOX'].items()}
def secs(m):
    if not m or m=='DNP': return 0
    a,b=m.split(':'); return int(a)*60+int(b)
def fpts(r,win):
    pts,orb,drb,ast,stl,blk,tov,pf=r[3],r[4],r[5],r[6],r[7],r[8],r[9],r[10]
    mis=(r[13]-r[12])+(r[15]-r[14])+(r[17]-r[16])
    v=pts+drb+1.5*orb+1.5*ast+1.5*stl+blk+r[18]-mis-0.5*r[21]-1.5*tov-(5 if pf>=5 else 0)
    k=sum(1 for x in (pts,orb+drb,ast,stl,blk) if x>=10); v+={2:10,3:30,4:100}.get(k,0)
    return v+(1.5 if win else -1.5)
miss=0; newk=0; bad=0; n=0
for c,b in sorted(raw['bx'].items(),key=lambda x:int(x[0])):
    T=b['teams']; fc=[nm2fc[t['team']] for t in T]; cl=[BXC[t['team']] for t in T]
    date=datetime.datetime.fromtimestamp(gts[(cl[0],cl[1])],datetime.UTC).strftime('%Y-%m-%d')
    rows2=[]
    for i,t in enumerate(T):
        win=t['tot']>T[1-i]['tot']; rr=[]
        for r in t['pl']:
            key=r[1].strip().lstrip('P'); s=secs(r[2]); sid=row2site.get((c,r[1].strip()))
            if sid and key not in j['site']: j['site'][key]=sid; newk+=1
            if key not in j['pl']:
                a=r[0].split(', '); j['pl'][key]=[(a[1].title()+' '+a[0].title()) if len(a)==2 else r[0].title(),'']
            bnv=P[sid]['pts'][18] if sid else None
            if sid and bnv is not None and s>0:
                n+=1
                if abs(fpts(r,win)-bnv)>0.01: bad+=1
            fp=bnv if bnv is not None else (round(fpts(r,win),2) if s>0 else 0)
            rr.append([key,s,r[3],r[12],r[13],r[14],r[15],r[16],r[17],r[5],r[4],r[6],r[7],r[9],r[8],r[21],r[10],r[18],r[11],1 if r[19] else 0,r[20],fp])
        rows2.append(rr)
    j['g'].append([int(c),date,'RS',19,fc[0],fc[1],T[0]['tot'],T[1]['tot'],[],[],rows2[0],rows2[1]])
print('games',len(j['g']),'newkeys',newk,'formula mismatch',bad,'of',n)
json.dump(j,open('/tmp/hist2026.json','w'),ensure_ascii=False,separators=(',',':'))
