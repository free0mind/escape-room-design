"""Block the complete P26 carry. Metres, underside z. Horizontal checks use
the minimum along each straight segment, not just clearances at the cue times."""
from math import dist,hypot
from shapely.geometry import LineString,box,Point
import json
from score import mm,sec,table
from plan import DEPT
from north import F,V,xy,players
D=DEPT['03']
# Only the table may support the bowl. H10, scenery, players and the off-duty actor stay clear.
# The slight extra radius is an illustrative allowance for a grip around the rim.
R=.236
hand=.030
route=[
('6010',2.050,9.390,1.240,'沿台面带向东侧'),
('6014',2.330,9.250,1.240,'两人分敲两侧，盆留在台上'),
('6240',2.330,9.250,1.240,'敲西沿，双手接住'),
('6241',1.990,9.196,1.240,'贴垫滑到台边'),
('6242',1.743,9.051,1.328,'握稳，离台'),
('6243',1.364,8.954,1.320,'盆底先过台边'),
('6244',1.065,8.740,1.307,'沿西侧转身'),
('6245',.931,8.414,1.208,'避开西北角，朝南'),
('6246',1.125,8.049,1.159,'转向南'),
('6247',1.270,7.805,1.129,'走西侧空带'),
('6251',1.270,7.024,1.131,'盆先到窗边'),
('6252',1.544,6.945,1.162,'人转向东'),
('6253',1.650,6.976,1.179,'盆向东，先过托架'),
('6254',1.852,6.976,1.229,'手肘靠腰，双臂朝下'),
('6256',2.256,6.976,1.329,'盆向东，提到胸口，勿抬肘'),
('6258',2.660,6.976,1.329,'第二串的起手，暖边擦过盆沿'),
('6300',3.064,6.976,1.329,'让后排看见白边，不等反应'),
('6302',3.500,6.980,1.229,'越过架东端才转'),
('6303',3.597,6.725,1.229,'转向南'),
('6304',3.556,6.611,1.229,'人继续往东走'),
('6305',3.517,6.711,1.229,'转身让出右端'),
('6307',3.920,6.755,1.229,'两手抱盆，往西南听'),
('6311',3.883,6.724,1.031,'先把盆落到近腰'),
('6320',3.883,6.724,1.031,'先等那一下'),
('6332',3.920,6.755,1.229,'耳朵靠近，身体不跨过窗'),
('6335',3.920,6.755,1.229,'补雷，肩轻跳'),
('6340',3.884,6.731,1.090,'把盆从脸边放下'),
('6343',3.279,6.990,1.092,'盆先朝西，避开托架'),
('6350',2.058,6.994,1.100,'双方先停，衣在右臂外侧'),
('6352',1.920,7.007,1.100,'两人隔盆相向，双手握住不同侧'),
('6353',1.920,7.007,1.100,'V 承重，F 再松手'),
('6354',1.759,7.020,1.100,'V 盆向怀里收，先不迈步'),
('6355',1.620,7.285,1.105,'向北转，右前臂朝向 F'),
('6356',1.380,7.410,1.113,'两人之间让空'),
('6357',1.380,7.410,1.113,'F 朝西取红衣'),
('6358',1.380,7.410,1.113,'V 看清西侧再走'),
('6402',1.277,7.880,1.126,'沿原路向北'),
('6407',1.273,8.506,1.180,'抬到台沿以上'),
('6408',1.273,8.635,1.317,'避让台角'),
('6411',1.270,9.007,1.335,'盆高于台沿'),
('6414',1.691,9.040,1.314,'转入台面'),
('6416',1.921,9.203,1.240,'落垫，再向里推'),
('6418',2.050,9.390,1.240,'原位，撤手')]
path=[[sec(t),x,y,z] for t,x,y,z,beat in route]
def at(t):
    for (a,*p),(b,*q) in zip(path,path[1:]):
        if a<=t<=b:return tuple(x+(y-x)*((t-a)/(b-a)) for x,y in zip(p,q))
    return tuple(path[0][1:])

def trace(d):
    size=json.loads((DEPT['04']/'inventory.json').read_text())['P26']
    assert size['size_m'][:2]==[2*R]*2 and size['origin_m']==path[0][1:]==path[-1][1:]
    for g,r in d['runs'].items():
        for k,marks in [('F',F),('V',V)]:
            for t,x,y in marks:
                if path[0][0]<=t<=path[-1][0]:
                    assert dist(xy(t,r['tracks'][k]['p']),(x,y))<.001
    table(D/'北闸端盆.csv',[['时码','X mm','Y mm','盆底 Z mm','F 距盆心 mm','V 距盆心 mm','单件 P26 / 口径 472 mm']]+[
        [mm(t),*[round(f*1000)for f in (x,y,z,dist(xy(t,F),(x,y)),dist(xy(t,V),(x,y)))],b[-1]] for (t,x,y,z),b in zip(path,route)])
    stops={k:box(*d['geom'][k]) for k in ('H10','G6','P27','P28')}
    stops['P29']=Point(3.33,9.40).buffer(.11)
    stops['R6 内界']=box(.16,5.98,4.73,9.84).boundary
    desk=box(*d['geom']['P25'])
    cuts=sorted(set(t for p in [path,F,V] for t,*_ in p if path[0][0]<=t<=path[-1][0]))
    minima={}
    def add(k,c,basis):
        if k not in minima or minima[k][0]>c:minima[k]=(c,mm(a)+'–'+mm(b),basis)
    def seg(p,q):return LineString([p,q]) if p!=q else Point(p)
    for a,b in zip(cuts,cuts[1:]):
        x,y,z=at(a);u,v,w=at(b);p=(x,y);q=(u,v)
        line=seg(p,q)
        for k,geo in stops.items():
            add(k,line.distance(geo)-R-hand,'全高投影')
        for i,m in enumerate(players):
            add('U'+str(i+1),line.distance(Point(*m))-R-hand-.23,'同站位玩家圆半径 230')
        for k,m in [('F',F),('V',V)]:
            if (k=='F' and b<=sec('6353'))or(k=='V' and a>=sec('6353')):continue
            i,j=xy(a,m);e,f=xy(b,m)
            add('对手演员 '+k,seg((x-i,y-j),(u-e,v-f)).distance(Point(0,0))-R-hand-.24,'非持盆者圆半径 240，不含伸出的手')
        if min(z,w)<1.24:
            # clip the segment at the tabletop plane
            fraction=0 if w==z else max(0,min(1,(1.24-z)/(w-z)))
            cross=(x+(u-x)*fraction,y+(v-y)*fraction)
            low=seg(p if z<1.24 else cross,q if w<1.24 else cross)
            add('P25 台前',low.distance(desk)-R-hand,'仅盆底低于 1240 的区间，台面允许接触')
    rows=[['参照','最紧区间','名义最小平距 mm','计入 236 半径和 30 手指假设后的几何余量，非安全限值']]
    for k,(c,clock,typ) in minima.items():
        rows.append([k,clock,round(c*1000),typ])
    table(D/'端盆抽查.csv',rows)
    assert all(c[0]>0 for c in minima.values()),minima
    return path
if __name__=='__main__':trace(json.loads((D/'走位点列.json').read_text()))
