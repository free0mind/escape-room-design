"""ST12 | A2 technical review plates. Dimensional geometry in DXF, explanatory notes in PDF."""
from sheets import *
from motion import D,val,roll,heave,shut,study
from score import table
from math import pi,sin,cos,radians,sqrt
data=study()
cv=document(D/'ST12_机关与电控原理.pdf',title='十二号站 · 机关运动与电气控制原理')
def begin(no,name,sub,scale='NTS',ox=0,oy=0,k=0):
    a=Plot(cv,dxfdoc(),ox,oy,k) if k else Paper(cv)
    a.head(no,name,sub,scale,'ST12   /   MOTION & SHOW CONTROL','方案原理与预演参数   ·   未做承载、电气和人员风险验证，禁止据此加工、接线或载人')
    return a
def label(x,y,s,t=''):
    a.txt(x,y,s,5,petrol,'CB')
    if t:a.txt(432,y,t,3.6,muted,'M','r')
    a.line(x,y-3,432,y-3,petrol,.3)
def uvlabel(x,y,num,remark,tx,ty):
    a.line(x,y,tx,ty,muted,.28);a.circle(x,y,3.95,petrol,petrol)
    a.txt(x,y-1.07,num,2.94,white,'MB','c');a.txt(tx+1,ty+1.25,remark,3.8,ink,'CB')
def arrow(x,y,u,v,color=petrol,w=.59):
    a.line(x,y,u,v,color,w);t=math.atan2(v-y,u-x)
    for off in (-.47,.47):a.line(u,v,u-2.8*cos(t+off),v-2.8*sin(t+off),color,w)
def node(x,y,w,h,s,t='',col=petrol,invert=False):
    a.box(x,y,w,h,col,col if invert else white,.49)
    a.txt(x+w/2,y+h*.5+(1.15 if t else -1.4),s,4.25,white if invert else col,'CB','c')
    if t:a.txt(x+w*.5,y+.5*h-5.36,t,3.18,white if invert else ink,'CN','c')
def graph(name,sub,pts,l,u,unit,c=rust):
    label(23,148,name,sub)
    x,y,w,h=45,60,365,65
    def mapy(f):return y+(f-l)*h/(u-l)
    for j in range(11):
        a.line(x+w*j/10,y,x+w*j/10,y+h,faint,.32);a.txt(x+w*j/10,y-6.75,str(j),3.37,muted,'M','c')
    for k in (l,(u+l)/2,u):
        a.line(x,mapy(k),x+w,mapy(k),ink if k==0 else faint,.34)
        a.txt(x-3,mapy(k)-1.3,'%g'%k,3.55,muted,'M','r')
    a.txt(x-3,y+h+6,unit,3.55,muted,'M','r');a.txt(x+w+5,y-6.75,'sec',3.6,muted,'M')
    for i in range(200):
        a.line(x+w*i/200,mapy(val(pts,i/20)),x+w*(i+1)/200,mapy(val(pts,(i+1)/20)),c,.88)
    for t,v in pts:
        if t in (0,10):continue
        X=x+w*t/10;Y=mapy(v)
        a.circle(X,Y,1.31,c,white,.56)
        offset=5.6 if v>=(l+u)*.5 or Y-y<9 else -7.7
        a.txt(X,Y+offset,'%g'%v,3.38,c,'MB','c')
def dim(x,x2,y,t=None,ax=None,by=.051,clr=muted):
    a.L(x,y,x2,y,'DIMS',clr)
    for xx in (x,x2):
        a.L(xx-.013,y-.017,xx+.013,y+.017,'DIMS',clr)
        if ax is not None:a.L(xx,y,xx,ax,'DIMS',clr,lw=.13)
    a.T((x+x2)/2,y+by,t or str(round((x2-x)*1000)),'DIMS',3.4/a.k,c=clr)
def seat(base=0):
    a.B(-.784,0,1.568,.042,'WALL',ink)
    a.B(-.768,.042,1.536,.074,'SECTION',muted)
    a.B(-.789,base+.277,.789*2,.076,'MACHINE','#f4decd')
    for i in range(-1,2):
        x=i*.523
        a.B(x-.23,.49+base,.46,.765,'SET',sea)
        a.B(x-.196,.987+base,.392,.214,'SET',white)
        for z in (.74,.84,.94):a.L(x-.193,z+base,x+.193,z+base,'SET')
        a.B(x-.23,.356+base,.46,.142,'SET',white)
        for j in [-1,1]:a.B(x+j*.237-.023,.44+base,.046,.228,'SET',faint)
        a.T(x,1.09+base,str(i+2),'ID',.041)
    a.L(-.96,0,.96,0,'SECTION');a.L(0,-.09,0,1.32,'DIMS',muted,dash=[3,1])
    for j in range(20):a.L(-.93+.092*j,0,-.963+.092*j,-.029,'DIMS')
    dim(-.789,.789,1.40,'1578   /   C-C 523',1.268)
def docplate(n):
    a.save(D/(n+'.dxf'));a.next()

# Roll
a=begin('M01','T1　纵轴慢摆三联席','BANK  A / B     ·     LOCAL XZ','1 : 10',136,195,100)
label(23,358,'01   正投影　沿局部 +Y 看向椅背','Q1310  /  Q1510     ·     R2')
seat()
a.C(0,.237,.079,'MECH',white);a.C(0,.237,.048,'MECH',sea);a.C(0,.237,.012,'MECH',ink)
for j in (-1,1):
    x=j*.49;ly='MECH' if j<0 else 'GLAZING'
    a.B(x-.094,.116,.188,.114,ly,white)
    a.B(x-.018,.169,.036,.11,ly,sea)
    a.C(x,.172,.042,ly,white)
    if j<0:a.C(x+.02,.172,.01,'MECH',rust)
    a.C(x,.27,.018,ly,white)
    a.B(j*.72-.041,.116,.082,.151,'SET')
    for kk in range(5):a.L(j*.72-.046,.127+kk*.028,j*.72+.046,.127+kk*.028,'SET')
for angle in [-1.6,1.6]:
    q=radians(angle)
    def pp(x,z):return x*cos(q)+(z-.237)*sin(q),.237+(-x*sin(q)+(z-.237)*cos(q))
    for f,g in [((-.789,.277),(.789,.277)),((-.754,.353),(-.754,1.255)),((.754,.353),(.754,1.255)),((-.754,1.255),(.754,1.255))]:
        a.L(*pp(*f),*pp(*g),'MECH',rust,lw=.24,dash=[1.45,1.4])
dim(-.49,0,-.135,'490',.094,-.047);dim(0,.49,-.135,'490',.094,-.047)
a.T(0,-.286,'CL  +237   /   MAX  +/-1.60 deg','DIMS',.035)
a.txt(251,335,'偏心轮与横槽随动件',5,petrol,'CB')
a.txt(251,325,'局部原理放大，无比例。主轴沿纸面法向。',3.5,muted)
cx,cy=302,254
a.circle(cx,cy,29,ink,sea);a.circle(cx,cy,20,muted,None,.25)
a.line(cx-51,cy,cx+53,cy,muted,.24,[3,1]);a.line(cx,cy-50,cx,cy+61,muted,.24,[3,1])
ax=cx+20*cos(.75);az=cy+20*sin(.75)
a.line(cx,cy,ax,az,rust,1.5)
a.box(cx-34,az-6,72,12,ink,white);a.box(cx-31,az-3.4,66,6.8,ink,sea);a.circle(ax,az,3.25,rust,rust)
for x in [cx-32,cx+30]:a.box(x,az+6,4,21,petrol,sea)
a.box(cx-32,az+27,66,4,petrol,sea);a.circle(cx,az+29,2.6,rust,white)
a.circle(cx,cy,2.22,ink,ink)
arrow(cx+50,cy-8,cx+50,cy+20)
uvlabel(cx,az+29,'1','调心接头接托架',362,308)
uvlabel(ax,az,'2','滚轮沿横槽滑移',362,281)
uvlabel(cx-6,cy-20,'3','单一减速输出轴',362,231)
a.txt(255,203,'r = 490       e = 20       s = e sin φ = r sin θ',4.25,ink,'MB')
a.txt(255,191,'预演端点   |s| ≤ 13.68 mm      |φ| ≤ 43.16°',4,petrol,'CB')
a.txt(255,179,'右侧仅作随动阻尼与监测，不与左侧对顶。',3.8,ink)
graph('02   纵轴摆角　θ(t)','PREVIS 02    /    0–10 s',roll,-2,2,'deg')
a.side([('01   载荷去向',['座盆、背靠、扶手、脚托由一根刚性托架共带。重量经纵轴两端支座到底座及基础。侧驱只负责转矩。按最偏就座、误用、制动及疲劳核算。','主动侧低位减速轴带偏心滚轮，横槽抵消横向分量。上端留调心与微滑移，右侧随动。受力、间隙、磨耗和独立止挡须另核。']),
('02   几何复核',['图为一个座组。中轴标高 237，左右臂长 490。几何理想化销点按轴高计算。偏心半径 20 时，仅用单调工作段。销端横向漂移约 0.19。','托架端高差相对中位 ±22.03。靠背顶部还会横移约 29。须校验两组反相极限、偏座和人体外伸。每组连贯侧围、封闭裙边，间隙不可触及。']),
('03   信号与放行',['预演峰速约 2.42°/s。角度回读与独立边界分开。驻车需承载锁定及静止确认。动作异常时保护层负责停止与保持，不自动找中。','A/B 分别核验，固定席无驱动。Q1510 拟用首段 60% 幅值，须重新授权。未获准时用 G2 与声场。'])])
docplate('M01_T1_roll')
# Vertical bank
a=begin('M02','T2　垂直升沉三联席','GUIDED HEAVE     ·     LOCAL XZ','1 : 10',136,195,100)
label(23,358,'01   正投影　同一座架整体平移','Q4030  /  Q4420     ·     R5')
seat(0)
for x in (-.59,.59):
    a.B(x-.065,.116,.13,.137,'SECTION',sea);a.B(x-.038,.155,.076,.122,'GLAZING',petrol)
    a.B(x-.094,.248,.188,.029,'SECTION',ink)
a.B(-.092,.116,.184,.137,'MECH','#f4decd')
a.B(-.052,.205,.104,.072,'MACHINE',rust)
for z,i in ((.331,.789),(.407,.789),(.554,.75),(1.309,.75)):
    a.L(-i,z,i,z,'MECH',rust,lw=.3,dash=[1.66,1.5])
for x in (-.92,.92):
    arrow(*a.to(x,.28),*a.to(x,.61),rust)
    a.T(x,.69,'+54','MACHINE',.037)
dim(-.59,.59,-.136,'1180   /   GUIDE CL',.103,-.047)
a.T(0,-.27,'0   /   HOME     +54   /   CREST','DIMS',.034)
a.txt(249,335,'中央驱动　两侧导向　独立保持',5,petrol,'CB')
node(258,301,155,17,'整体托架与随动脚托','两轨承受偏载产生的倾覆力矩',petrol,True)
for x in (267,393):
    a.box(x,214,7.5,84,ink,faint);a.box(x-5,262,17.5,30,petrol,sea)
    a.box(x-7,235,21.5,13,rust,'#f8e0d1');a.circle(x+3.75,241.5,2.9,rust,rust)
    a.line(x+3.75,292,x+3.75,301,petrol,1)
for x in (317,355):
    a.line(x,223,x,272,petrol,.6)
a.box(316,219,40,38,petrol,sea)
node(307,265,58,15,'伸缩顶柱','单驱动、机械保持',rust)
a.box(327,280,18,21,rust,'#f8e0d1')
a.txt(336,236,'制动减速机',4,petrol,'CB','c')
a.box(256,207,158,7,ink,ink)
a.txt(335,197,'独立防坠件沿两侧导轨作用，按最不利偏载验证',3.74,rust,'CB','c')
a.txt(335,185,'F = m(g + a) + Ff         M = F × eccentricity',3.8,ink,'MB','c')
graph('02   座面增量　z(t)','PREVIS 05    /    0–10 s',heave,0,60,'mm')
a.side([('01   运动构想',['固定基座内以单台制动减速机带低收纳高度的伸缩电动顶柱。上端铰接或调心。两根导轨约束偏载下的扭转和倾斜，导轨不替代承载保持件。','低位起，缓升、停半拍，再受控下降，轻回弹至基位。始终有支撑，无自由落体。核实底座和地面条件后再确定是否需设备下沉或加高。']),
('02   预演量级',['峰高 54。由 54 回至 8 用 1.22 s，按三次曲线预演，峰速约 56.56 mm/s。最大加速度绝对值约 185.43 mm/s²。仅用于动画。','Q4420 可把幅度减至 40%。厂家应重新生成限速、限加速度和限加加速度曲线，按满载与偏载实测。下落感主要来自外景错动和刹声。']),
('03   故障后处置',['独立位置、越程、差高及制动反馈进入保护层。垂直轴须保持载荷，另设独立防坠。断能不等于已安全。','不按演出时码强行返程。若在非零位停住，由合格人员按经验证的救援方案协助离席。无安全复位条件则封存设备。'])])
docplate('M02_T2_heave')

# Sleeve and louvers
a=begin('M03','G1 剪影替身　/　G3 百叶揭幕','INTERLOCKED SCENIC WINDOWS','1 : 16',32,153,62.5)
label(23,358,'01   两处互不相邻的局部正视图　标高相对各自箱底','R1   2500 × 2780      /      R3   2810 × 2790')
def surround(x,y,w,h):
    a.B(x,y,w,h,'SECTION',bg)
    for s0 in (x,x+w-.14):a.B(s0,y,.14,h,'WALL',ink)
    a.B(x+.14,y+.08,w-.28,.244,'SET',muted)
    hh=.110 if w>2.7 else .245
    a.B(x+.14,y+h-hh,w-.28,hh,'SET',muted)
    dim(x,x+w,y-.125,ax=y,by=-.067)
surround(0,0,2.50,2.78);surround(3.46,0,2.81,2.79)
for side in (-1,1):
    for k in range(12):
        a.B(1.25+side*.911-.17,.39+.166*k,.34,.083,'SET',faint)
for z in [.52,2.36]:a.L(.15,z,2.35,z,'SECTION',lw=.77)
for i,t in enumerate([0,.5,1]):
    x,y=1.53+.84*t,1.04+1.04*t
    a.B(x-.089,y-.34,.178,.69,'MECH',None if i else '#f7dccb')
    a.C(x,y,.042,'MECH',white)
a.L(1.53,1.04,2.37,2.08,'MECH',lw=.57)
a.T(.95,2.02,'V1','ID',.1)
a.T(1.37,.587,'H7','MECH',.096)
for j in range(12):
    y=.45+.192*j
    a.B(3.46+(2.81-2.485)/2,y-.0945,2.485,.189,'GLAZING',sea if j%2 else white)
    a.C(6.205,y,.024,'MECH',white)
    a.L(6.203,y,6.243,y+.038,'MECH')
a.L(6.243,.488,6.243,.488+.192*11,'MECH',lw=.47)
a.T(4.83,1.49,'12 × 189    /    PITCH 192','GLAZING',.082,back=white)
a.T(1.24,-.35,'G1    /    Q0600','MECH',.069)
a.T(4.86,-.35,'G3    /    Q2500A + Q2620A','GLAZING',.069)
label(23,115,'02   侧向隔离顺序与百叶端部包络','SECTION  /  NTS')
for xx,t,c in [(33,'R1 玩家侧',petrol),(99,'固定观察层',ink),(165,'封闭软袖盒',rust),(231,'K 演员侧',petrol)]:
    node(xx,68,55,23,t,'',c,xx in (99,165))
    if xx<231:arrow(xx+55,79,xx+65,79)
a.txt(32,51,'袖盒设在表演墙内。K 侧另设固定背罩。两面均无可伸手穿过的工作缝。',3.72,muted)
for j in (0,1):
    x,y=316,63+24*j
    a.circle(x,y,11.87,petrol);a.circle(x,y,1.1,rust,rust)
    for rot,cl in [(0,ink),(102*pi/180,rust)]:
        pts=[(x+u*cos(rot)-v*sin(rot),y+u*sin(rot)+v*cos(rot)) for u,v in [(-1.125,-11.8125),(1.125,-11.8125),(1.125,11.8125),(-1.125,11.8125),(-1.125,-11.8125)]]
        for one,two in zip(pts,pts[1:]):a.line(*one,*two,cl,.32)
a.txt(339,91,'189 × 18     /     step 192',4,ink,'MB')
a.txt(339,77,'截面对角线 189.86，理论余量 2.14。',3.73,muted)
a.txt(339,63,'不得将该余量当成制造公差。',3.73,rust,'CB')
a.side([('01   软袖替代真人受力',['先见真实教授侧望，再以莉达的软臂剪影覆盖轮廓。教授自行向东退入暗翼。由观察员确认隔离，演员不抓吊点，身上没有牵引连接。','独立小车沿斜导轨走，封闭式同步带带动软袖过光口，前后端确认，空场回收。图示轨迹仅为包络。拒绝请求则用两声闷响和侧光切走完成。']),
('02   观察百叶',['十二轴同相，减速驱动、联杆、机械止挡。54 长曲柄偏置 −55°。叶片宽 2485，缩短顶梁至高 110。先掩 8°、窥 13°，从 85° 到 102° 追光上移。','两侧封罩、实际叶片挠度、轴间隙和软限位都须验证。漏光靠箱内遮光层收掉，透明层上不能露出传动。必要时缩小叶宽，增设内遮光层。']),
('03   时间与静景',['Q2200 先收叶并证实静止，再让 B 经过 K。Q2650A 复闭、M 从 E0 退完后，才可准备对面的 G4。','G4 无可动玻璃，手轻按隔景外固定软触点，声音另外播放。紧急情况优先升灯退出。'])])
docplate('M03_G1_G3_windows')
# Gate leaf stack plan, open and closed, three rows each.
a=begin('M04','G6　北闸双侧伸缩景片','STAGGERED SLIDERS  /  PLAN','1 : 8',230,205,125)
label(23,359,'01   局部俯视　K 在图上方，R6 玩家在下方','R6   /   V6     ·     OUTER  2540 × 360')
def gateplan(y,closed):
    a.B(-1.27,y-.18,2.54,.36,'WALL',bg)
    for x in (-1.27,1.13):a.B(x,y-.18,.14,.36,'WALL',ink)
    a.L(-1.27,y-.219,1.27,y-.219,'GLAZING',lw=.8)
    a.L(-1.27,y+.196,1.27,y+.196,'GLAZING',lw=.45)
    for j in range(3):
        yy=y+.122-j*.118
        for k in (-1,1):
            x=k*((.943-.370*j) if closed else .943+.015*j)
            clr=['SECTION','GLAZING','MECH'][j]
            a.B(x-.195,yy-.036,.39,.072,clr,[faint,sea,'#f8e1d2'][j])
            a.T(x,yy,str(int(abs(x)*1000+.5)),clr,.0253)
            for xx in [-.119,.119]:a.C(x+xx,yy-.052,.009,clr)
        a.T(-1.374,yy,['F','M','N'][j],'ID',.029)
    a.L(0,y-.228,0,y+.202,'DIMS',muted,dash=[2,1])
gateplan(.786,False);gateplan(.127,True)
dim(-1.27,1.27,1.091,'2540',.985,.033)
dim(-.195,.195,-.19,'W 390',-.112,-.043)
a.T(0,.837,'Q5240    /    OPEN','ID',.037,back=bg)
a.T(0,.699,'Q6520    /    CLOSING','MECH',.032,back=bg)
for xx in (.93,-.93):arrow(*a.to(xx,.592),*a.to(xx*.44,.592),rust,.72)
a.txt(28,328,'开位',4.25,ink,'CB');a.txt(28,247,'合位',4.25,ink,'CB')
a.txt(27,177,'页心为距中线绝对值，左右镜像。图中固定片压在边框之后，透明护隔在整个运动包络之外。',3.84,muted)
label(23,155,'02   行程倍增与极限位置　右半侧','LOCAL   /   1 : 2')
node(28,105,60,21,'固定背片 F','中心 943',ink,True)
node(115,105,68,21,'中间片 M','958 → 573',petrol,True)
node(210,105,67,21,'前片 N','973 → 203',rust,True)
arrow(89,116,112,116);arrow(184,116,207,116)
a.txt(99,122,'385',3.7,petrol,'MB','c');a.txt(196,122,'770',3.7,rust,'MB','c')
a.para(28,88,'中片带随行齿轮。一边啮合箱内固定齿条，另一边啮合前片齿条。滚动无滑移时，前片平移为中片两倍。镜像中片由同一闭合带的相反带边牵引。',245,4.0,7)
a.para(28,60,'相邻片深向中心差 118。按背面突出 36 和前饰最大 63 算，静态几何净距 19。两前片中间留 16，以后置黑幕吸光。',247,3.77,6.6,muted)
for j,y in enumerate((75,107)):
    a.box(300,y-2,122,4,ink,faint)
    for k in range(30):a.line(302+4*k,y+(2 if j==0 else -2),302+4*k,y+(3.5 if j==0 else -3.5),ink,.45)
a.circle(356,91,13.5,rust,'#f8e1d2',.63);a.circle(356,91,2,rust,rust)
arrow(356,91,324,91,petrol,.75);arrow(392,116,323,116,rust,.75)
a.txt(360,127,'N   /   2v',3.84,rust,'MB','c');a.txt(360,63,'F   /   v = 0',3.88,ink,'MB','c')
a.side([('01   永远只演景箱',['此处通行由 E6 和既有通口承担。V6 是透明隔离的景窗。莉达戏里经 S6 绕行，演员西撤 W0，室内亮 H10。不得把这套机构装在人员通道或出口。','每侧 1 固定背景 + 2 移动叶。抗倾覆导向、止脱、储能隔离、防坠与检修锁定需厂家深化。传动和防护收进增厚边框，厚度 360 仅为景片段。']),
('02   动作参考',['Q5240 只做空窗 9% 试行并返回，错拍由灯模拟。确认全开并保持。Q5400 至 Q6440 人物出现期禁止动作。','Q6520 两端观察员报清，隔离许可后合。预演第 8 段 5.92–9.46 秒，相当于完全行程约 3.54 秒。一次合拢后保持至全员离场。']),
('03   防重复与替代',['收束位置用两侧反馈独立复核。卡滞、片位差、反馈异常立即请求停机并锁存，不执行自动重试或回弹。','开演前已确定无法使用且隔离有效时，在静止状态用两级声音、侧光消失演绎。若演中出现异常，先停演处置。'])])
docplate('M04_G6_gate')

# Check pitch travel in the head box, right half plan. Position is in local metres.
from transfer import chain,review,R,L,rack_stop,rack_offset
review()
a=begin('M05','G6　窗楣内的倍程传动','PITCH TRAVEL   /   CUTAWAY','1 : 4',50,214,250)
label(23,358,'01   右半窗俯视　只画两条节线与随行轮','PLAN   /   FRONT EDGE BELOW')
def rack(y,edge):
    st=chain(10 if edge else 0)
    px=st['pin'];xn=st['N'];xm=st['M'];xr=st['rail']
    a.B(0,y-.182,1.27,.36,'SECTION',bg)
    for off,loc,ly in [(.122,.943,'SECTION'),(.004,xm,'GLAZING'),(-.114,xn,'MECH')]:
        a.B(loc-.195,y+off-.036,.390,.072,ly,None,muted,lw=.19)
    yy=y+.004
    for sign,ctr,ly,fill in [(1,rack_stop,'GLAZING',sea),(-1,xr,'MECH','#f8dec7')]:
        vz=yy+sign*R
        a.B(ctr-L/2,vz-(.021 if sign<0 else 0),L,.021,ly,fill)
        a.L(ctr-L/2,vz,ctr+L/2,vz,ly,lw=.88)
        for j in range(28):
            xx=ctr-L/2+.012+j*.0153
            a.L(xx,vz,xx,vz+sign*.014,ly,lw=.206)
        a.C(px,vz,.008,ly,white)
    a.C(px,yy,R,'CAST')
    a.C(px,yy,.01,'MECH',ink)
    a.L(px,yy,xm,yy,'CAST',lw=.97)
    a.C(xm,yy,.009,'CAST',white)
    a.L(0,y-.201,0,y+.208,'DIMS',muted,dash=[2,1])
    a.T(.009,y+.12,'CLOSE' if edge else 'OPEN',h=.022,align='l',c=petrol)
    a.T(.009,y+.065,('N = %d'%round(xn*1000)),h=.017,align='l')
    a.T(.009,y+.02,'M = %d'%round(xm*1000),h=.017,align='l')
    a.T(.009,y-.025,'P = %d'%round(px*1000),h=.017,align='l')
    dim(rack_stop-L/2,rack_stop+L/2,y+.215,'438  /  F',y+.093,.023)
    dim(xr-L/2,xr+L/2,y-.217,'438  /  N',y-.089,-.027)
    if edge:arrow(*a.to(.957,y+.117),*a.to(.603,y+.117),rust,.66)
    a.txt(387,214+y*250+16,'合位' if edge else '开位',5,petrol,'CB')
    a.txt(387,214+y*250+4,'前片齿条',3.76,ink)
    a.txt(387,214+y*250-5,('47.5 - 485.5' if edge else '817.5 - 1255.5'),3.47,muted,'MB')
    a.txt(387,214+y*250-17,'理想端距',3.76,ink);a.txt(387,214+y*250-26,'26.5 mm',3.86,rust,'MB')
rack(.265,False);rack(-.265,True)
label(23,75,'02   节圆无滑移　固定侧速度为零，前片速度为中心的两倍','IDEAL KINEMATICS')
a.txt(25,57,'xP = xM − 114        r = 59        xN = 2 xM − 943        xR = xN + 63.5',4.56,ink,'MB')
a.txt(25,44,'右方为正，左半镜像。上侧青色为固定齿条，下侧橙色随前片。齿形、导向、罩体与柱侧让位仅作原理示意。',3.94,muted)
a.side([('01   为何把轮心内移',['中片行程 385，不能直接把前片宽 390 当成可用齿条。齿轮中心相对中片向中线偏 114，右半从 X844 至 X459。两侧节线距轮心 59。','固定齿条中心 651.5，随动齿条中心相对前片向外偏 63.5。两者示意有效长度 438。逐帧切点距离见对应 CSV。']),
('02   理想余量',['241 个时刻与线性端点关系一致。最小节切点端距 26.5，合位两随动齿条内端相隔 95，开位到 1270 外界线只余 14.5。','14.5 不能用于收纳端座、防护和安装件。传动须单独设置贯通窗楣腔，越过两侧门柱投影，另行核算罩体并与墙和音响避让。空间不够则回改开度及传动。']),
('03   不构成选型',['齿形啮合、压力角、接触比、润滑、传动回差、同步带失效、偏载挠度及停机距离均未计入。传动与演员、观众始终隔开。','五个动作共用 0–10 秒局部标尺对照。观察管控逻辑见 E01–E04。'])])
docplate('M05_G6_transfer')
# Control plates
def note(x,y,w,h,head,txt,color=petrol):
    a.box(x,y,w,h,faint,bg,.29);a.box(x,y,1.3,h,color,color)
    a.txt(x+6,y+h-8,head,4.19,color,'CB')
    yy=a.para(x+6,y+h-16,txt,w-11,3.67,6.12,ink)
    assert yy>=y-4,(head,txt,yy,y)
a=begin('E01','供电分区与控制信号','POWER  /  SUPERVISION')
label(23,357,'01   供电与能量边界　按功能分区','POWER    /    SINGLE LINE   ·   NTS')
node(24,299,67,27,'场地配电','接地、隔离及支路保护',ink,True)
for i,(y,t,u,col) in enumerate([(329,'消防与应急','自有保障电源、应急照明、警报与疏散设施',rust),(299,'演出支路','音视频、戏灯、演出控制及场效风',petrol),(269,'运动支路','现场可锁隔离、专用驱动与保持件',ink)]):
    a.line(91,312,109,312,ink,.54);a.line(109,312,109,y+11,ink,.54)
    arrow(109,y+11,125,y+11,col)
    node(125,y,69,22,t,'',col,True);arrow(194,y+11,213,y+11,col)
    node(213,y,154,22,u,'',col)
    a.txt(374,y+9,['独立工作','可切演出','控制停稳'][i],3.96,col,'CB')
a.txt(26,252,'正常通风与消防排烟独立设计。维护上锁、欠压保护、等电位、短路与漏电防护、容量及线径均交持证专业人员核定。',3.86,muted)
label(23,232,'02   演出层与保护层分开　箭头为信息方向','SHOW  ≠  SAFETY')
for x,t,u in [(26,'舞监 / 时间轴','人工给行、唯一序号'),(136,'演出 PLC','请求、提示、记录'),(248,'本地驱动控制','只接收许可内动作'),(360,'设备与动景','载客与非载客分域')]:
    node(x,183,70,25,t,u)
for x in [96,206,318]:arrow(x,198,x+40,198);arrow(x+40,190,x,190,muted)
for x in [116,226,338]:
    a.txt(x,202,'REQ',3.14,petrol,'MB','c');a.txt(x,184,'ACK',3.14,muted,'MB','c')
node(26,127,70,26,'安全输入','急停、护隔、区域、消防',rust)
node(136,127,70,26,'独立保护控制','监测、停止、锁存',rust,True)
node(248,127,70,26,'安全功能接口','停车、保持与防坠',rust)
node(360,127,70,26,'独立反馈','位置、静止、制动',rust)
arrow(96,140,136,140,rust,.86);arrow(206,140,248,140,rust,.86)
arrow(283,153,283,183,rust,.86);arrow(395,183,395,153,rust,.86)
a.line(395,127,395,112,rust,.72);a.line(395,112,171,112,rust,.72)
arrow(171,112,171,127,rust,.72)
arrow(171,153,171,183,muted);a.txt(175,166,'状态只读',3.41,muted)
a.txt(287,164,'独立允许 / 停止',3.52,rust)
a.txt(210,104,'独立回读，不能以节目完成替代',3.51,rust)
note(24,47,194,43,'请求失效即丢弃','节目主机只提交编号和意图，普通网络、灯控协议、时间码和演员道具按钮均无直接运动权限。设备状态只读返回，错过就走静态支路。')
note(229,47,203,43,'失去动力仍须保持乘员','急停请求、保护动作与断能顺序由设备风险评估确定。升沉轴需要独立保持和防坠。制动过程和救援方案要由设备方验证。',rust)
a.side([('01   电气边界',['三个供电分区表示功能隔离。现场消防设施正常供电及备用方式、动力与控制的分区、故障保护和线路走向由合资格人员设计。','信号功能表提供输入来源与期待结果，不指定电压、端子、接点型式、安全等级、接线顺序或设备型号。']),
('02   权限分工',['舞监只调度演出。现场乘员管理者和独立操盘分别确认。低照度画面、语音及按钮作为补充，不单独证明人体位置。','保护系统可独立撤销动作。舞台音乐静音和工作灯升亮不能干扰消防系统。依设备需要配置保护性停机、可靠保持及维护隔离。']),
('03   参考与范围',['英国 HSE《Introduction to machinery safety》及 HSG175 用于理解隔离、防护、检验和运营职责。仅供概念复核，国内使用需按项目属地审查。','消防与应急按《剧本娱乐经营场所消防安全指南（试行）》等核对。原文入口见本册末页及同目录说明。'])])
a.next()
a=begin('E02','一次请求的生命周期','ONE REQUEST  /  ONE CYCLE')
label(23,357,'01   状态、拒绝、撤销与人工恢复','T1A / T1B / T2A / T2B     ·     G1 / G3 / G6')
for x,y,t,u in [(28,310,'禁止','INHIBITED'),(137,310,'就绪','READY'),(245,310,'单次武装','ARMED'),(354,310,'运动','MOVING'),(354,242,'结果核对','CHECK'),(245,242,'目标保持','COMPLETE'),(28,242,'静态模式','STATIC')]:
    node(x,y,73,26,t,u,petrol,x==354 and y==310)
for x,u,t in [(101,137,'人工复位'),(210,245,'逐组核验'),(318,354,'新号给行')]:
    arrow(x,323,u,323);a.txt((x+u)/2,327,t,3.45,ink,'CB','c')
arrow(391,310,391,268);a.txt(396,289,'动作完成',3.45)
arrow(354,255,318,255);a.txt(336,259,'回读一致',3.45,ink,'CB','c')
a.line(281,268,281,287,muted,.47);a.line(281,287,76,287,muted,.47);arrow(76,287,76,310,muted)
a.txt(169,291,'清场或下一次独立授权，先回禁止',3.72,muted,'CN','c')
arrow(53,310,53,268);a.txt(28,288,'预先静置',3.5,petrol,'CB')
node(28,185,73,28,'停止锁存','STOP_LATCH',rust,True)
for x in (173,391):
    a.line(x,233,x,199,rust,.5);a.circle(x,233,1.36,rust,rust)
arrow(391,199,101,199,rust,.76)
a.txt(259,217,'任一有效故障　/　任一保护撤销　/　主动停演',4.3,rust,'CB','c')
a.line(28,199,19,199,rust,.61);a.line(19,199,19,323,rust,.61);arrow(19,323,28,323,rust,.61)
a.txt(31,172,'停稳且保持、现场排障、人员清点、目标位置确认、独立确认清除。仅返回禁止，仍需新的复位与授权。',3.83,rust,'CB')
label(23,148,'02   在十秒预演之外保留真实确认时间','OFFLINE  /  36 LOGIC CASES')
note(24,91,197,42,'载客 T1 / T2','动作前核人数和各组情况。完成、归位、止动、保持均确认后才可按正常程序离席。任一反馈丢失即转人工接管，不让演员边演边处理故障。')
note(232,91,199,42,'动景 G1 / G3 / G6','目标可以是掩位、开位或合位。到位只代表该次请求的终点。北闸必须保持，清场后另行给返程；无人员通道与闸机联动。')
note(24,43,197,39,'已有静态方案','预验失败时隔离设备，确认对公众与工作人员均安全后才可开静态版。固定席可见相同演出。声画替代不要求任何玩家配合。')
note(232,43,199,39,'演出中异常','设备异常和恐慌都先退出演出。不能用继续播片或再发一次命令遮掩。消防情况立即按场地应急预案组织疏散。',rust)
a.side([('01   谁能使能',['每个动作有独立许可和唯一序号。主机请求早到、重到、过期或问询超时，均不留到下一个窗口补发。','状态图省略从故障保持到人工救援的设备专用过程。时长由设备和现场确认，不能照动画时间设为停车限值。']),
('02   A/B 组说明',['T1A 的 A 是座组三联席标号，与剧情支线 A 无关。玩家可在开演前选择全程静置。可多组保持静止，F 固定席不带驱动。','若靠近的组不能实现独立隔离和不同步故障防护，整舱停用动态。严禁让玩家在运动中选择、下车或自行操作。']),
('03   离线推演',['motion.py 无接口、无执行器、无真实反馈。home 指当前阶段的目标位置一致。held 仅为抽象记录。演算只验证所写逻辑的转移结果。','检查顺序错、重复命令、保持未回读、掉电后重启、区域撤销等 36 例。详见 CSV。仍需设备级、安装级、运营级验收。'])])
a.next()

from dispatch import windows_k,wear
from score import mm as tc,sec
a=begin('E03','检修廊使用权与安全交接','K   /  TIME SHARE')
label(23,357,'01   每次先收上一面，再开下一面','W0  —  15 m   —  E0')
a.box(23,323,410,22,ink,ink)
for x,t in [(28,'进场至清场'),(91,'权限'),(130,'现场路线'),(257,'需接收的确认')]:a.txt(x,331,t,4.1,white,'CB')
for i,(st,en,own,loc,note1) in enumerate(windows_k):
    yy=323-(i+1)*19.25
    if not i%2:a.box(23,yy,410,19.25,bg,bg)
    a.line(23,yy,433,yy,faint)
    col=ink if own.startswith('V') else rust if own in ('TEST','HOLD') else petrol
    a.txt(28,yy+8,tc(sec(st))+'–'+tc(sec(en)),3.65,col,'MB');a.txt(91,yy+8,own,4.1,col,'MB')
    for x,ww,vv in [(130,121,loc),(257,171,note1)]:
        ln=wrap(vv,ww,'CN',3.53);assert len(ln)<3,(i,ln)
        for j,ss in enumerate(ln):a.txt(x,yy+8+(len(ln)-1)*2.7-j*5.4,ss,3.53,ink)
a.txt(24,45,'空白时段也要由值班人员管理，任何一次未收到真实报清皆不能放下一组。A/B 过街时所有景窗保持静态。',3.95,rust,'CB')
a.side([('01   先封演，再过街',['K 全长一次只归一个演出单元。演员和观众不混行。南北两面用静态可切换的实遮光层，双重声隔。不能只熄灯赌另一侧看不见。','K 归 A 或 B 时，关停全部窗景运动，视线与衣件清空，入口出口都有人接。两次通过皆有带场和跟尾。']),
('02   无需高危表演',['M1 头顶 2 500，K 两端门楣按名义 2 840 净高预留。沿途灯、管、喷头及任何凸起实测。衣件下不站高跷，不倒退赶路。','L 自然站姿模型宽约 1 085。避开 S6 的 1 036 净口，由 W0 撤离。两端名义框间宽 1 356，需扣除五金实测。门侧仅亮 H10。']),
('03   迟到处理',['先到 A 用固定区点人、听车铃，B 在床尾用袖子包盆再放下。延迟时只延长在戏动作，未清场不接后段。','发生异常时停止计时，打断演出，优先照明、位置确认和救助。场外另设不参与演出的控制、监护与接应人员。'])])
a.next()
a=begin('E04','分阶段验证与不通过项','COMMISSIONING   /   HOLD POINTS')
label(23,357,'01   从方案走到可以排练的前提','CONCEPT     →     PROTOTYPE     →     ACCEPTANCE')
stages=[
('A  场地测绘及属地审查','逐门核外接通路、方向与净宽。记录楼板、设备基础、净高、柱网、机电、通风、疏散与检修边界。先判定乘人设备的监管类别和适用规范。','无合格外接面或专业意见前，重排平面，暂停载客设计。'),
('B  一比一静态放样','摆满七席和真人站标。含后排视线、行动辅助器具、制服宽度、触及和两组差异。实走 W0/E0 外圈，复核 S6 空袖接力。','有人或衣物可触及危险区、动线被占或看不见退出引导，即调整。'),
('C  设备厂家封闭验证','由专业方核荷载、防夹、防坠、制动、止挡、隔离和失效组合。独立防护实测，先做无人和替代载荷，记录停止距离、回读和应急救援。','保持、隔离、冗余或救援未核验前，无载人、无演员试险。'),
('D  分系统联排','按组检查掉电、误触发、信号矛盾、两边错时与故障锁存。验证应急照明、出口、消防联动和实际可听见的停演口令。','故障未解除时不以声画替代继续营业。标记停用、隔离并记录。'),
('E  人员与场次','专业放行后才排载客。先固定席，四人、七人分别演，模拟拒乘、暂停和队尾迟到。演员单独试装散热，场次间复测与休息。','视野不足、体力不支、失声或时间不足就停止或采用已验证的静态版。')]
for i,(name,body,fail) in enumerate(stages):
    y=292-i*48
    a.box(23,y,410,44,faint,bg if i%2==0 else white,.29)
    a.txt(30,y+25,name,4.64,petrol,'CB')
    a.para(113,y+30,body,185,3.94,6.41)
    a.line(307,y+4,307,y+40,faint,.62)
    a.para(313,y+30,fail,112,3.79,6.25,rust,'CB')
label(23,90,'02   参考源　点击查阅原文','REFERENCE  /  NOT CERTIFICATION')
for j,(t,url) in enumerate([('国家消防救援局、文化和旅游部　消防〔2023〕26号《剧本娱乐经营场所消防安全指南（试行）》','https://zwgk.mct.gov.cn/zfxxgkml/zcfg/gfxwj/202304/t20230419_943203.html'),
('UK HSE　机械防护与安全控制　Introduction to machinery safety','https://www.hse.gov.uk/work-equipment-machinery/introduction.htm'),
('UK HSE　游乐设施风险与职责　HSG175　Fairgrounds and amusement parks','https://www.hse.gov.uk/pubns/books/hsg175.htm')]):
    y=76-13*j
    a.txt(26,y,t,3.71,petrol,'CB')
    a.txt(433,y,url,2.88,muted,'M','r')
    cv.linkURL(url,(25,y-2,433,y+5),relative=1,thickness=0)
a.side([('01   低照度并非停用出口',['隔绝环境声光靠外层门厅、墙体和消声风路。必须保持有效疏散标志、应急照明、报警和人员联络。停演接管不能依赖节目电脑或媒体。','消防〔2023〕26号第（三）（五）（十八）至（二十）项等涉及应急照明、提示、通话定位与安全疏散。详查属地更新及项目适用条款。']),
('02   交接资料',['设备方提交计算、产品资料、图纸、保护说明、维护检修及救援程序、风险评估与检验记录。现场另备每场复位和巡查清单、操作资质与演练记录。','A—E 均为工作建议。未获得属地、场地与专业方的实际确认。下方英国资料只作工程管理参考。']),
('03   校验范围',['本册附带的 CSV、动画与断言只表达概念意图、几何估算和离线信号关系。未进行材料选型、实体样机、负载、疲劳、声光照度或消防测试。'])])
cv.showPage();cv.save()

