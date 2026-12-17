"""Blocking in the survey datum. A movement is a path, with cumulative travel
distance mapped onto its allotted interval. Stationary holds have explicit ends.
Independent person marks, without authority over any machine or exit."""
from book import *
from clearances import assets,mesh
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
import shapely as sh
import itertools
from collections import defaultdict
def absolute(t):return sec(t)if type(t)==str else t
def xy(p):return cm(p)if type(p)==str else p
class PathMark:
    def __init__(self,k,p):
        self.k=k;self.log=[];self.at(0,p)
    def at(self,tm,p=None):
        tm=absolute(tm)
        if p is None:p=self.log[-1][1:3]
        if self.log:
            assert tm>=self.log[-1][0],(self.k,tm,self.log[-1],p)
            if self.log[-1][0]==tm:
                assert math.dist(xy(p),self.log[-1][1:])<.01,(self.k,p,self.log[-1])
                return self
        self.log.append([tm,*xy(p)])
        return self
    def go(self,t0,t1,*lst):
        self.at(t0)
        pp=[self.log[-1][1:]]+list(map(xy,lst));a=absolute(t0);b=absolute(t1)
        dist=np.array([math.dist(l,r)for l,r in zip(pp,pp[1:])]);d=sum(dist)
        if d<1e-4:return self.at(b)
        for p,f in zip(pp[1:],np.cumsum(dist)):
            self.at(round(float(a+(b-a)*f/d),3),p)
        return self
    def end(self):
        self.at(4200)
        return self
    def samples(self,time):
        r=np.array(self.log)
        return np.array([np.interp(time,r[:,0],r[:,i])for i in [1,2]]).T
    def pos(self,t):
        return tuple(np.round(self.samples(absolute(t)),3))
def xyseat(space,n):return seats[space][n-1]
# Spatial order East to West. P01-03 west circuit, P04-07 east circuit.
H={1:(2.92,1.56),2:(3.184,2.29),3:(2.32,1.56),4:(2.298,2.29),5:(1.476,1.56),6:(1.662,2.29),7:(1.042,2.29)}
E={1:(6.04,7.51),2:(6.32,6.86),3:(7.035,7.54),4:(8.109,6.773),5:(8.195,7.509),6:(8.972,6.59),7:(8.93,7.42)}
EAR=[6,7,4,5];WAR=[1,2,3];RELEASE=EAR+[3,2,1]
AIX={1:4,2:3,3:2};BIX={p:i+1 for i,p in enumerate(EAR)}
# Also test 4 seats in either side (four people may ask for west).
GROUPS={4:[1,2,4,6],5:[1,2,4,5,6],6:[1,2,3,4,5,6],7:list(range(1,8))}
HA=[(3.67,1.35),(4.29,1.16),(4.79,1.47),(5.36,2.06),'G2',(6.42,1.99)]
WE=[(6.53,3.94),(5.16,4.09),(4.73,4.5),(4.71,5.79),'G5',(5.59,6.53)]
WA=[(5.52,6.43),'G5',(4.70,5.70),(4.29,5.19),(3.75,5.01),(2.94,5.05),(1.54,5.25),'G7',(1.38,7.55)]
EB=[(8.9,6.25),'G6',(10.16,5.88),(11.36,5.68),(13.74,5.56),'G8',(13.83,7.77)]
EC=[(8.91,6.27),'G6',(10.19,5.89),(11.19,5.66),(11.96,5.52),'G9',(11.96,4.32)]
CX=[(11.91,4.37),'G9',(11.99,5.49),(11.26,5.63),(10.24,5.55),(9.6,4.95),(9.56,3.8),'G4',(9.4,2.13)]
def guest(i):
    p=PathMark('P%d'%i,H[i]);j=i-1
    # front file always clears the previous mark before a second person turns
    x,y=xyseat('X',8-i)
    p.go(397+j*4.0,411+j*4.0,*([(H[i][0]+.14,1.56)]if i%2==0 or i==7 else []),*HA,(x,1.69),(x,y))
    # stagger both waits in W, remain outside the E threshold until the reveal
    j=7-i
    # alternate short steps at the elbow. Tail is clear of G3 before the sound turns
    seq=LineString([(x,1.51),(6.53,1.90),cm('G3'),*map(xy,WE[:4])])
    lead=LineString([(6.53,1.9),cm('G3'),*map(xy,WE[:4])])
    off=[.086,.683,1.318,1.923,2.566,3.181,3.773][j]
    q=tuple(lead.interpolate(lead.length-off).coords[0])
    start=650+j*3.0
    pp=[(x,1.51),(6.53,1.90),'G3',*WE[:4]]
    subset=[v for v in pp if seq.project(Point(xy(v)))<seq.length-off-.01]
    p.go(start,678+j*1.7,*subset,q)
    pp=['G3',*WE];ss=[v for v in pp if seq.project(Point(xy(v)))>seq.length-off+.01 or v in WE[4:]]
    via=[(6.13,6.61)]if i>1 else []
    if i>3:via.extend([(7.37,6.75)])
    if i==7:via.extend([(8.36,6.92)])
    if i==5:via.extend([(7.67,7.19)])
    p.go(694+j*2.4,710+j*2.15,*ss,*via,E[i])
    if i<=3:
        j=i-1;idx=AIX[i]
        x,y=xyseat('A',idx)
        turn=[(6.11,6.75)] if i!=1 else []
        p.go(1174+j*4,1209+j*4,*turn,*WA,(x,7.48),(x,y))
        j=2-j
        via=[(x,7.53),*WA[:1:-1]]
        start=1822+j*4
    else:
        j=EAR.index(i);idx=BIX[i]
        x,y=xyseat('B',idx)
        turn=[(8.50,6.78)]if i==5 else []
        p.go(1175+j*3.8,1204+j*3.8,*turn,*EB,(x,7.81),(x,y))
        j=3-j
        via=[(x,7.81),*EB[:1:-1]]
        start=1818+j*4
    # each hold lies .81 m behind its predecessor on the returning polyline
    curve=LineString(list(map(xy,via)))
    tgt=curve.length-.81*j
    dest=curve.interpolate(tgt)
    out=[v for v in via if curve.project(Point(xy(v))) < tgt-.001]
    hold=[v for v in via if curve.project(Point(xy(v))) > tgt+.001]
    p.go(start,1868+j*1.2,*out,tuple(dest.coords[0]))
    if i<=3:
        via=[(6.16,6.68)] if i!=1 else []
        p.go(1873+j*2.0,1883+j*2.2,*hold,'G5',(5.55,6.55),*via,E[i])
    else:
        via=[(8.89,6.31)]if i!=6 else []
        if i in (5,4):via.append((8.45,6.73))
        p.go(1871+j*2.5,1881+j*2.5,*hold,'G6',*via,E[i])
    # audience turns to both V2 and V5. G6 is a stop, no crossing to R here.
    if i in (6,4):
        p.go(2306,2313,(9.00,6.08)if i==6 else (8.14,6.37)).go(2332,2342,E[i])
    j=RELEASE.index(i);x,y=xyseat('C',j+1)
    pre=[]
    if i in (5,3):pre=[(8.17,6.89)]
    if i in (1,2):pre=[(7.72,6.85)]
    # Stop short of G9, in a longitudinal line as R turns.
    line=LineString([(5.74,7.52),(7.68,6.89),*map(xy,EC[:5])])
    queue=line.interpolate(line.length-.71*j)
    via=pre+[v for v in EC[:5] if line.project(Point(xy(v)))<line.length-.71*j-.02]
    p.go(2509.45+5.4*j,2541+3.14*j,*via,tuple(queue.coords[0]))
    nxt=[v for v in EC[:5]if line.project(Point(xy(v)))>line.length-.71*j+.02]
    p.go(2619+3.3*j,2637+3.3*j,*nxt,*EC[5:],(11.87,y),(x,y))
    j=6-j;xx,yy=xyseat('X',j+1)
    p.go(3682+4.6*j,3721+4.6*j,(11.88,y),*CX,(min(xx,9.46),1.74),(xx,1.42),(xx,yy))
    # X left to right on exit. Cold open composition restored from the far side.
    h=H[7-j]
    via=[(h[0]-.1,1.56)] if 7-j in (7,6,4,2) else []
    p.go(3838+3.95*j,3860+3.95*j,(xx,1.45),(min(xx,9.391),1.777),*HA[::-1],*via,h)
    return p.end()

def geometry():
    stuff=assets()
    out={}
    for w in walls+list(gaps.values()):
        if w.get('kind','w')!='w':continue
        out[w['id']]=LineString((w['a'],w['b'])).buffer(w['t']/2,cap_style='flat')
    for i,z in stuff.items():
        if i in ROLES or i in ('H14','E17','E18','R08','B01','B25')or i.startswith('DR-') or z['bbox'][1][2]<.04 or z['bbox'][0][2]>2.1:continue
        obj=mesh(z)
        if obj.area>.001:out['P/'+i]=obj
    return out
def diagnostic(paths,detail=False,step=.25):
    obstacles=geometry()
    time=np.arange(0,4200,step);tr={k:v.samples(time)for k,v in paths.items()}
    def sf(t):return sl(int(t))+(('.%d'%round(t%1*10))if t%1 else '')
    metrics=[]
    for i,u in tr.items():
        positions=paths[i].log
        seen=set()
        pl=i.startswith('P')
        for (t,*a),(q,*b) in zip(positions,positions[1:]):
            d=math.dist(a,b)
            if d<.001:continue
            v=d/(q-t)
            if v>1.3:print('speed',i,sf(t),round(v,2))
            line=LineString([a,b])
            X,Y,P,Q=line.bounds
            for j,obj in obstacles.items():
                if i in {"N","L","V"} and t>=3198 and j in ("P/C02","P/C03","P/C08","P/C07"):continue
                if pl and j.startswith(('P/ST-','P/T')):continue
                x,y,p,h=obj.bounds
                if min(p+.3-X,P+.3-x,h+.3-Y,Q+.3-y)<0:continue
                dist=line.distance(obj)
                if dist<(.236 if pl else .205)and (j not in seen or detail):
                    print('hit',i,sf(t),j,round(dist,2),tuple(round(b,2)for b in a),tuple(round(z,2)for z in b));seen.add(j)
        speed=np.sqrt(np.sum(np.diff(u,axis=0)**2,axis=1))/step
        metrics.append([i,round(float(sum(speed)*step),1),round(float(speed.max()),3)])
    clips=[]
    for (i,u),(j,v)in itertools.combinations(tr.items(),2):
        r=np.linalg.norm(u-v,axis=1)
        limit=.472 if i[0]==j[0]=='P'else (.492 if 'P'in(i[0],j[0])else .425)
        z=np.where(r<limit)[0]
        if len(z):
            for rg in np.split(z,np.where(np.diff(z)>1)[0]+1):
                t=rg[r[rg].argmin()]
                clips.append((time[t],i,j,'%.2f'%r[t],'%d'%len(rg),'%.2f,%.2f'%tuple(u[t])))
    for t,*x in sorted(clips):print(sf(t),*x)
    print(metrics,len(clips))
    return metrics
def audience():
    return {'P%d'%i:guest(i)for i in range(1,8)}
if __name__=='__main__':diagnostic(audience())
