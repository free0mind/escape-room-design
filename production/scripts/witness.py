"""A17 | H6, H9 and H11, seen at the end of the fifth room."""
from sheets import *
from math import sin,cos,radians,exp
from sections import line,dim
from lane import cast,interp
from score import sec,table
path=next(o['p'] for o in cast if o['actor']=='P')
def angle(t):
    return 53+41*exp(-3.7*t)*(cos(9.1*t)+3.7/9.1*sin(9.1*t))
def finger(deg):
    return (7.72+.446*sin(radians(deg)),1.08-.446*cos(radians(deg)))
def pos(f):
    if f<1577 or f>1680:return None
    return (.590+.5*9.81*((11/24)**2-((f-1577)/24)**2)) if f<=1588 else .590+{1589:.018,1590:.024,1591:.014}.get(f,0)
def checks():
    data=[['帧','片内秒','片内帧','H6 参照 Z mm','H9 绕 Y 绝对角 °','H9 指端参考 X mm','指端参考 Z mm','P 的手势与替件关系']]
    for f in range(1441,1681):
        q=pos(f);r=angle((f-1598)/24) if f>=1598 else None
        x,z=(finger(r) if r is not None else ('',''))
        state='P 尚在，替件遮蔽' if f<1573 else '切侧光，演员自撤' if f<1577 else '帽影下落' if f<1588 else '帽在接盘' if f<1598 else '独立袖影，悬在柄下'
        data.append([f,round((f-1441)/24,4),f-1441,round(1000*q,2) if q else '',round(r,3) if r else '',round(1000*x,1) if r else '',round(1000*z,1) if r else '',state])
    table(DEPT['05']/'V5_帽与垂手.csv',data)
def witness(cv):
    cv.showPage();cv.scale(mm,mm)
    a=Plot(cv,dxfdoc(),22,48,100)
    a.head('A17','换线窗　警帽与垂手的接力','V5   /   LAST TRANSMISSION','1 : 10')
    a.T(0,3.05,'01   从观众一侧向南看    /    西在右',h=.054,code='01   ELEVATION   /   SOUTH VIEW',align='l')
    a.T(2.19,3.05,'02   俯视    /    北在上',h=.054,code='02   PLAN   /   NORTH UP',align='l')
    a.T(0,2.933,'49:10    R5   /   F1441–1680   /   局部详图    Z ±0.000 = 室内地面',h=.035,c=muted,code='49:10    V5   /   F1441-1680    Z=0 FFL',align='l')
    a.T(2.19,2.933,'与 A13 同一组人    /    Y 5730–6120 为局部布景带',h=.035,c=muted,code='A13    /    LIMITS Y 5730-6120',align='l')
    a.L(2.09,.97,2.09,3.12,'DIMS',muted,.18)
    def X(x):return 9.04-x
    def E(z):return .78+z
    def plan(x,y):return 2.19+x-7.178,.98+y-4.76
    def boxfront(x,z,w,h,layer='SET',fill=white,lw=.27):a.B(X(x)-w/2,E(z),w,h,layer,fill,lw=lw)
    def bar(x,z,x1,z1):
        a.L(X(x),E(z),X(x1),E(z1),'DIMS',muted,.17,[1.2,.74])
    # Elevation in local coordinates.
    for z in [0,.38,.593,1.08,1.393,1.618]:
        a.L(.095,E(z),1.886,E(z),'DIMS',muted,.142,[2.1,1.2])
        a.T(.070,E(z),str(round(1000*z)),'DIMS',.032,align='r')
    boxfront(8.08,.05,1.720,.32,'WALL',faint)
    boxfront(8.08,.145,1.700,.19,'SET',sea)
    boxfront(8.08,.498,1.72,.064,'SET',faint)
    for j in range(9):boxfront(8.15+.105*(j-4),.37,.073,.04,'LIGHT','#d9eef3')
    boxfront(8.094,.545,.73,.038,'MACHINE','#f8e1cf');boxfront(8.094,.583,.709,.010,'MACHINE',rust)
    for x in (7.8,8.39):boxfront(x,.379,.046,.168,'SET',faint)
    # Projection of the cap moving under gravity.
    for q in [1577,1580,1583,1585,1587,1588]:
        p=pos(q);clr=petrol if q==1588 else muted
        pts=[(X(8.094)+.136*cos(radians(t)),E(p+.062)+.059*sin(radians(t))) for t in range(0,361,15)]
        line(a,pts,'CAST' if q!=1588 else 'MEDIA',clr,.49 if q==1588 else .25,None if q==1588 else [1.6,1])
        a.T(X(8.094)-.234,E(p+.062),'F'+str(q),'DIMS',.031,c=clr,back=white)
    for x in (8.23,7.958):bar(x,.672,x,1.690)
    boxfront(8.094,.621,.226,.022,'MEDIA',petrol)
    boxfront(7.72,.565,.075,.862,'SET',faint)
    boxfront(7.72,1.225,.183,.224,'ELEC','#f9e5d3')
    boxfront(7.72,1.371,.136,.044,'MACHINE',rust)
    a.L(X(7.72),E(1.45),X(7.72),E(1.84),'SET',lw=.72)
    for j in [0,.33,1.65]:
        q=angle(j);x,z=finger(q)
        a.L(X(7.72),E(1.08),X(x),E(z),'CAST',petrol if j>1 else muted,.71 if j>1 else .24,None if j>1 else [1.8,1])
        if j>1:
            def hand(s,t):return (X(7.72+s*sin(radians(q))+t*cos(radians(q))),E(1.08-s*cos(radians(q))+t*sin(radians(q))))
            for off in (1,-1):
                pts=[hand(u,v*off) for u,v in [(0,.09),(.13,.076),(.273,.061),(.304,.051),(.366,.05),(.421,.026)]]
                line(a,pts,'MEDIA',petrol,.41)
            line(a,[hand(.256,-.070),hand(.256,.07)],'MEDIA',petrol,.63)
        a.C(X(x),E(z),.013,'CAST',white)
    a.C(X(7.72),E(1.08),.033,'MECH',rust)
    for x,z,string,code in [(7.72,1.393,'H11   隔空握柄','H11    MIMED'),(7.72,1.08,'H9   软袖转点','H9    PIVOT'),(7.895,.593,'H6   承托面','H6    PAD')]:
        a.L(X(x)+.11,E(z),1.605,E(z)+.052,'DIMS')
        a.T(1.64,E(z)+.052,string,'MECH',.037,code=code,align='l')
    a.T(.93,2.647,'间隔 11 帧    /    假帽落下约 1 030',h=.04,c=rust,code='11 FRAMES    /    1030 DROP')
    dim(a,X(8.094),X(7.72),2.752,off=.051)
    # Plan. Indicate the earlier binding point, not a prescribed operator position.
    x0=7.178;x1=9.05
    for y,v,layer,name in [(5.73,6.12,'GLAZING',''),(4.87,5.73,'SET','')]:
        a.B(*plan(x0,y),x1-x0,v-y,layer,'#f0f7f4' if y>5 else '#f7f5ed',lw=.22)
    for y in (5.73,6.12):
        a.L(*plan(x0,y),*plan(x1,y),'GLAZING',lw=.55)
    def bp(x,y,w,h,ly='SET',fill=white):a.B(*plan(x-w/2,y-h/2),w,h,ly,fill)
    bp(8.094,5.897,.73,.305,'MECH','#fae6d9')
    bp(7.72,5.852,.183,.198,'ELEC','#f5d6b3')
    bp(7.72,6.02,.075,.048,'SET',ink)
    a.C(*plan(8.094,5.895),.136,'MEDIA',white,petrol)
    a.T(*plan(8.094,5.895),'H6','MEDIA',.046)
    a.T(*plan(7.72,5.847),'H11','MECH',.039)
    a.T(*plan(8.716,5.950),'内置夹层','MEDIA',.042,code='CASSETTE')
    a.T(*plan(8.716,5.878),'K  |  V5  |  R5','ID',.032,c=muted)
    a.T(*plan(7.22,6.283),'R5　观众一侧',h=.042,c=petrol,code='R5   AUDIENCE',align='l')
    a.T(*plan(8.466,6.283),'Y 6120',h=.038,c=petrol,align='l')
    a.T(*plan(7.22,5.617),'K　背场',h=.042,c=petrol,code='K   CAST SIDE',align='l')
    a.T(*plan(8.466,5.617),'Y 5730',h=.038,c=petrol,align='l')
    a.L(*plan(9.055,6.17),*plan(9.055,6.39),'MEDIA')
    for x in [9.02,9.09]:a.L(*plan(x,6.29),*plan(9.055,6.39),'MEDIA')
    a.T(*plan(9.055,6.457),'N',h=.042)
    x,y=interp(sec('4820'),path);a.C(*plan(x,y),.24,'CAST','#fff4de');a.T(*plan(x,y),'P',h=.070,c=gold)
    a.L(*plan(x,y+.08),*plan(7.728,5.590),'CAST',lw=.58)
    a.C(*plan(7.728,5.590),.013,'CAST',gold)
    a.T(*plan(8.11,5.305),'48:20　手留在 K 侧',h=.041,code='48:20     MIME ONLY',align='l')
    a.T(*plan(8.11,5.212),'49:15.5　P 向西撤出',h=.041,code='49:15.5   P WEST',align='l')
    a.T(*plan(8.11,5.119),'回位前复核夹层',h=.038,c=muted,code='CHECK BEFORE RESET',align='l')
    a.L(0,.665,4.118,.665,'DIMS',ink,.39)
    a.T(0,.544,'03    Q4910    /    片内帧计时',h=.048,align='l',code='03   Q4910    /    GLOBAL FRAME')
    a.T(4.085,.544,'24 FPS   /   10 s',h=.043,c=muted,align='r')
    tags=[('F1573','5.50 s','切光，P 先离开','P OUT'),('F1577','5.67 s','帽影脱离','H6 START'),('F1588','6.13 s','帽檐碰到软垫','ON FELT'),('F1598','6.54 s','暗中垂手起动','H9 START'),('F1639','8.25 s','留住指尖和帽檐','AFTERIMAGE')]
    for i,(f,t,txt,eng) in enumerate(tags):
        px=.082+.825*i
        a.B(px-.075,.02,.766,.357,'DIMS',bg,muted,.16)
        a.T(px,.281,f,h=.056,c=petrol,align='l')
        a.T(px+.668,.281,t,h=.035,c=muted,align='r')
        a.T(px,.125,txt,h=.042,align='l',code=eng)
    a.side([('01   两侧分开',['左图从回升舱向南看，左为东。右图是俯视，东在右。分图采用独立局部坐标，尺寸为毫米。P 在 K 侧只比动作，H11 的假握柄和 H9 的袖口都在夹层。','G5A 为另一侧的室内指示件。看见演员松手不代表可以触发任何实体机械。']),
            ('02   先帽子，后手套',['帽檐下面有固定软垫。取 H6 中线 X 8094、Y 5895，垫面 Z 593。模型为无阻力的跌落近似，实体可用封闭导向的轻质替帽或局部投影。','H9 的定点 X 7720、Y 5897、Z 1080。限幅转臂借暗位回落，最后由托挡承重。允许手动抑制次摆。避免看见根部和回位动作。']),
            ('03   实排与故障',['北井座组已静止，观众已离座。真人、替身及观众分区，帽子、接盘、转臂、驱动、软线均不得探入 K 或玩家区。遇到卡阻直接保持暗位，先隔离再处理。','外层防护、导向、防坠及检修占位未做结构设计。如夹层深度不足则局部投影或移除动作。保留电台失声和教授的目击台词。'])])
    a.save(DEPT['03']/'A17_window.dxf')
    checks()
