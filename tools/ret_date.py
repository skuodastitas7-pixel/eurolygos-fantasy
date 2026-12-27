"""Anksčiausias grįžimo turas pagal traumos tekstą (data + trukmė) ir klubo rungtynių datas. python3 tools/ret_date.py  (tikrina stale.py)"""
import re, json, os, datetime as D
MON = {m: i + 1 for i, m in enumerate('sausio vasario kovo balandžio gegužės birželio liepos rugpjūčio rugsėjo spalio lapkričio gruodžio'.split())}
NUM = {'dvi': 2, 'du': 2, 'dviejų': 2, 'tris': 3, 'trijų': 3, 'keturias': 4, 'keturis': 4, 'penkias': 5, 'penkis': 5, 'šešias': 6, 'aštuonias': 8}
_M = '|'.join(MON)

def sched(d):
    S = {}
    for g in d['euroleague']['games']:
        for c in g[3:5]: S.setdefault(c, {})[g[1]] = D.datetime.fromtimestamp(g[2], D.timezone.utc).date()
    return S

def earliest(lt, dates, today):
    """Data, anksčiau kurios pagal tekstą žaisti negali; None, jei tekstas jos nenurodo. dates: {turas: klubo rungtynių data}, today: sąrašo data."""
    y0 = today.year - (today.month < 7); day = lambda m, n: D.date(y0 + (m < 7), m, n)   # sezonas: liepa-birželis
    if re.search(r'grįžti tikimasi \d+[–-]\d+ ture', lt): return None
    m = re.search(r'(?:iki|tikimasi) (?:(?:sezono|\d+) )?(%s)(?: ar (?:%s))?(?: (vidurio|pabaigos|pabaigoje|viduryje))?' % (_M, _M), lt)
    if m: return day(MON[m[1]], {'v': 14, 'p': 21}.get((m[2] or ' ')[0], 1))
    m = re.search(r'(?:(\d+)(?:–\d+)? |(%s) )?(savai[tč]|mėnes[įi])' % '|'.join(NUM), lt)
    if not m or 'kelis' in lt: return None
    n = int(m[1]) if m[1] else NUM.get(m[2], 1); a = re.search(r'(?<!\d)(\d\d)\.(\d\d)(?!\d)', lt); b = re.search(r'(%s) (\d+) d' % _M, lt); r = re.search(r'(\d+) ture', lt)
    if a: s = day(int(a[1]), int(a[2]))
    elif b: s = day(MON[b[1]], int(b[2]))
    elif r and int(r[1]) in dates: s = dates[int(r[1])]
    else: return None
    if m[3][0] == 's': return s + D.timedelta(7 * n)
    y, k = divmod(s.month - 1 + n, 12); return D.date(s.year + y, k + 1, min(s.day, 28))

def rows(d):
    """[id, tekstas, data, pirmas galimas turas, įrašytas back, tipas]"""
    S = sched(d); club = {p['id']: p['club'] for v in list(d['rosters'].values()) + [d['free_agents']] for p in v}; o = []; today = D.date.fromisoformat(d['injuries']['updated'][:10])
    for e in d['injuries']['entries']:
        s = S.get(club.get(e.get('id'))); lt = e.get('lt') or ''
        if not s or e.get('kind') == 'season': continue
        q = earliest(lt, s, today); x = re.search(r'iki (\d+) turo', lt)
        need = min([r for r in s if s[r] >= q] or [39]) if q else None
        if x: need = max(need or 0, int(x[1]))
        if need: o.append([e['id'], lt, str(q), need, e.get('back'), e['kind']])
    return o

if __name__ == '__main__':
    for x in rows(json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data.json')))): print('KLAIDA' if (x[4] or 0) < x[3] else 'vėliau' if x[4] > x[3] else 'gerai ', x[0], 'data', x[2], 'turas', x[3], 'įrašyta', x[4], '|', x[1])
