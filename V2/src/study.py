"""Studio contact proof for a set piece / costume. Only evaluates the V2 build."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier as a
a.init()
from atelier import *
arg=sys.argv[sys.argv.index('--')+1:]
title=arg[0]
sample=int(arg[1])if len(arg)>1 else 12
eye=(1.64,-3.45,1.5);aim=(0,0,.92);lens=47
if title=='sample':
    o=geo('M01','饰面与布置试样')
    o.box((0,.46,1.7),(4,.13,3.40),'plaster')
    o.box((0,0,-.05),(4,5,.10),'tile')
    o.box((0,0,.56),(1.86,.74,1.12),'board',.023,k=3)
    o.ell((.5,0,1.36),.24,'tin',36,22)
    o.ell((-.55,0,1.31),.19,'rust',36,22)
    o.card((0,.36,1.89),1.14,.38,'sign03')
    o.box((0,-.07,1.25),(.42,.05,.27),'paper',.01)
    o.card((0,-.096,1.25),.392,.248,'photo');o.end()
    aim=(0,.1,1.32)
elif title.startswith('ward'):
    import rooms
    rooms.study()
    eye=(13.75,6.82,1.51);aim=(11.59,8.42,1.18);lens=16
elif title.startswith('cast'):
    import people
    people.study(title)
    eye,aim,lens=people.pov(title)
else:
    import still_life as sl
    eye,aim,lens=sl.study(title)
if not title.startswith('ward'):
    light('box',(-1.5,-1.65,2.85),aim,122,(1,.78,.60),1.8)
    light('steel',(2.1,-.52,2.3),aim,82,(.54,.80,1),1.32)
    light('edge',(-.45,.95,2.85),aim,155,(.95,.88,.72),.78)
s.camera=cam('PROOF',eye,aim,lens)
jpg(TEMP/('check/'+title+'.jpg'),1350,900,sample)
print(len(s.objects),sum(len(o.data.vertices) for o in s.objects if o.type=='MESH'))
if 'close' in arg:
    for t,C in enumerate(title[4:] or 'VNLMU'):
        if C not in 'VNL':continue
        root=ROOTS[C]
        p=root.location;z=people.dims[C][0]-.154
        s.camera=cam('face-'+C,tuple(p+V((.035,-.954,z+.028))),tuple(p+V((0,0,z-.034))),59)
        jpg(TEMP/('check/face-'+C+'.jpg'),800,720,14)
