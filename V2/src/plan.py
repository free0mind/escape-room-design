"""Station 12  ·  second edition. Shared survey (metres, +Y north, SW grid origin).
A line is stored once. Roles w = observation glazing, g = scenic threshold,
s = crew portal, e = perimeter interface, b = separate return prop.
"""
from pathlib import Path
import json,math,sys
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'deliverables'
TEMP=BASE.parent/'.build/v2'
TEMP.mkdir(exist_ok=True,parents=True)
D={d.name[:2]:d for d in OUT.glob('[0-9][0-9]_*') if d.is_dir()}
H=3.40
ZONES={
'H':('候车室',[(0,0),(4.32,0),(4.32,3.34),(3.32,4.34),(0,4.34)]),
'X':('升降井',[(5.88,0),(10.32,0),(10.32,3.18),(5.88,3.18)]),
'E':('值班厅',[(4.78,7.17),(5.18,6.77),(5.18,5.04),(7.14,5.04),(7.14,5.34),(9.39,5.34),(9.39,6.68),(10.5,7.36),(10.5,8.47),(4.78,8.47)]),
'A':('洗印室',[(0,5.91),(3.52,5.91),(4.78,7.17),(4.78,8.47),(2.46,8.47),(2.46,10),(0,10)]),
'B':('隔离病房',[(10.50,7.36),(11.35,6.51),(15,6.51),(15,10),(12.94,10),(12.94,8.47),(10.5,8.47)]),
'C':('放映厅',[(10.32,0),(15,0),(15,4.90),(11.31,4.90),(10.32,3.91)]),
'P':('回风暗室',[(7.14,3.18),(8.78,3.18),(8.78,5.34),(7.14,5.34)]),
'K':('窗后演区',[(2.46,8.47),(12.94,8.47),(12.94,10),(2.46,10)]),
'F':('风斗',[(4.32,0),(5.88,0),(5.88,3.18),(4.32,3.18)]),
'W':('西折廊',[(0,4.34),(3.32,4.34),(4.32,3.34),(4.32,3.18),(7.14,3.18),(7.14,5.04),(5.18,5.04),(5.18,6.77),(4.78,7.17),(3.52,5.91),(0,5.91)]),
'R':('东岔廊',[(8.78,3.18),(10.32,3.18),(10.32,3.91),(11.31,4.90),(15,4.90),(15,6.51),(11.35,6.51),(10.5,7.36),(9.39,6.68),(9.39,5.34),(8.78,5.34)])
}
NAMES={k:v[0]for k,v in ZONES.items()}
NAMES.update({'L':'衣架后','T':'幕内台','O':'外围工作通道','Y':'候场','Z':'场外','U':'过场'})
centres=dict(H=(2.0,2.1),X=(8.1,1.55),E=(7.44,6.64),A=(2.11,7.36),B=(13.09,7.55),C=(11.68,2.23),P=(7.94,4.35),K=(7.7,9.24),F=(5.11,1.48),W=(3.43,5.10),R=(11.33,5.65),L=(1.9,3.79),T=(13.98,2.45))
# aperture = ID, centre on horizontal/vertical axis, width, function, label
walls=[];gaps={};runs=[]
def line(a,b,*holes,t=.116):
    L=math.dist(a,b); dx=(b[0]-a[0])/L;dy=(b[1]-a[1])/L
    def p(l):return (round(a[0]+dx*l,6),round(a[1]+dy*l,6))
    def piece(i,j):
        if j-i>1e-5:walls.append(dict(a=p(i),b=p(j),t=t,id='W%02d'%(len(walls)+1)))
    last=0
    ix=1 if dx==0 else 0
    runs.append((a,b,t))
    for tag,k,w,fn,title in holes:
        dist=(k-a[ix])/(dy if ix else dx)
        u,v=dist-.5*w,dist+.5*w
        assert u>=last-.0001 and v<L+.0001,(tag,u,v,L)
        piece(last,u)
        gaps[tag]=dict(id=tag,a=p(u),b=p(v),center=p(dist),w=w,t=t,kind=fn,label=title,
                       sill=.52 if fn=='w' else 0,head=2.76 if fn=='w' else (2.73 if fn=='s' else 2.49))
        last=v
    piece(last,L)
def chain(*points):
    for a,b in zip(points,points[1:]):line(a,b)
line((0,0),(15,0),('D0',1.09,1.36,'e','进场与散场'),('D1',3.24,1.30,'e','候车室外口'),('D2',12.03,1.32,'e','放映厅外口'),t=.16)
line((0,0),(0,10),('S0',3.69,1.03,'s','衣库工作口'),('D3',5.12,1.30,'e','西端外口'),('D4',7.08,1.30,'e','洗印外口'),t=.16)
line((15,0),(15,10),('S3',.99,1.18,'s','幕内南口'),('S4',3.94,1.25,'s','幕内北口'),('D5',5.70,1.30,'e','东端外口'),('D6',8.76,1.34,'e','病房外口'),t=.16)
line((0,10),(15,10),('S5',3.52,1.19,'s','西翼'),('S6',7.15,1.22,'s','中翼'),('S7',11.86,1.27,'s','东翼'),t=.16)
line((4.32,0),(4.32,3.34),('G1',1.05,1.36,'g','候车室去风斗'))
chain((0,4.34),(3.32,4.34),(4.32,3.34))
line((5.88,0),(5.88,3.18),('G2',2.02,1.40,'g','井舱地表口'))
line((4.32,3.18),(10.32,3.18),('G3',6.53,1.20,'g','井舱西口'),('V0',7.96,1.48,'w','井壁观察窗'),('G4',9.55,1.36,'g','井舱东口'))
line((7.14,3.18),(7.14,5.34),('U1',4,1.14,'s','回风检修'))
line((7.14,5.34),(9.39,5.34),('V5',7.97,1.30,'w','低位回风窗'))
gaps['V5'].update(sill=.36,head=2.29)
line((8.78,3.18),(8.78,5.34),('V6',4.5,1.13,'w','岔路窥窗'))
line((5.18,5.04),(7.14,5.04))
line((5.18,5.04),(5.18,6.77),('G5',5.89,1.38,'g','值班厅西口'))
line((4.78,7.17),(5.18,6.77))
line((9.39,5.34),(9.39,6.68),('G6',6.01,1.28,'g','值班厅东口'))
line((9.39,6.68),(10.5,7.36))
line((0,5.91),(3.52,5.91),('G7',1.32,1.39,'g','洗印室'))
chain((3.52,5.91),(4.78,7.17),(4.78,8.47))
line((11.35,6.51),(15,6.51),('G8',13.97,1.37,'g','病房'))
chain((11.35,6.51),(10.5,7.36),(10.5,8.47))
line((2.46,8.47),(12.94,8.47),('V1',3.58,1.86,'w','底片百叶'),('S1',5.44,1.04,'s','值班西侧'),('V2',7.64,3.02,'w','回风大窗'),('S2',9.85,1.06,'s','值班东侧'),('V3',11.76,1.89,'w','病床后窗'))
line((2.46,8.47),(2.46,10),('S8',9.19,1.11,'s','洗印暗门'))
line((12.94,8.47),(12.94,10),('S9',9.19,1.11,'s','病房暗门'))
chain((10.32,0),(10.32,3.91),(11.31,4.90))
line((11.31,4.90),(15,4.9),('G9',12.12,1.38,'g','放映厅'),('S10',13.88,1.19,'s','幕侧窥廊'))
# fixed performance barriers. The second return cuff is at V2, never in the audience route.
line((12.94,0),(12.94,4.9),('S11',.66,1.04,'s','姐姐过幕'),('V4',2.99,3.28,'w','照相台景窗'),t=.10)
line((0,3.02),(3.52,3.02),('V7',1.85,3.06,'w','衣架橱窗'),t=.1)
line((3.52,3.02),(3.52,4.14),('S12',3.58,.94,'s','帘后暗门'),t=.10)
for key in ('V3','V4','V7'):gaps[key].update(sill=.25)
# Z is finished floor. Chair positions include 6 moving and 1 static on an independent plinth.
seats={'X':[(round(6.35+i*.578,3),.674)for i in range(7)],'C':[(10.98,round(.50+i*.555,3))for i in range(7)]}
# outside the moving group.
seats.update(A=[(x,6.71) for x in (2.10,2.63,3.16,3.69)],B=[(x,7.05)for x in (11.52,12.05,12.58,13.11)])
def mid(a,b):return tuple((v+w)/2 for v,w in zip(a,b))
def cm(k):return tuple(gaps[k]['center'])
def on(s):return round(math.atan2(s['b'][1]-s['a'][1],s['b'][0]-s['a'][0]),9)
def savej(f,d):
    Path(f).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    import shapely.geometry as g
    ps=[g.Polygon(q)for _,q in ZONES.values()]
    assert all(p.is_valid for p in ps)
    A=sum(p.area for p in ps)
    print('Area',A,' / ',{k:round(p.area,2)for k,p in zip(ZONES,ps)}, len(walls),len(gaps))
    from shapely.ops import unary_union
    assert abs(A-150)<1e-6 and abs(unary_union(ps).area-150)<1e-6
    for k,v in seats.items():
        print(k,[round(g.Point(p).distance(g.Polygon(ZONES[k][1]).boundary),2) if g.Polygon(ZONES[k][1]).contains(g.Point(p))else 'out' for p in v])
