"""1:12 costume and glazing studies, 1:32 double blocking. Coordinates in metres."""
from plan import DEPT,windows,props,doors
from sheets import Paper,Plot,dxfdoc,ink,rust,petrol,gold,muted,white,sea,faint,bg
from elevations import projected
from reportlab.lib.colors import HexColor
from math import sin,cos,radians
from lane import cast,interp,sec,mm,inv
from verify_space import marks,marks5
D=DEPT['03']
def dim(a,x,y,t,rot=False,label=None,off=.052):
    def pos(i,j):return (j,i) if rot else (i,j)
    a.L(*pos(x,t),*pos(y,t),'DIMS')
    for p in (x,y):
        a.L(*pos(p,t-.038),*pos(p,t+.038),'DIMS')
        a.L(*pos(p-.023,t-.020),*pos(p+.023,t+.020),'DIMS',lw=.4)
    a.T(*pos((x+y)/2,t+off),label or str(round((y-x)*1000)),'DIMS',.050,rot=90 if rot else 0)
def graph(a,k,x,y,axis='front',clr=petrol):
    for _,line in projected([k],1,0,axis):
        pts=[(u+x,v+y) for u,v in line]
        a.m.add_lwpolyline([a.dp(*p) for p in pts],dxfattribs=a.att('MEDIA'))
        p=a.c.beginPath();p.moveTo(*a.to(*pts[0]))
        for pt in pts[1:]:p.lineTo(*a.to(*pt))
        a.c.setStrokeColor(HexColor(clr));a.c.setLineWidth(.28);a.c.drawPath(p)
def line(a,coords,layer='POINTS',c=rust,lw=.39,dash=None):
    for (x,y),(u,v) in zip(coords,coords[1:]):a.L(x,y,u,v,layer,c,lw,dash)
def operator(a,x,y=0,side=False,clr=rust,facing=1):
    # Centre mark of an operator 1.76 m high, with the chin free of the false shell.
    a.C(x,y+1.641,.119,'CAST',None,clr)
    def part(*q):line(a,[(x+u*facing,y+v) for u,v in q],'CAST',clr,.45,[1.5,.95])
    part((0,1.52),(0,1.44),(.018,.922))
    for d in [-1,1]:
        w=.20 if not side else .045
        part((0,1.44),(d*w,1.407),(d*(w+.026),1.113),(d*(w+.055) if not side else -.165,.98))
        part((.018,.922),(d*.10,.88),(d*.115,.464),(d*.117,.10),(d*.119-.056,.045))
    a.L(x-.138,y+1.646,x+.126,y+1.646,'POINTS',clr,.6)
def costume(cv):
    a=Plot(cv,dxfdoc(),x=22,y=78,k=1000/12)
    a.head('A11','装具轮廓与演员站姿','COSTUME    /    OPERATOR','1 : 12')
    panels=[('M1',.652,'铝罐','直立肩架','front'),('M2',1.882,'伏行体','胸前假头','side'),('L',3.104,'莉达','收臂过廊','front'),('L',4.481,'莉达','前倾借位','side')]
    for i,(k,x,cn,caption,axis) in enumerate(panels):
        a.T(x,3.315,k+'    /    '+cn,h=.078,code=k+'   '+axis.upper())
        a.T(x,3.167,caption+'    ·    '+('正面' if axis=='front' else '侧面'),'GLAZING',.050,code=axis.upper())
        if i:a.L(x-(.61 if i<3 else .67),-.36,x-(.61 if i<3 else .67),3.04,'DIMS',faint,.29)
    for t,cap in [(2.84,'2840  W0 / E0'),(2.5,'2500'),(1.646,'1646   EYE'),(0,'± 0')]:
        a.L(0,t,5.017,t,'DIMS',muted if t else ink,.18 if t else .45,[1,1] if t else [])
        if t:a.T(.02,t+.055,cap,'DIMS',.044,align='l')
    for i,(k,x,cn,caption,axis) in enumerate(panels):
        if axis=='front':
            w=inv[k]['size_m'][0]
            a.L(x-w/2,-.126,x-w/2,1.36,'DIMS',muted,.15,[.7,1.3])
            a.L(x+w/2,-.126,x+w/2,1.36,'DIMS',muted,.15,[.7,1.3])
            dim(a,x-w/2,x+w/2,-.147)
        graph(a,k,x,0,axis)
        if i in (0,1,3):operator(a,x,side=axis=='side')
    dim(a,0,2.5,.129,True);dim(a,2,2.5,1.02,True)
    dim(a,.652-.133,.652+.133,2.656,label='Ø 266')
    a.L(.52,2.516,.52,2.65,'DIMS');a.L(.785,2.516,.785,2.65,'DIMS')
    a.L(1.33,1.528,2.377,1.528,'LIGHT',lw=.49)
    a.T(1.351,1.414,'CUT','LIGHT',.05,align='l')
    a.T(1.883,2.278,'M2   /    1528','LIGHT',.054)
    line(a,[(1.756,2.19),(1.678,2.09),(1.678,1.734),(1.747,1.689)])
    a.T(1.901,2.107,'黑网藏头','CAST',.055,code='SCRIM')
    dim(a,0,1.76,2.332,True)
    dim(a,0,1.972,3.696,True)
    # width conflict in S6 is marked explicitly, never use the short port.
    for h,key in [(1.25,'W0'),(.980,'S6')]:
        x=3.104 if key=='W0' else 4.36
        t=2.27
        for p in (x-h/2,x+h/2):a.L(p,t-.087,p,t+.072,'POINTS',petrol if key=='W0' else rust,.49)
        dim(a,x-h/2,x+h/2,t,False,key+'   '+str(round(h*1000)))
        a.T(x,t-.105,'不在口内转身' if key=='W0' else '不走此口',h=.052,c=petrol if key=='W0' else rust,code='STRAIGHT' if key=='W0' else 'NO L')
    for x,t in [(.65,'M1    /    2500'),(1.883,'M2    /    1528'),(3.1,'L    /    1085'),(4.40,'L    /    W0')]:
        a.T(x,-.322,t,h=.054)
    a.side([('01   图示范围',['蓝绿为三维外形投影，铜色为假定身高 1 760 的穿戴者中心线，眼高 1 646。模型曲面有简化，尺寸采用独立库包围盒取整。穿戴者身高、肩宽、视场和抬臂包络均须试装。','M1 的圆筒壳从 2 000 到 2 500，名义直径 266，不含滚边。用铝色轻壳和铅灰布色，严禁真实铅板或封闭金属罐套头。']),
    ('02   被看见的部位',['M1 的高肩外形接软长袖，手臂松垂。从前胸暗网看路。凝结渗痕与号码固定在衣上，不滴真实液体。铝罐响声来自侧墙。','M2 低头造型只照假头和背，照明截在演员眼睛以下。演员保持站姿，做短促转向。两端眼位一旦看见真头，收窄光区或只演影子。','L 的长前臂是柔性延长件，肘部随人走。严禁在 K 窄口展臂或在对手面前挥击。']),
    ('03   试装顺序',['廊外先验呼吸、听辨、快脱和转头。空装头顶扫全程。双人照看慢走一次，再穿装定点验光。实装宽度、五金和晃幅都要计入。','W0 可用宽暂按 1 250，L 装宽 1 085。S6 框间 1 036，计入扇后约 980。莉达经西端退场。演员异样或定位不明，停演开工作灯。'])])
    a.save(D/'A11_costume.dxf')

def isolation(cv):
    # local drawing X = Y_world - 2.5. Backing veil lives in each wall, not on the lane.
    a=Plot(cv,dxfdoc(),x=24,y=57,k=1000/12)
    a.head('A12','同时开演的两间房','R3   /   V3   /   K   /   V4   /   R4','1 : 12')
    a.T(.015,3.654,'X = 11 990    /    向西看，左侧为南    /    Y = 2500 … 7500',h=.061,align='l',code='X=11990  LOOK WEST  Y 2500-7500')
    a.T(4.986,3.654,'26:24    /   V3 LIVE',h=.061,align='r',c=rust)
    a.B(0,0,1.63,3.4,'SECTION',bg,bg);a.B(3.37,0,1.63,3.4,'SECTION',bg,bg)
    a.B(1.77,0,1.46,3.4,'SECTION','#f4faf8','#f4faf8')
    a.L(0,0,5,0,'SECTION',lw=.61);a.L(0,3.4,5,3.4,'SECTION',lw=.61)
    for x in [1.63,3.23]:
        for z,h in [(0,.38),(2.8,.6)]:
            a.B(x,z,.14,h,'SECTION',muted)
    for x,s in [(1.51,1),(3.49,-1)]:
        a.B(x-.1,.03,.20,.32,'SET',faint)
        a.B(x-.1,2.71,.20,.11,'MACHINE',faint)
        a.B(x-s*.138-.006,.33,.012,2.4,'GLAZING',sea)
        a.B(x+s*.226-.006,.36,.012,2.45,'GLAZING',sea)
        # Opaque roll in its own cassette. Deployed only on the inactive face.
        x0=x+s*(.154 if s>0 else .14)
        a.C(x0,2.902,.065,'MACHINE',bg)
        z=2.62 if s>0 else .355
        a.B(x0-.008,z,.016,2.56+.342-z,'FX',ink)
        a.B(x0-.022,z,.044,.035,'MACHINE',rust)
        for pos in (x-s*.138,x0,x+s*.226):
            a.L(pos,0,pos,-.073,'DIMS')
    from louvres import leaf_height as h,depth as d,pitch
    theta=radians(85)
    for i in range(12):
        z=.48+pitch*i;t=1.51
        q=[(t+u*cos(theta)-v*sin(theta),z+u*sin(theta)+v*cos(theta)) for u,v in [(d/2,h/2),(-d/2,h/2),(-d/2,-h/2),(d/2,-h/2)]]
        line(a,q+[q[0]],'MACHINE',rust,.4);a.C(t,z,.009,'MECH',rust)
    graph(a,'M1',2.481,0,'side')
    for x,s in [(.259,1),(4.741,-1)]:
        operator(a,x,side=True,clr=muted,facing=-s)
        t=x+s*.22
        a.T(t,.17,'A' if s==1 else 'B',h=.089,c=muted)
        m=x+s*.101
        for u,v in [(2.481,2.49),(2.481,.81)] if s>0 else [(3.354,2.33),(3.354,.914)]:
            a.L(m,1.646,u,v,'LIGHT',petrol if s>0 else rust,.29,[1.8,1.1])
        if s>0:
            a.T(.676,2.968,'R3    /    A',h=.082)
            a.T(.680,2.696,'百叶开，先见袖口',h=.054,code='V3 / OPEN')
            a.T(.680,2.571,'V3   25:40 – 27:03','GLAZING',.049,code='V3   25:40-27:03')
        else:
            a.T(4.324,2.968,'R4    /    B',h=.082)
            a.T(4.324,2.696,'实遮光，病房放旧带',h=.054,code='V4 / DARK')
            a.T(4.324,2.571,'V4   28:50 – 30:24','POINTS',.049,code='V4   28:50-30:24')
    dim(a,1.77,3.23,3.175)
    dim(a,0,3.4,4.959,True)
    a.T(2.5,2.992,'K    /    仅 M1','GLAZING',.057,code='K   M1')
    a.T(2.5,2.775,'无实体井壁或背幕',h=.048,c=muted,code='CLEAR LANE')
    for x,typ,t in [(.834,1.372,'A1  /  3872'),(.834,1.51,'G3  /  4010'),(1.896,1.736,'A2  /  4236'),(3.096,3.264,'B2  /  5764'),(4.08,3.49,'G4  /  5990'),(4.08,3.628,'B1  /  6128')]:
        z=.628 if typ in (1.51,3.49) else .438
        line(a,[(x,z),(x+(typ-x)*.54,z),(typ,z+.122)],'DIMS',muted,.23)
        a.T(x+(-.186 if x<typ else .186),z,t,h=.046,c=petrol)
    a.T(.026,-.155,'Y    +',h=.048,align='l')
    a.T(1.50,-.155,'A3    Y 4164   /   UP',h=.05,c=petrol)
    a.T(3.42,-.155,'B3    Y 5850   /   DOWN',h=.05,c=rust)
    a.side([('01   六道界面',['A1、B1 为玩家侧固定透明防护界面，A2、B2 为廊侧第二道。A3、B3 各自容纳一幅遮光面。数值为从南外边线起算的 Y 中心线，单位毫米。','G3 百叶按 85° 的一个瞬间画出。G4 为不动窗。隔景、卷筒和两侧包边独立支承，检修时隔离两侧。严禁借用转动的百叶或软幕作为隔离。']),
    ('02   同步开演',['26:24，M1 在 K 面向调度室。病房 B 侧实遮，屏幕位于室内。A 侧自 27:03 收光后仍要等 M 退完。先合 A3，确认无漏光和杂音，再开 B3。','28:50 莉达才在病房一面显形。两侧均按有实体遮挡处理，互通声音只由指定声道放出。任何一面失败，取消 K 演员，两面皆遮，用预录保节奏。']),
    ('03   深化核查',['图中演员、观众及射线示意左右关系，眼位验证见视线抽查。G3 轴心离 A1 仅 138，净余量须计入弧摆、变形、支座和检修空间。','固定夹层按现场选型验证抗冲击、隔声、反射和防火。卷筒可移入两侧墙头，K 宽度不能缩减。S3 / S4 在 X 14 060，另验门缝和风道串音。'])])
    a.save(D/'A12_isolation.dxf')
def confrontation(cv):
    a=Plot(cv,dxfdoc(),x=27,y=85,k=1000/32)
    a.head('A13','回升舱的两次错位','V5    /    TWO PASSES','1 : 32')
    a.T(.01,8.65,'平面以北为上，玩家看向图纸下方。两幅图均以 R5 西南墙轴为参考。',h=.14,align='l',code='NORTH UP  /  VIEW SOUTH')
    a.T(.01,8.313,'N     ↑         4 800 ≤ X ≤ 10 200     /     4 200 ≤ Y ≤ 10 000',h=.119,align='l',c=muted,code='Y +N   /   X +E')
    for j,t in enumerate([sec('4314'),sec('4910')]):
        x0=j*6.96+.31
        def pt(x,y):return x0+(x-4.8),y-4.2+.10
        def rect(x,y,w,h,ly='WALL',fill=white):a.B(*pt(x,y),w,h,ly,fill)
        def lab(x,y,title,layer='ID',h=.126,clr=ink,**kw):a.T(*pt(x,y),title,layer,h,c=clr,**kw)
        def seg(x,y,u,v,layer='DIMS',c=muted,lw=.22,dash=None):a.L(*pt(x,y),*pt(u,v),layer,c,lw,dash)
        lab(4.8,11.752,'0%d    /    '%(j+1)+mm(t),h=.245,clr=petrol,align='l')
        lab(4.8,11.258,['挡在前面   ·   坐姿','他松开手   ·   站姿'][j],h=.175,align='l',code=['SEATED','STANDING'][j])
        lab(4.8,10.747,['L  西向退光    /    M1  东向退光','P  西向退光    /    M2  东向退光'][j],h=.13,align='l',clr=muted,code=['L   W    M1  E','P   W    M2  E'][j])
        rect(4.8,4.2,5.4,1.6,'SECTION',sea);rect(4.8,5.8,5.4,4.2,'SECTION',bg)
        for x,y,w,h in [(4.8,4.2,5.40,.07),(4.8,5.73,.24,.14),(6.24,5.73,.27,.14),(9.79,5.73,.41,.14),
                        (4.8,5.8,.07,.98),(4.8,8.0,.07,2.0),(10.13,5.8,.07,.98),(10.13,8.0,.07,2.),(4.8,9.84,4.05,.16),(10.01,9.84,.19,.16)]:
            rect(x,y,w,h,fill=ink)
        rect(6.51,5.73,3.28,.14,'GLAZING',white)
        for k in ['T2A','T2B','T2F','G5','G5A']:
            p=props[k]
            rect(p['x']-p['dx']/2,p['y']-p['dy']/2,p['dx'],p['dy'],'SET',faint)
            lab(p['x'],p['y']+(.345 if k[0]=='T' else 0),k,h=.099)
        who=sorted([(interp(t,row['p'])[0],row) for row in cast if row['bay']=='V5' and row['hit']<=t<=row['fade']])
        (w,west),(e,east)=who
        gap=e-w-west['r']-east['r']
        dim(a,*[pt(x,5.)[0] for x in (w,e)],-.24,off=.105,label=' ')
        a.T(pt((e+w)/2,0)[0],-.50,'%d  /  %d'%(round((e-w)*1000),round(gap*1000)),h=.139,c=rust)
        # Deliberately fine witness lines. Numeric dimensions are on the line below.
        for x in [w,e]:seg(x,4.984,x,3.83,'DIMS',muted,.16,[.98,.85])
        group=marks['R5'] if j==0 else [u for u in marks5 if u[0]!='P']
        for k,x,y,rad in [u for u in group if u[0] in ('U1','U4','U7')]:
            for v in (w,e):seg(x,y,v,5,'LIGHT',petrol,.166,[1.4,.84])
        for x,d in who:
            r=d['r'];a.C(*pt(x,5),r,'CAST','#fff8e4',gold)
            lab(x,5.06,d['role'],h=.162,clr=rust)
            lab(x,4.852,'%04d'%round(x*1000),h=.091,clr=muted)
            for tx in [-.062,.062]:seg(x+tx,4.35,x+tx,4.46,'DIMS',gold)
        a.path([pt(w-west['r']-.03,5.),pt(5.05,5.)],'CAST')
        if 10.17-e-east['r']>.21:a.path([pt(e+east['r']+.025,5),pt(10.156,5.)],'CAST')
        for k,x,y,r in group:
            col=petrol if k[0]=='U' else rust
            a.C(*pt(x,y),r,'CAST' if k[0]!='U' else 'ROUTE',col,col)
            lab(x,y,k.replace('U',''),h=.119,clr=white)
        lab(5.64,5.801,'S5');lab(9.43,9.85,'E5')
        lab(5.18,7.814,'D56',h=.11);lab(9.82,7.814,'D45',h=.11)
        lab(5.44,4.542,'K    /    W0',h=.097,clr=muted)
    a.T(.025,-1.036,'窗下两数   /   轮廓中心间距与收臂外接圆间距。演员按独立脚标排练。',h=.137,c=muted,align='l',code='CENTRE  /  NOMINAL CLEARANCE, ARMS IN')
    a.side([('01   她在挡',['43:14 全队仍坐在 R5。F 先看向东，观众跟看金属头盔，L 把背留给观众。M1 先退半拍，L 只在自己一侧横袖。撞击声把这两个动作连起来。','两人均不接触隔景。M1 回 E0，L 回 W0。下一次动座前等两位确认，迟到就保留井壁光和刹车声。']),
    ('02   他没有回来',['45:40 待人全部离座，队形从一字排开变成前四后三，F 和 V 分开。P 由 S5 进入 K。窗内 G5A 是指示，P 只虚握检修侧的无载道具。','49:10 P 身后先有短装轮廓，再断电台。独立替帽落入接盘，P 切光后自退。H9 垂手在夹层支撑。两人的脚标相隔 1 260，借相邻光区及假影叠合，不做真扑。']),
    ('03   实排偏差',['圆形仅代收臂包络。两段均以 K 走位表为准。R5bis 通用排位的 P 为观察参考，图右为 49:10 真实调度点。','低眼位看不见垂手时，保留空电台、压下的手臂和教授的死亡确认。禁止为了让背后的人看清而挤近或动座。'])])
    a.save(D/'A13_staging.dxf')
def pages(cv):
    for generate in (costume,isolation,confrontation):
        Paper(cv).next();generate(cv)

