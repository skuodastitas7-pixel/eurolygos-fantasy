"""BN vidurkių patikra. python3 tools/avg_check.py <failas>  failas: [{firstName middleName lastName a}] arba [[id, first, middle, last, a]] (šviežia BN užklausa). Turi rodyti 0."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from live import matcher
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = json.load(open(ROOT + '/data.json')); f, allp = matcher(d); bad = []; n = 0
for r in json.load(open(sys.argv[1])):
    if isinstance(r, list): r = dict(firstName=r[1], middleName=r[2], lastName=r[3], a=r[4])
    p = f(r); v = [x for x in p['pts'] if x is not None] if p else []
    g = (d.get('live') or {}).get('pl', {}).get(p['id']) if p else None; v += [g[0]] if g and g[0] is not None else []   # vykstančio turo FPTS: BN vidurkis jau su jais
    if not p or r.get('a') is None or not v: continue
    n += 1; own = sum(v) / len(v)
    w = v + list((p.get('ppd') or {}).values()); alt = sum(w) / len(w)   # BN vidurkis gali būti ir su skirtais perkeltų rungtynių taškais
    if min(abs(own - r['a']), abs(alt - r['a'])) > .011 or abs(p['avg'] - own) > .011: bad.append((p['id'], 'svetainė', p['avg'], 'BN', r['a'], 'pagal turus', round(own, 2)))
print('patikrinta', n, 'neatitikimų', len(bad)); [print('  ', b) for b in bad]
