from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier
atelier.init()
from atelier import *
import rooms,cinema as c
args=sys.argv[sys.argv.index('--')+1:]
rooms.studio()
import measure
savej(TEMP/'geom.json',measure.survey())
c.lights()
for k in c.EYES:c.shot(k)
for mode in args[0]:
    c.dim(mode)
    for k in args[2:]:
        s.camera=b.data.objects['CAM-'+k+' / '+c.VIEWNAME[k]]
        jpg(TEMP/('check/'+mode+'_'+k+'.jpg'),1088,612,int(args[1]))
