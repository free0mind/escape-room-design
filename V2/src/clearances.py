from plan import *
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
import itertools,collections
def assets():
    return json.loads((TEMP/'geom.json').read_text())
def mesh(k):return Polygon(k['low']).buffer(0)
def scan():
    a=assets()
    passage={k:LineString((d['a'],d['b'])).buffer(.068,cap_style='flat')for k,d in gaps.items()if d['kind'] in ('s','g','e')}
    bars=unary_union([LineString((d['a'],d['b'])).buffer(d['t']/2,cap_style='flat')for d in walls])
    for k,z in a.items():
        p=mesh(z)
        if not p.area:continue
        dz=','.join(s+'-'+str(round(p.intersection(q).area*10000))for s,q in passage.items()if p.intersection(q).area>.001)
        if dz:print('Door',k,z['title'],dz)
        n=p.intersection(bars).area
        if n>.01:print('Wall',k,z['title'],round(n,3))
    for (k,z),(j,r) in itertools.combinations(a.items(),2):
        if min(z['bbox'][1][2],r['bbox'][1][2])-max(z['bbox'][0][2],r['bbox'][0][2])<.035:continue
        if any(min(z['bbox'][1][i],r['bbox'][1][i])-max(z['bbox'][0][i],r['bbox'][0][i])<.012 for i in [0,1]):continue
        n=Polygon(z['footprint']).intersection(Polygon(r['footprint'])).area
        if n>.0075:print(k,j,z['title'],r['title'],round(n,3))
if __name__=='__main__':scan()
