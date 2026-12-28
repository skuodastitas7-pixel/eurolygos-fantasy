"""Ar patikros pagauna klaidas: data.json laikinoje kopijoje sugadinama po vieną vietą ir paleidžiama audit.py duomenys bei stale.py. Repo data.json nekeičiamas.
  python3 tools/mut_test.py   (visos klaidos turi būti pagautos, nesugadinti duomenys turi praeiti)"""
import copy, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F0 = open(ROOT + '/data.json', 'rb').read(); d0 = json.loads(F0); R = d0['rounds_played']; T = list(d0['rosters']); a, b = T[:2]; r = str(R)
z = lambda d: next(p for p in d['rosters'][a] if p['proj']['p'] > .5)
def swap(L): L[0], L[1] = L[1], L[0]
M = {'nieko': lambda d: None,
     'paskutinio turo sudėtis ištrinta': lambda d: d['lineups'][a].pop(r),
     'paskutinio turo sudėtis tuščia': lambda d: d['lineups'][a].update({r: []}),
     'žaidėjo prognozė x +5': lambda d: z(d)['proj'].update(x=z(d)['proj']['x'] + 5),
     'žaidėjo prognozė x ir rr +5': lambda d: (z(d)['proj'].update(x=z(d)['proj']['x'] + 5), z(d)['proj']['rr'].__setitem__(0, z(d)['proj']['x'])),
     'žaidėjo tikimybė 0,4': lambda d: z(d)['proj'].update(p=.4),
     'komandos prognozė +20': lambda d: d['advice'][a].update(next=d['advice'][a]['next'] + 20),
     'žaidėjas dviejose komandose': lambda d: d['rosters'][b].append(copy.deepcopy(z(d))),
     'sudėtyje 12 žaidėjų': lambda d: d['rosters'][a].pop(),
     'kapitono plane kitos komandos žaidėjas': lambda d: d['advice'][a]['cplan']['steps'][0].update(id=d['rosters'][b][0]['id']),
     'lentelės eilė': lambda d: swap(d['standings']),
     'turo nugalėtojas': lambda d: d['rounds'][-1].update(winner=min(d['rounds'][-1]['scores'], key=d['rounds'][-1]['scores'].get)),
     'žaidėjo savininkas': lambda d: z(d)['own'].__setitem__(R - 1, 'niekas'),
     'žaidėjo vieta sudėtyje': lambda d: z(d)['slot'].__setitem__(R - 1, 'X'),
     'komandos taškai +10': lambda d: d['rounds'][-1]['scores'].update({a: d['rounds'][-1]['scores'][a] + 10}),
     'žaidėjo vidurkis +1': lambda d: z(d).update(avg=z(d)['avg'] + 1),
     'klubo pergalės +1': lambda d: next(iter(d['euroleague']['clubs'].values())).update(w=99),
     'komandos vėlesnio turo prognozė +30': lambda d: d['advice'][a]['per'].__setitem__(5, d['advice'][a]['per'][5] + 30),
     'komandos sezono tempas +10': lambda d: d['advice'][a].update(season=d['advice'][a]['season'] + 10),
     'žaidėjo vėlesnio turo prognozė': lambda d: z(d)['proj']['rr'].__setitem__(7, 40),
     'žaidėjo sezono prognozė +5': lambda d: z(d)['proj'].update(season=z(d)['proj']['season'] + 5),
     'laisva korta': lambda d: d['advice'][a].update(tc_free=not d['advice'][a]['tc_free']),
     'sveiko žaidėjo tikimybė 0,9': lambda d: next(p for p in d['rosters'][a] if p['proj']['p'] == 1).update(proj=dict(next(p for p in d['rosters'][a] if p['proj']['p'] == 1)['proj'], p=.9)),
     'kortų kalendoriaus sudėtis': lambda d: d['cardplan'][a]['rows'][-1].update(v=1),
     '0 min. žaidėjo tikimybė 1': lambda d: next(p for p in d['free_agents'] if p['pts'][-1] is not None and p['min'][-1] == 0 and p['id'] not in {e.get('id') for e in d['injuries']['entries']})['proj'].update(p=1),
     'klubo tempas': lambda d: next(iter(d['euroleague']['clubs'].values()))['adv'].update(poss=1)}
for k in ('tests', 'cap', 'fa', 'cards', 'ideas', 'lu'): M[f'patikimumo lentelė {k} iš ankstesnio turo'] = lambda d, k=k: d['proj_meta'][k].update(r=R - 1)
W = tempfile.mkdtemp(prefix='mut_test'); miss = []
try:
    for f in ('tools', 'hist', 'hist.json', 'data-x.json', 'reviews.json'): os.symlink(f'{ROOT}/{f}', f'{W}/{f}')
    # ROOT skaičiuojamas iš scenarijaus vietos, todėl kopijuojami patys scenarijai
    os.remove(W + '/tools'); shutil.copytree(ROOT + '/tools', W + '/tools', ignore=shutil.ignore_patterns('node_modules', '__pycache__', 'raw', '*.md'))
    for n, f in M.items():
        d = copy.deepcopy(d0); f(d); json.dump(d, open(W + '/data.json', 'w'), ensure_ascii=False)
        A = subprocess.run([sys.executable, 'tools/audit.py', 'duomenys'], cwd=W, capture_output=True, text=True); S = subprocess.run([sys.executable, 'tools/stale.py'], cwd=W, capture_output=True, text=True); s = not S.stdout.startswith('pasenę: 0')
        hit = bool(A.returncode) or s; print(('OK ' if hit == (n != 'nieko') else 'NE ') + n, '| audit', A.returncode, '| stale', int(s), '|', (A.stdout.strip() or A.stderr[-100:])[:110])
        if hit != (n != 'nieko'): miss.append(n)
finally: shutil.rmtree(W)
assert open(ROOT + '/data.json', 'rb').read() == F0; print('klaidų', len(M) - 1, 'nepagauta', len(miss), miss); sys.exit(bool(miss))
