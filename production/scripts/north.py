"""R6: can the eighth gesture be seen? Check actor and observer marks through the relay.
This checks planar centres only. The focus is the real operating sequence near the sleeve.
"""
from itertools import combinations
from math import dist,hypot
from shapely.geometry import box,Point,LineString
from plan import DEPT,doors,windows,props
from score import table,sec,mm
from verify_space import marks,objects,static_walls
import json
D=DEPT['03']
def path(raw):
    return [(sec(t),x,y) for t,x,y in raw]
F=path([('5920',1.31,6.82),('6000',1.27,6.95),('6006',1.27,8.60),('6010',1.995,8.617),('6211',2.01,8.617),
        ('6240',2.03,8.617),('6245',1.27,8.60),('6253',1.27,6.976),('6300',2.684,6.976),('6307',4.21,6.989),
        ('6340',4.21,6.989),('6350',2.46,6.994),('6354',2.46,6.994),('6357',2.044,6.994),('6358',2.044,6.994),('6405',1.899,6.997),('6457',1.941,6.999),
        ('6521',1.927,6.997),('6630',1.922,6.997)])
V=path([('5920',3.72,8.639),('5932',3.72,8.639),('6038',3.71,8.617),('6051',2.67,8.617),('6101',2.67,8.617),('6118',3.72,8.617),('6143',3.72,8.617),
        ('6159',2.65,8.617),('6209',2.65,8.617),('6223',3.73,8.617),('6259',3.73,8.617),('6313',1.27,8.617),
        ('6323',1.206,7.21),('6343',1.206,7.21),('6351',1.38,7.02),('6358',1.38,7.02),
        ('6402',1.277,7.49),('6411',1.27,8.617),('6418',1.919,8.617),('6426',3.72,8.617),('6630',3.72,8.617)])
# x coordinate is the costume envelope centre, not the ankle or rig root.
L=path([('6140',-.65,5.),('6156',1.91,5.),('6200',2.431,5.0),('6220',2.431,5.),('6236',2.96,5.),
        ('6413',2.96,5.),('6422',1.30,5.),('6433',-.65,5.)])
M=path([('6030',15.53,5.),('6115',3.83,5.),('6222',3.83,5.),('6235',5.93,5.),('6315',15.53,5.)])
st=sec('5920');end=sec('6630')
tr={'F':F,'V':V,'L':L,'M1':M}
players=[(2.125,7.56),(2.73,7.687),(3.59,7.85),(4.19,7.545),(2.305,8.065),(3.11,8.065),(4.087,8.065)]
for (n,x,y,r),(u,v) in zip(marks['R6'],players):
    tr[n]=[(st,x,y),(st+9,u,v),(end,u,v)]
def xy(t,pts):
    if t<pts[0][0] or t>pts[-1][0]:return None
    for (a,x,y),(b,u,v) in zip(pts,pts[1:]):
        if a<=t<=b:
            f=(t-a)/(b-a)
            return x+(u-x)*f,y+(v-y)*f
def occupants(t,team=7):
    live={}
    for n,p in tr.items():
        if team==4 and n in ['U2','U3','U6']:continue
        c=xy(t,p)
        if c is not None:live[n]=c
    return live
def number(v):return round(v*1000)
def radius(n):return .23 if n.startswith('U') else .24
def validate():
    inv=json.loads((DEPT['04']/'inventory.json').read_text())
    casts=[['对象','通口','名义框间 mm','较窄出口侧计入示意五金或内扇后 mm','模型装宽 mm','模型高 mm','名义口高 mm','剩余宽度合计 mm','结论，仅供现场放线']]
    for n in ['L','M1','M2']:
        for door in ['W0','E0','S6']:
            w=doors[door][2]-.104
            w1=w-(.106 if door!='S6' else .056)
            hold=inv[n]['size_m']
            casts.append([n,door,number(w),number(w1),number(hold[0]),number(hold[2]),2840,number(w1-hold[0]),'S6 不排装具穿行' if door=='S6' else '实测摆幅、实装、五金、支座与工作照明'])
            if door in ['W0','E0']:assert w1>hold[0]+.10
    table(D/'装具与廊端.csv',casts)
    # H10 is a stationary shelf with projecting soft parts. Use its whole envelope as a keep-out.
    r6={n:q for n,q in objects.items() if props[n]['room']=='R6'}
    r6['H10']=box(1.86,6.345,2.739,6.621)
    r6['P27']=box(.175,6.215,.645,7.545)
    r6['G6']=box(1.76,5.88,4.30,6.292)
    r6['Desk']=box(1.34,8.96,3.96,9.79)
    r6['External']=box(.16,5.87,4.73,9.84).boundary
    times=set([st,end])
    for pts in tr.values():times.update(a for a,x,y in pts)
    times=sorted(times)
    # Exact minimum centre distance over each linear interval, including non-integer times.
    def approach(c,d):
        x,y=c;u=d[0]-x;v=d[1]-y
        t=max(0,min(1,-(u*x+v*y)/(u*u+v*v))) if u or v else 0.
        return hypot(x+t*u,y+t*v),t
    def dif(a,b):return a[0]-b[0],a[1]-b[1]
    summaries=[['人数','组别','时点或区间','检查','最小轮廓余距 mm','后续现场复核']]
    cases=[['名义秒','人员','X mm','Y mm','基准']]
    for n,p in tr.items():
        for a,x,y in p:cases.append([mm(a),n,number(x),number(y),'外轮廓中心' if n in ('L','M1') else '俯视站位'])
    table(D/'北闸走位.csv',[cases[0]]+sorted(cases[1:]))
    for team in (4,7):
        lows={}
        def add(typ,dt,m,a):
            if typ not in lows or lows[typ][0]>m:lows[typ]=(m,dt,a)
        for a,b in zip(times,times[1:]):
            p=occupants(a,team);q=occupants(b,team)
            people=sorted(set(p)&set(q))
            for i,j in combinations(people,2):
                x,y=[v in ('L','M1') for v in (i,j)]
                d,t=approach(dif(p[i],p[j]),dif(q[i],q[j]))
                if x!=y:continue # separated by set wall
                if x:
                    r=sum(hypot(*inv[n]['size_m'][:2])/2 for n in (i,j));typ='K 装具外接圆'
                else:
                    r=radius(i)+radius(j)
                    typ='玩家之间' if i[0]==j[0]=='U' else '父女换手' if i=='F' and j=='V' else '人物与玩家'
                add(typ,mm(a+t*(b-a)),d-r,i+' / '+j)
            for i in people:
                if i in ('L','M1'):continue
                track=LineString([p[i],q[i]]) if p[i]!=q[i] else Point(*p[i])
                for key,obj in r6.items():
                    gap=track.distance(obj)-radius(i)
                    if i=='F' and key=='H10':add('姐姐与托架',mm(a)+'–'+mm(b),gap,i+' / '+key)
                    add('玩家与布景' if i.startswith('U') else '父女与布景',mm(a)+'–'+mm(b),gap,i+' / '+key)
        for typ,(gap,t,mark) in lows.items():
            print(team,typ,round(gap*1000),mark,t)
            assert gap>.035,(gap,mark,t)
            summaries.append([team,typ,t,mark,number(gap),'仅平面插值。衣摆、伸手、转身、错位及人员反应需原尺寸实排'])
    table(D/'北闸走位抽查.csv',summaries)
    return summaries
if __name__=='__main__':validate()
def sheet(cv):
    from sheets import Plot,dxfdoc,ink,petrol,rust,sea,muted,white,bg,faint,gold
    tests=validate();a=Plot(cv,dxfdoc(),x=56,y=47,k=25)
    a.head('A10','北闸走位与袖口接力','R6   /   FOUR MOMENTS')
    for j,(ts,title) in enumerate([('5929','向东错开，留下西侧'),('6210','把追声的铝罐引向东'),('6326','姐姐贴盆，父亲西接'),('6447','门内只出现一只手')]):
        x=(j%2)*7.81;y=(1-j//2)*6.49
        # +X east and +Y north as on A01, but each plate has its own local offset.
        def pt(l,f):return x+l,y+f-4.25
        def line(l,f,u,v,ly='SECTION',c=None,lw=None):a.L(*pt(l,f),*pt(u,v),ly,c,lw)
        def box(l,f,w,h,ly='SET',clr=bg):a.B(*pt(l,f),w,h,ly,clr)
        def note(l,f,value,h=.128,ly='ID',c=None):a.T(*pt(l,f),value,ly,h,c=c)
        def block(n,time):return occupants(sec(time))[n]
        def path1(ps,ly='A_LINE'):a.path([pt(l,v) for l,v in ps],ly)
        box(0,4.27,4.8,1.46,'DIMS',sea)
        box(0,5.87,4.8,3.97,'DIMS',bg)
        for f,v in ((5.73,7.9),(9.14,10)):box(0,f,.16,v-f,'WALL',ink)
        box(0,9.84,4.8,.16,'WALL',ink)
        box(.16,5.73,.43,.14,'WALL',ink);box(4.30,5.73,.5,.14,'WALL',ink)
        box(4.73,5.87,.14,.91,'WALL',ink);box(4.73,8.0,.14,2.00,'WALL',ink)
        box(.59,5.735,1.14,.13,'DOOR',white)
        note(1.16,5.80,'S6',.119)
        for yy,w in [(8.52,1.136),(5.,1.356)]:
            line(.06,yy+w/2,.06-w,yy+w/2,'DOOR',petrol,.5)
        note(-.65,8.55,'E6',.18,'EGRESS')
        note(-.65,5.,'W0',.18,'EGRESS')
        for n in ['P25','P27','P28','G6']:
            info=props[n];u,v=info['x'],info['y'];w,h=info['dx'],info['dy']
            if n=='P27':u=.402;w=.485
            box(u-w/2,v-h/2,w,h,'MACHINE' if n=='G6' else 'SET','#f0d7c9' if n=='G6' else faint)
            note(u,v,n,.126)
        for n in (['P29'] if j==2 else ['P26','P29']):
            u=props[n]['x'];a.C(*pt(u,9.37),.18,'SET',white)
            note(u,9.37,n,.095)
        box(1.86,6.345,.879,.276,'CAST','#efe4c8')
        note(2.30,6.488,'H10',.14,'CAST')
        if j==0:path1([(1.31,7.21),(1.27,8.53),(1.83,8.60)],'CAST')
        if j==1:
            path1([(2.58,8.44),(3.76,8.44)],'B_LINE')
            path1([(4.53,4.83),(5.25,4.83)],'B_LINE')
        if j==2:
            path1([(1.996,8.617),(1.27,8.617),(1.27,6.976),(3.963,6.984)],'CAST')
            path1([(3.68,8.382),(1.49,8.385),(1.49,7.16)],'B_LINE')
        if j==3:
            path1([(2.96,5.),(.20,5.)])
            path1([(1.38,7.1),(1.27,8.617),(3.35,8.617)],'B_LINE')
            a.C(*pt(2.43,6.491),.168,'CAST',None,rust)
        people=occupants(sec(ts))
        for key,(u,v) in people.items():
            if key=='M1' and u>4.8:continue
            if key=='L' and u<0:continue
            person=key.startswith('U');c=petrol if person else rust if key=='V' else gold if key=='F' else ink
            r=radius(key) if key not in ('L','M1') else (.548 if key=='L' else .39)
            a.C(*pt(u,v),r,'ROUTE' if person else 'CAST',c,c)
            note(u,v,key[1:] if person else key,.134,'ID',white)
        if j in [0,3]:note(3.8,4.68,'K / CLEAR',.137,'ID',muted)
        if j==2:a.C(*pt(3.89,6.69),.22,'DIMS',white,gold);note(3.89,6.69,'P26',.117)
        a.T(x-1.25,y+6.038,mm(sec(ts))+'     '+title,h=.194,code='R6  '+mm(sec(ts)),align='l')
        a.txt(*a.to(x+5.32,y+3.23),['01','02','03','04'][j],6.3,muted,'MB','c')
    a.side([('01   先挪人，再动手',['沿用 A07 的队形。59:20 由阿妮娅让观众面向南窗，往东小步错开。左右按面向窗的玩家视角相反，排练口令用红衣引导。4 人只留 1、4、5、7。','父女先在台边交衣。62:40 姐姐捧干盆沿西侧到窗前，经过 H10 时盆朝行进方向，过架再转向窗。父亲随后从台后绕西侧接应。']),
    ('02   一件实物，一段声桥',['63:53 递盆。63:57 取衣。V 送盆归台，F 移至 H10 以西，腕带朝东露出。人物不用背对观众倒退，玩家始终留在标记线后。','L 在 K 西撤，S6 不过装具。64:40 F 用大衣盖住袖根，留给观众手指、补线和腕带。声音从窗里走到门内。65:22 仍须另获放行。']),
    ('03   局限与减法',['图示为时刻快照，路迹有错时。按 230 / 240 半径比较中心，不含真实肩宽、提盆、衣摆和侧身。低余量详见北闸走位抽查表。','全尺寸试排若人或道具有碰触可能，取消横移，改在西端标记举盆，由掌背、视线和声像接力。勿挤队形。'])])
    a.save(D/'A10_north.dxf')
