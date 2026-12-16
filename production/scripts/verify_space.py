from plan import *
from shapely.geometry import box,LineString,Point
from itertools import combinations
from score import table,dump
import math
D=DEPT['03']
# Body envelope is an alignment aid; no safety calculation is inferred.
def zs(r,pts):
    return [(r+str(i+1),x,y,.23) for i,(x,y) in enumerate(pts)]
marks={
'R1':zs('U',[(1.70,2.34),(2.45,2.4),(3.18,2.435),(3.93,2.415),(1.75,1.75),(2.65,1.78),(3.63,1.775)])+[('P',1.50,2.87,.245),('V',3.0,4.76,.25)],
'R2':zs('U',[(x,.994) for x in (5.217,5.74,6.263,6.877,7.4,7.923,8.52)])+[('P',5.67,3.2,.25),('F',9.15,3.09,.25)],
'R3':zs('U',[(11.58,2.55),(12.24,2.55),(12.93,2.55),(11.23,1.95),(11.90,1.94),(12.62,1.96),(13.32,1.93)])+[('P',10.92,3.13,.243),('F',13.80,3.17,.24)],
'R4':zs('U',[(11.37,7.51),(12.12,7.51),(11.77,8.06),(12.785,8.042)])+[('F',12.406,6.974,.24),('V',10.81,7.24,.24)],
'R5':zs('U',[(x,9.006) for x in (5.217,5.74,6.263,6.877,7.4,7.923,8.52)])+[('P',6.10,6.63,.25),('F',9.56,6.66,.25),('V',5.27,7.32,.25)],
'R6':zs('U',[(1.78,7.49),(2.42,7.49),(3.06,7.49),(3.70,7.49),(2.05,8.09),(2.73,8.09),(3.4,8.09)])+[('F',3.92,6.84,.235),('V',1.14,7.01,.24)]
}
# Position during grid observation after disembarkation.
marks5=zs('U',[(6.85,7.46),(7.57,7.47),(8.31,7.46),(8.93,7.52),(6.985,8.04),(7.86,8.04),(8.776,8.04)])+[('F',6.73,6.88,.23),('V',9.23,6.98,.23),('P',8.11,5.02,.25)]
objects={n:box(p['x']-p['dx']/2,p['y']-p['dy']/2,p['x']+p['dx']/2,p['y']+p['dy']/2) for n,p in props.items() if p['z']<=.17}
static_walls=[box(x if y==v else x-th/2,y-th/2 if y==v else y,u if y==v else u+th/2,v+th/2 if y==v else v) for _,x,y,u,v,th in walls]
static_walls+=[box(x-w/2,y-.074,x+w/2,y+.074) for x,y,w,_ in windows.values()]
routes={
'E1':[(1.69,1.65),(1.13,1.11),(1.02,.16),(1.02,-.31)],
'E2':[(7.0,2.10),(9.39,2.10),(9.43,-.31)],
'E3':[(12.41,2.37),(13.95,1.76),(14.56,1.36),(15.30,1.36)],
'E4':[(12.34,7.93),(13.84,8.16),(14.56,8.64),(15.42,8.64)],
'E5':[(6.3,7.91),(9.40,7.91),(9.43,10.31)],
'E6':[(3.81,7.51),(1.21,8.12),(.7,8.52),(-.3,8.52)],
'K':[(0,5),(15,5)],
'D12/D23':[(2.6,2.65),(12.4,2.65)],
'D45/D56':[(12.03,7.88),(10.92,7.39),(3.05,7.39)],
'B':[(13.93,2.46),(13.96,3.65),(14.06,4.2),(14.06,5.8),(13.97,7.51),(12.52,7.99)],
'A':[(13.93,2.46),(13.96,3.65),(14.06,4.2),(14.06,5),(5.64,5),(5.64,7.54)]}
def verify():
    stats=[]
    for (m,p),(n,q) in combinations(objects.items(),2):
        assert p.intersection(q).area<.00001,(m,n,p.intersection(q).area)
    for n,shape in objects.items():
        assert not any(shape.intersection(w).area>.00001 for w in static_walls),n
    for r,people in {**marks,'R5bis':marks5}.items():
        for a,b in combinations(people,2):
            assert math.dist(a[1:3],b[1:3])>=a[3]+b[3],(a,b)
        for name,x,y,rad in people:
            for n,p in objects.items():
                if name.startswith('U') and r in ('R2','R5') and n[0]=='T':continue
                assert Point(x,y).distance(p)>=rad,(r,name,n,round(Point(x,y).distance(p),3))
            assert all(Point(x,y).distance(w)>rad for w in static_walls),(r,name)
    for n,pts in routes.items():
        line=LineString(pts);d=min(line.distance(q) for q in static_walls+list(objects.values()))
        assert d>.305,(n,d)
        stats.append([n,round(line.length,3),round(d*1000),'; '.join('%g/%g'%pt for pt in pts)])
    table(D/'通行抽查.csv',[['线路','抽查段长 m','至最近静态包络距离 mm','路径采样点 x/y m']]+stats)
    table(D/'排位坐标.csv',[['房间','角色或玩家','中心 X mm','中心 Y mm','示意半径 mm']]+[[k,n,round(x*1e3),round(y*1e3),round(r*1e3)]for k,items in {**marks,'R5bis':marks5}.items() for n,x,y,r in items])
    return stats
if __name__=='__main__':print(verify())
