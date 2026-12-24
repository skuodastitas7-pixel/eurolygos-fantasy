import json,glob
def get(key):
    f=glob.glob('/tmp/claude-tool-results/*/*'+key+'*')[0]
    t=json.load(open(f))[0]['text']; t=t[:t.rfind('\n\n(captured')]
    s=json.loads(t)
    if s.startswith('.'): s=s[s.index('@@')+2:]
    return json.loads(s)
