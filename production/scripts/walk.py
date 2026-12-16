"""First-person blocking. One camera for each ticket on a real XY track, 22 choices.
A compact optional WebGL viewer, for position and sight, with no control interface.
"""
from plan import DEPT,BASE,BUILD,OUT,props
import json,sys,base64,hashlib
from pathlib import Path
import numpy as np
import cv2 as cv
from motion import roll,heave
import csv
folder=BUILD/'walkmesh'
def read(f):return json.loads(f.read_text())
xy=read(DEPT['03']/'走位点列.json')
show=read(DEPT['02']/'show.json')
# Intent is a direction for the eyes, not a forced camera cut.
# One token for each cue, chronological and including both simultaneous cues.
views={
'0000':'P','0040':'F','0120':'V','0200':'P','0240':'F','0320':'V','0400':'V','0440':'G1','0520':'G1','0600':'G1','0630':'G1','0710':'P','0800':'D12',
'0900':'P','0950':'F','1030':'F','1110':'F','1150':'G2','1230':'G2','1310':'G2','1350':'P','1430':'G2','1510':'G2','1550':'F','1630':'P','1710':'D23',
'1800':'P','1900':'P','1940':'P','2020':'G3','2100':'F','2200':'S3',
'2300A':'P','2300B':'S4','2340A':'P','2340B':'V','2420A':'P','2420B':'P22','2500A':'G3','2500B':'P22','2540A':'G3','2540B':'P22',
'2620A':'G3','2620B':'F','2650A':'G3','2650B':'V','2730A':'P','2730B':'V','2810A':'P14','2810B':'G4','2850A':'P14','2850B':'F',
'2930A':'P14','2930B':'G4','3010A':'P','3010B':'G4','3050A':'P','3050B':'V','3130A':'P','3130B':'F','3210A':'P','3210B':'V','3250A':'S3','3250B':'F','3330A':'S5','3330B':'F','3430A':'D45','3430B':'D45',
'3530':'P','3610':'F','3650':'V','3730':'F','3810':'G5','3850':'V','3930':'G5','4030':'G5','4100':'G5','4140':'G5','4220':'G5','4310':'G5','4340':'G5','4420':'G5','4500':'P','4540':'P','4620':'G5','4700':'G5','4740':'G5','4820':'G5','4910':'G5','4940':'H6','5020':'F','5110':'D56',
'5200':'F','5240':'G6','5320':'V','5400':'G6','5440':'F','5520':'F','5600':'V','5640':'G6','5720':'G6','5800':'G6','5840':'F','5920':'G6','6000':'G6','6040':'G6','6120':'G6','6200':'G6','6240':'P26','6320':'P26','6400':'F','6440':'H10','6520':'G6','6550':'H10','6630':'F','6710':'V','6750':'F','6840':'E6','6920':'E6'}
assert set(views)=={q['id'][1:] for q in show['cues']}
targets={
    'G1':[3.022,4.889,1.596],'G2':[8.15,5.238,1.465],'G3':[12.06,4.944,1.713],
    'G4':[11.92,5.075,1.573],'G5':[8.11,5.,1.395],'G6':[3.066,5.,1.472],
    'P14':[12.925,.94,1.53],'P22':[13.545,9.03,1.202],'H6':[8.054,5.86,1.05],
    'H10':[2.15,6.558,1.366],'P26':[2.05,9.39,1.318]}
for k,(x,y,*_) in xy['doors'].items():targets[k]=[x,y,1.466]
assert set(views.values())-set(targets)=={'P','F','V'}
# Small images on the two CRTs and the scrim. Baked in because local movies
# cannot reliably be uploaded to a WebGL texture from a file URL.
def sheet(item):
    src=OUT/item['file'];frame=3;w,h=160,120
    n=(item['to_s']-item['from_s'])*frame
    col=20;r=(n+col-1)//col
    dst=folder/(item['key']+'-v2-'+hashlib.sha256(src.read_bytes()).hexdigest()[:16]+'.jpg')
    if not dst.exists():
        out=np.zeros((r*h,col*w,3),dtype=np.uint8);cap=cv.VideoCapture(str(src));assert cap.isOpened()
        assert cap.get(cv.CAP_PROP_FPS)==24
        for j in range(n):
            a,p=cap.read();assert a,(item,j)
            y,x=divmod(j,col);out[h*y:h*(y+1),w*x:w*(x+1)]=cv.resize(p,(w,h),interpolation=cv.INTER_AREA)
            for i in range(7):assert cap.grab()
        cap.release()
        cv.imwrite(str(dst),out,[cv.IMWRITE_JPEG_QUALITY,80])
    return [item['from_s'],item['to_s'],frame,col,r,base64.b64encode(dst.read_bytes()).decode()]
def ft(m):
    l=m['line'] or m.get('recording',{}).get('text','')
    return [m['at_s'],m['next_s'],m['action'],m['speaker'] or m.get('recording',{}).get('voice',''),l]
def publish():
    packs=read(folder/'groups.json')
    clips={m['key']:sheet(m) for m in show['media'] if m['key'] in ['P14','P22','G6V']}
    selected=['runs','walls','windows','doors','leaves','touches','basin','rooms','stages','edges','shift','shots']
    layout={k:xy[k] for k in selected}
    cues=[[q['from_s'],q['to_s'],q['id'],q['track'],q['beat'],q['player'],views[q['id'][1:]],[ft(m) for m in q['beats']]] for q in show['cues']]
    pins=[[int(a[:2])*60+float(a[2:]),q,t,n]for q,a,t,n in (v.split('|') for v in (BASE/'production/design/pickups.txt').read_text().splitlines() if v and not v.startswith('#'))]
    for num,r in layout['runs'].items():
        assert len(r['mapping'])==int(num)
        for p,m in r['mapping'].items():
            tr=r['tracks'][p]['p'];seat=[]
            for u in (.994,9.006):
                a=[t for t,x,y in tr if abs(y-u)<.0001]
                assert len(a)>=2
                seat.append([min(a),max(a)])
            m['sit']=seat
    with (DEPT['02']/'分线听排.csv').open(encoding='utf-8-sig') as f:
        audible=list(csv.reader(f))[1:]
    words={k:[[float(m[0]),float(m[1]),m[6],m[7],m[col],m[10]]for m in audible if m[col]!='—']for k,col in [('A',8),('B',9)]}
    assert [len(words[k]) for k in 'AB']==[154,159]
    stream=base64.b64encode((folder/'data.gz').read_bytes()).decode()
    obj=dict(**packs,**layout,words=words,media=clips,clock=cues,marks=pins,focus=targets,beds=show['rehearsal'],actorsText=show['roles'],roll=roll,heave=heave)
    root=BASE/'production/design'
    html=(root/'walk.html').read_text()
    for k,v in [('SHADER',(root/'walkgl.js').read_text()+'\n'+(root/'arms.js').read_text()),('SCENE',json.dumps(obj,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')),('PACK',stream)]:
        assert html.count('__'+k+'__')==1,k
        html=html.replace('__'+k+'__',v)
    t=DEPT['04']/'逐人跟场.html';t.write_text(html)
    print('Walk',len(cues),'q',len(pins),'stops',sum(map(int,layout['runs'])),'guest tracks',round(len(html)/1e6,2),'MB')
if __name__=='__main__':publish()

