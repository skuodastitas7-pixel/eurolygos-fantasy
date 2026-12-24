import itertools
def opt(players, val, bb=False, tc=False):
    """players: list of dicts with pos; val: function -> value. returns (score, cap, five, six, bench, inact)"""
    ps=sorted(players,key=lambda p:-val(p))
    best=None
    C=[p for p in ps if p['pos']=='C']; G=[p for p in ps if p['pos']=='G']; F=[p for p in ps if p['pos']=='F']
    if not C: return None
    for c in C[:3]:
        for ng in (1,2,3):
            nf=4-ng
            if len(G)<ng or len(F)<nf: continue
            five=[c]+G[:ng]+F[:nf]
            rest=[p for p in ps if p not in five]
            capv=max(val(p) for p in five)
            s=sum(val(p) for p in five)+capv*(2 if tc else 1)
            six=rest[:1]; bench=rest[1:5]; ina=rest[5:]
            s+=sum(val(p) for p in six)+sum(val(p) for p in bench)*(1 if bb else 0.5)
            if best is None or s>best[0]:
                cap=max(five,key=val)
                best=(s,cap,five,six,bench,ina)
    return best
