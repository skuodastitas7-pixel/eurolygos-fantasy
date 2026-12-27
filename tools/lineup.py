CN=((1,3,1),(2,2,1),(3,1,1),(1,2,2),(2,1,2),(1,1,3))   # G, F, C penkete: bent po vieną, centrų 1-3 (kaip svetainės luCore)
def opt(players, val, bb=False, tc=False):
    """players: list of dicts with pos; val: function -> value. returns (score, cap, five, six, bench, inact)"""
    ps=sorted(players,key=lambda p:-val(p)); best=None
    by={k:[p for p in ps if p['pos']==k] for k in 'GFC'}
    for g,f,c in CN:
        if len(by['G'])<g or len(by['F'])<f or len(by['C'])<c: continue
        five=by['G'][:g]+by['F'][:f]+by['C'][:c]
        q=set(map(id,five)); rest=[p for p in ps if id(p) not in q]; cap=max(five,key=val)
        v=sum(val(p) for p in five); s=v+val(cap)*(2 if tc else 1)
        six=rest[:1]; bench=rest[1:5]
        s+=sum(val(p) for p in six)+sum(val(p) for p in bench)*(1 if bb else 0.5)
        if best is None or s>best[0]+1e-9 or s>best[0]-1e-9 and v>bv+1e-9: best=(s,cap,five,six,bench,rest[5:]); bv=v   # lygu: stipresnis penketas (iš jo renkamas kapitonas)
    return best
