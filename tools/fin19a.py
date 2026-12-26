import json,sys,unicodedata,re
sys.path.insert(0,'/home/claude/eurolygos-fantasy/tools')
D='/home/claude/eurolygos-fantasy/'
raw=json.load(open('/home/claude/fix/r19_final.json'))
d=json.load(open(D+'data.json'))
R=19
t2i={m['team']:m['id'] for m in d['managers']}
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('.','').replace("'",'').strip()
allp=[p for t in d['rosters'] for p in d['rosters'][t]]+d['free_agents']
byfull={norm(p['full']):p for p in allp}
def site_of(bp):
    for nm in (' '.join(x for x in [bp['firstName'],bp['middleName'],bp['lastName']] if x), bp['firstName']+' '+bp['lastName']):
        if norm(nm) in byfull: return byfull[norm(nm)]
    ln=norm(bp['lastName']); c=[p for p in allp if norm(p['full']).endswith(' '+ln) and norm(p['full'])[0]==norm(bp['firstName'])[0]]
    return c[0] if len(c)==1 else None
# BN totals
S17={x['fantasyTeam']['title']:x['pointsTotal'] for x in raw['sc']['17']}
S18={x['fantasyTeam']['title']:x['pointsTotal'] for x in raw['sc']['18']}
WC={t2i[x['fantasyTeam']['title']]:[w['identifier'] for w in x['fantasyTeam']['wildcards'] if w['fantasyRound']==18] for x in raw['sc']['18']}
score={t2i[k]:round(S18[k]-S17[k],2) for k in S18}
tid2t={x['fantasyTeam']['id']:t2i[x['fantasyTeam']['title']] for x in raw['sc']['18']}
LU={}; bad={}
for tid,L in raw['lu'].items():
    t=tid2t[tid]; tc='triple_points_captain' in WC[t]; bb='boost_bench' in WC[t]
    rows=[]
    for x in L['players']:
        ci=x['cardIdentifier']; bp=x['player']; sp=site_of(bp)
        if ci.startswith('i'): slot='I'
        elif ci=='b-1': slot='B6'
        elif ci.startswith('b'): slot='B'
        else: slot=('T' if tc else 'C') if x['captain'] else 'S'
        pts=bp['fantasy_pts']
        mult={'T':3,'C':2,'S':1,'B6':1,'B':(1 if bb else 0.5),'I':0}[slot]
        cnt=round((pts or 0)*mult,2)
        rows.append({'name':sp['name'] if sp else bp['firstName'][0]+'. '+bp['lastName'],'slot':slot,'pts':pts,'counted':cnt,'club':bp['team']['team']['abbreviation'],'pos':sp['pos'] if sp else '?','_id':sp['id'] if sp else None})
    order={'T':0,'C':0,'S':1,'B6':2,'B':3,'I':4}
    rows.sort(key=lambda r:order[r['slot']])
    LU[t]=rows
    s=round(sum(r['counted'] for r in rows),2)
    if abs(s-score[t])>0.01: bad[t]=(s,score[t])
print('score',score); print('bad',bad); print('wc',{t:w for t,w in WC.items() if w})
print('unmatched',[r['name'] for t in LU for r in LU[t] if not r['_id']])
json.dump({'LU':LU,'score':score,'WC':WC},open('/tmp/fin19a.json','w'),ensure_ascii=False)
