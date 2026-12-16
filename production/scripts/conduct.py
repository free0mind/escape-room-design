"""Build a self-contained rehearsal desk from the published geometry and stage clock."""
import json,sys
from plan import BASE,DEPT
from pathlib import Path
D=DEPT['02']
def load(p):return json.loads(p.read_text())
def make():
    score=load(D/'show.json');xy=load(DEPT['03']/'走位点列.json')
    data={k:xy[k] for k in ['runs','geom','rooms','walls','leaves','windows','touches','basin']}
    score.pop('lighting');score.pop('manual_portals');score.pop('review_windows',None)
    marks=[]
    for e in (BASE/'production/design/pickups.txt').read_text().splitlines():
        if e.startswith('#') or not e:continue
        c,t,hint,test=e.split('|')
        a=int(t[:2])*60+float(t[2:])
        cue=next(r for r in score['cues'] if r['id']==c)
        assert cue['from_s']<=a<cue['to_s'] and (not marks or a>marks[-1][0]),e
        marks.append([a,c,hint,test])
    cues=score['cues']
    for r in cues:
        for k in ['media','rehearsal']:r.pop(k,None)
    store=dict(score=score,xy=data,points=marks)
    html=(BASE/'production/design/conduct.html').read_text()
    assert html.count('__STORE__')==1
    html=html.replace('__STORE__',json.dumps(store,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    (D/'全场联排.html').write_text(html)
    print('Desk',len(marks),'rehearsal marks',len(cues),'events',len(html))
if __name__=='__main__':make()
