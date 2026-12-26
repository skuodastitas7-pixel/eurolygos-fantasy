"""Vietinės lygos rungtynės po paskutinio Eurolygos turo → d.dom = {r: kitas turas, u: data, e: {žaidėjas: minutės}}.
  python3 tools/dom.py ids            # Sofascore id sąrašas tools/dom_pull.js
  python3 tools/dom.py "817018:0,..." # įrašyti (tada redo.py)
Naudoja model3 (dom_f): po praleisto turo žaidęs vietinėje lygoje grįžta dažniau."""
import json, sys, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'data.json')
d = json.load(open(F)); S = json.load(open(os.path.join(ROOT, 'hist.json')))['site']; al = [p for v in list(d['rosters'].values()) + [d['free_agents']] for p in v]
if sys.argv[1] == 'ids': print(json.dumps([S[p['id']] for p in al if p['id'] in S]).replace(' ', '')); sys.exit()
inv = {str(S[p['id']]): p['id'] for p in al if p['id'] in S}
d['dom'] = {'r': d['rounds_played'] + 1, 'u': datetime.date.today().isoformat(), 'e': {inv[k]: int(v) for k, v in (x.split(':') for x in sys.argv[2 - 1].split(',') if x) if k in inv}}
json.dump(d, open(F, 'w'), ensure_ascii=False, separators=(',', ':')); print(d['dom'])
