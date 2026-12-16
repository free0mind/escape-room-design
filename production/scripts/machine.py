"""Bundle the five real animated Blender assemblies into a standalone review page."""
from plan import DEPT,BUILD,BASE
from shots import items
import json,base64
loc=BUILD/'machine'
d=BASE/'production/design'
def compact(a):return json.dumps(a,ensure_ascii=False,separators=(',',':'))
def build():
    mesh=json.loads((loc/'manifest.json').read_text())
    states=json.loads((loc/'profile.json').read_text())
    assert len(states)==241
    from math import degrees
    from score import table
    table(DEPT['05']/'五组局部动作.csv',[['本地帧','局部秒','T1 转角°','T1 偏心销输入°','T1 左侧升程 mm','T2 升程 mm','G1 进度%','G3 片角°','G6 进度%','G6 中片位移 mm','G6 前片位移 mm']]+[[i+1]+[round(k,6) for k in [i/24,degrees(q['roll']),-degrees(q['ecc']),q['s']*1e3,q['heave']*1e3,q['sleeve']*100,degrees(q['lam']),q['phase']*100,q['phase']*385,q['phase']*770]] for i,q in enumerate(states)])
    for i,info in enumerate(mesh.values()):info['key']=i
    tab={}
    shot=items()
    for code,seq in [('T1',2),('T2',5),('G1',1),('G3',3),('G6',8)]:
        q=shot[seq-1]
        tab[code]={'id':seq,'cue':q['cue'],'title':q['title'],'tc':q['time'],'still':'../04_Blender/场景图/POV'+q['tag']+'_暗场.jpg','src':'../08_预演/'+q['video']}
    payload={'VIEWPORT':(d/'viewport.js').read_text(),'SCENE':compact(mesh),'TIMES':compact(states),'FILMS':compact(tab)}
    for st in ['geometry','poses']:payload[st.upper()]=base64.b64encode((loc/(st+'.gz')).read_bytes()).decode('ascii')
    page=(d/'machine.html').read_text()
    for k,v in payload.items():
        assert '__'+k+'__' in page
        page=page.replace('__'+k+'__',v)
    (DEPT['05']/'机关运动剖视.html').write_text(page)
    print('Review panels',len(tab),'clusters',len(mesh),'steps',len(states))
if __name__=='__main__':build()
