import re,json
REASON={"coach's decision":"trenerio sprendimas","undisclosed":"priežastis nenurodyta","undisclosed injury":"nenurodyta trauma","illness":"liga",
 "injury management":"krūvio valdymas dėl traumos","physical discomfort":"fizinis diskomfortas","toe injury":"kojos piršto trauma","minor rib injury":"lengva šonkaulio trauma",
 "minor knee injury":"lengva kelio trauma","calf tear":"blauzdos raumens plyšimas","hamstring muscle injury":"šlaunies užpakalinio raumens trauma","foot":"pėda",
 "knee pain":"kelio skausmas","sprained right ankle":"patemptas dešinės kojos čiurnos raištis","lower back muscle spasm":"apatinės nugaros dalies raumenų spazmas",
 "illness, tested positive for COVID-19":"liga, teigiamas COVID-19 testas","significant right-hand contusion":"stiprus dešinės rankos sumušimas","hamstring":"šlaunies užpakalinis raumuo"}
def rng(s):
    s=s.strip()
    m=re.fullmatch(r'Rounds? (\d+)-(\d+)',s)
    if m: return f'{m.group(1)}–{m.group(2)} turuose'
    m=re.fullmatch(r'Rounds? (\d+)-(\d+) and (\d+)',s)
    if m: return f'{m.group(1)}–{m.group(2)} ir {m.group(3)} turuose'
    m=re.fullmatch(r'Round (\d+)',s)
    if m: return f'{m.group(1)} ture'
    return None
def tr(c):
    m=re.fullmatch(r'DNP in (Rounds? [\d\- and]+?)( despite being included in roster)? \(([^)]+)\)(\. Currently has a groin issue|\. Suspended again)?',c)
    if m and rng(m.group(1)) and m.group(3) in REASON:
        t=f'Nežaidė {rng(m.group(1))}'+(' nors buvo paraiškoje' if m.group(2) else '')+f' ({REASON[m.group(3)]})'
        if m.group(4)=='. Currently has a groin issue': t+=', dabar turi kirkšnies problemų'
        if m.group(4)=='. Suspended again': t+=', vėl nušalintas'
        return t
    m=re.fullmatch(r'(?:Included in 12-man roster but |Traveled with the team for Round \d+ but did not play after another )?DNP in (Round \d+)(?: after (?:another )?DNP in (Rounds? [\d\-]+))?\.? ?(?:DNP in (Rounds? [\d\- and]+))? ?\(([^)]+)\)',c)
    if m and m.group(4) in REASON:
        parts=[rng(x) for x in (m.group(1),m.group(2),m.group(3)) if x]
        if all(parts):
            pre='Buvo 12 žaidėjų paraiškoje, bet ' if c.startswith('Included') else ('Su komanda keliavo, bet ' if c.startswith('Traveled') else '')
            t=(pre+'nežaidė ' if pre else 'Nežaidė ')+parts[0]+(', anksčiau nežaidė '+', '.join(parts[1:]) if len(parts)>1 else '')+f' ({REASON[m.group(4)]})'
            return t
    m=re.fullmatch(r'Traveled with the team for Round (\d+) but did not play after another DNP in Round (\d+) \(([^)]+)\)',c)
    if m: return f'Su komanda keliavo {m.group(1)} turui, bet nežaidė, nežaidė ir {m.group(2)} ture ({REASON[m.group(3)]})'
    m=re.fullmatch(r'Played (?:for )?(almost )?(\d+) minutes in Round (\d+) after DNP in Rounds (\d+)-(\d+) \(([^)]+)\)',c)
    if m: return f'{m.group(3)} ture žaidė {"beveik " if m.group(1) else ""}{m.group(2)} min. po pertraukos {m.group(4)}–{m.group(5)} turuose ({REASON[m.group(6)]})'
    m=re.fullmatch(r'Played in Round (\d+) after DNP in Rounds (\d+)-(\d+) \(([^)]+)\)',c)
    if m: return f'{m.group(1)} ture žaidė po pertraukos {m.group(2)}–{m.group(3)} turuose ({REASON[m.group(4)]})'
    if re.fullmatch(r"Out indefinitely, as he's not included in official Euro[Ll]eague roster",c): return 'Nežais neribotą laiką, nes nėra oficialioje Eurolygos paraiškoje'
    return None
