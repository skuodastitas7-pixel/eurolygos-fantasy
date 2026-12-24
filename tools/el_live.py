def el_update(d,res,R):
    e=d['euroleague']; n=0
    for g in e['games']:
        if g[1]==R and (g[3],g[4]) in res and g[5] is None:
            g[5],g[6]=res[(g[3],g[4])]; n+=1
    C=e['clubs']
    for (h,a),(hs,as_) in res.items():
        for c,o,home,pf,pa in ((h,a,1,hs,as_),(a,h,0,as_,hs)):
            k=C[c]
            if any(r[0]==R for r in k['results']): continue
            win=1 if pf>pa else 0
            k['results'].append([R,o,home,pf,pa]); k['m']+=1; k['w']+=win; k['l']+=1-win; k['pf']+=pf; k['pa']+=pa
            sp=k['home' if home else 'away']; sp[0]+=1; sp[1]+=win; sp[2]+=1-win; sp[3]+=pf; sp[4]+=pa
            k['streak']=(k['streak']+1 if k['streak']>0 else 1) if win else (k['streak']-1 if k['streak']<0 else -1)
            k['next']=[x for x in k['next'] if x[0]!=R]
    order=sorted(C,key=lambda c:(-C[c]['w'],-(C[c]['pf']-C[c]['pa'])))
    for i,c in enumerate(order): C[c]['pos']=i+1
    return n
