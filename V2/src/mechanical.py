"""Kinematic atlas, A2. Full-size details exported alongside the printed book.
The views are projections of the published scene or the two review assemblies."""
from draft import *
from elevation import linework,pose
import numpy as np
from functools import lru_cache
MD=D['05'];DX=MD/'图纸';DX.mkdir(exist_ok=True)
titles=[
('T1 井舱三联席 · 外形与组距','lift bench elevations',7,(.28,.245)),
('T1 井舱三联席 · 分层装配','lift exploded',7,(0,.667)),
('T1 中线推筒与导向','linear drive',2,(0,.126)),
('T2 放映三联席 · 外形与组距','tilt bench elevations',7,(.28,.245)),
('T2 放映三联席 · 分层装配','tilt exploded',7,(0,.667)),
('T2 偏置输入与通轴','tilt transmission',2,(0,.126)),
('两种随动裙边的截面与行程','moving skirts',2,(0,.14)),
('J1 第四件棉衣与藏掌','wardrobe',12,(0,1.819)),
('J5 井窗与双向卷景','shaft belt',12,(0,1.68)),
('J6 提片百叶与投影切换','blind sequence',11,(0,1.505)),
('J3 留痕病床与滑枕','cot recess',7,(0,.056)),
('J4 软网、替袖与灰围巾','return grille',10,(0,1.383)),
('J2 双卷与透板隔离','screen cassette',12,(0,1.618)),
('双掌错位与两层卷材的侧剖','shutter section',3,(0,.24))]
K='M-FRAME';Q='M-MOVE';U='M-IO';M0='M-HOLD';S0='M-SENSOR'
def planM(p,n):
    title,eng,scale,center=titles[n-1]
    return Plot(p,DX,'M%02d'%n,title,eng,scale,center,False,'机电原理')
def note(a,x,y,txt,h=3.54,k=K,align='c',**kwargs):
    a.T(x,y,txt,h,k,align=align,pad=WHITE,**kwargs)
def call(a,loc,base,t,k=U,h=3.38,side=None):
    u,v=loc;x,y=base
    d=side if side else ('r'if x<u else'l')
    dx=(1 if d=='r' else -1)/a.sc
    a.L([loc,(x+4.4*dx,y),base],k,.233)
    a.dot(loc,1.15/a.sc,k,.275,fill=WHITE)
    note(a,x-1.8*dx,y,t,h,k,d)
def pathp(a,x,y,text,k=U):
    a.dot((x,y),3.26/a.sc,k,.425,fill=WHITE)
    a.T(x,y,text,3.21,k)
def row(a,ps,txt,k=U,dy=0):
    a.arrow(ps,k,3.36,.485)
    u,v=ps[0];x,y=ps[-1]
    note(a,(u+x)/2,(v+y)/2+dy,txt,3.44,k)
def drive(tag):return TEMP/'bench'/tag
def jsonread(p):return json.loads(p.read_text())
@lru_cache(None)
def shifts(tag,fr):
    h=jsonread(drive(tag)/'header.json')
    M=np.fromfile(drive(tag)/'poses.f32','<f4').reshape(-1,481,4,4)[:,fr]
    return {label:(lambda v,t=m:v@t[:3,:3]+t[3,:3]) for label,m in zip(sorted(h['pieces']),M)}
def drawunit(a,id,orientation=(180,0),offset=(0,0),fr=0,only=None,omit='',ppm=2310,**kw):
    keep=set(only.split())if only else None;hide=set(omit.split())
    return linework(a,'DK'+id,pose(*orientation),base=(7.5,5,0),source=drive(id),offset=offset,
      shifts=shifts(id,fr),ppm=ppm,part=lambda key,name,chan:name[-2:]not in hide and (not keep or name[-2:]in keep),**kw)
def castcase(a,k,orientation=(0,0),offset=(0,0),ppm=1235,**kw):
    return linework(a,k,pose(*orientation),offset=offset,base=geom[k.split()[0]]['anchor'],ppm=ppm,**kw)
def elev(p,tag):
    first=tag=='T1';a=planM(p,1 if first else 4);w=.578 if first else .555;l=w*1.5-.018
    drawunit(a,tag,basic=True)
    a.dim(-l,l,-.093,False,0)
    a.chain([-w,0,w],1.092,False,1.)
    a.L([(-1.173,0),(1.624,0)],'A-DATUM',dash=True)
    a.dim(0,.9851,-1.014,True,-l)
    for v,t in ((-.86,'甲 / 乙通用    ·    面向座位'),(1.308,'右侧剖视   /   略罩')):
        note(a,v,1.273,t,4.23,U)
    drawunit(a,tag,(90,0),(1.275,0),omit='04 05 21 23',weight=1.28)
    a.chain([0,.327,.9851],1.737,True,1.542)
    a.dim(1.275-.316,1.275+.275,-.092,False,0)
    for y in (.327,.464):
        a.L([(.963,y),(1.652,y)],'A-DATUM',dash=True)
    if first:
        for i in (-1,1):a.arrow([(1.625,.726),(1.625,.726+i*.159)],Q,4,.636)
        note(a,1.625,.726,'Z',3.13,Q)
    else:
        a.dot((1.275,.158),.041,Q,.47)
        a.arrow([(1.435,.373),(1.577,.328),(1.654,.216)],Q,4,.595)
        note(a,1.62,.463,'-1.3°',3.92,Q)
    drawunit(a,tag,(0 if first else 180,90),(0,-.489),weight=1.16)
    for x,t in zip((-w,0,w),('01  /  04','02  /  05','03  /  06')):
        a.L([(x,-.898),(x,-.204)],'A-DATUM',dash=True)
        note(a,x,-.504,t,4.03)
    fixed='ST-X7' if first else 'ST-C7'
    castcase(a,fixed,(0 if first else 90,90),(w*2,-.489),basic=True,weight=1.27)
    note(a,2*w,-.492,'07',4.483,Q)
    a.chain([0,w,2*w],-.145,False,-.207)
    note(a,-.975,-.522,'席号示意',3.91,U)
    note(a,1.537,-.578,'固定第七席',3.774,Q)
    note(a,1.537,-.658,'乙组侧',3.53,Q)
    note(a,.145,-.868,'席号 01–03 属甲组，04–06 属乙组。固定席放在乙组外侧，按乙组位置叠示。',3.428,M0)
    g='X'if first else 'C'
    t1,t2=seats[g][1],seats[g][4]
    a.board([('01    零位与坐标',[('朝北，剖面向西看。'if first else '朝东，局部 +Y 朝东，局部 X 指向南。')+'坐垫名义上沿约 460，承座面 327。外轮廓取刚体模型，未计软料压缩与工作人员空间。','甲组轴心 (%d, %d)，乙组 (%d, %d)，第七席 (%d, %d)。'%(tuple(round(i*1000)for i in (*t1,*t2,*seats[g][6])))]),
      ('02    分组',['三席为一整体。两组分设驱动与本地反馈，演出时同相。固定席没有传动。任何动态条件不足，两组三联均按静态演，保留完整画面。','两组三联扶手外廓之间的收口非常紧。须整体封闭组间缝、座下缝和背侧，防止手、带、线进入。完成实物评估前不动。']),
      ('03    转移',['观众平地入席。先核实安全转移状态和工作人员到位，再逐位检查衣物、脚位和随身物。离席必须另有允许。','回井与下井顺序不同。有固定需求时回程全舱固定。不可把第七席作为无障碍方案。'if first else '第七位邻近来路。不能确认固定席玩家的动作余量、前方维护和转移距离时整场静演。'])])
    a.save()
def exp(p,tag):
    first=tag=='T1'
    a=planM(p,2 if first else 5)
    drawunit(a,tag,(160,22),(0,.023),fr=90,ppm=2280,basic=True,weight=1.19)
    # Anchor each numbered pointer at a projected point in the real, exploded part.
    from elevation import batch
    src=drive(tag);h=jsonread(src/'header.json')
    info=h['pieces']
    pts=[('31',1.331,1.48),('20',1.318,.871),('06',1.296,.608),('04',1.294,-.128),('23',1.281,.29),
        ('33',-1.27,1.34),('05',-1.25,.622),('21',-1.26,.825),('01',-1.249,-.104),('02',-1.286,.235)]
    for code,x,y in pts:
        label=tag+'-'+code
        _,data=batch(['DK'+tag],pose(160,22),base=(7.5,5,0),shifts=shifts(tag,90),source=src,part=lambda k,n,c:n==label)
        v=data[:,:9].reshape(-1,3);v[:,1]+=.023
        t=(x,y);g=np.argmin(np.sum((v[:,:2]-np.array(t))**2,axis=1)-v[:,2]*.115)
        loc=tuple(v[g,:2]);x0=x+(-.05 if x>0 else .05)
        a.L([loc,(x0,y),(x,y)],U,.318);a.dot(loc,.0067,U,.38,fill=WHITE)
        a.pin(t,code,Q,3.51,iso=True)
    note(a,0,1.681,'第 90 帧    /    虚拟拉开间距只为看清结构',4.21,Q)
    note(a,.0,-.386,'03  双路位置支架    ·    22  随动靶片    ·    32  中间座椅    ·    动力部件见下一页',3.625,U)
    groups=[('01    由上至下',['31、32、33    各椅壳、扶手与管架','20    三席共用的刚性承架','21、23    随动裙边，内收于固定外罩','04、05    固定在底部的前后外罩','01    底梁。安装反力交场地复核']),
     ('02    动力件',(['07    电机与制动封装。09 为主动轮。','08    带传动与下支承，10 为同步轮及丝杠。','25    上架约束推筒转动，带螺母沿轴向移动。06、24 配合承受偏心导向。']if first else ['07    封装电机与预减速。09 为输入小齿。','10    输出齿轮同 24 通轴固定。06 两端支承，联架绕局部横轴小角度俯仰。','11、26    独立保持装置与轴环的预留界面。'])),
     ('03    打开演示文件',['在 Blender 中单独打开机电演示_'+tag+'。从第 1 帧起看总装，第 90 帧看分解，180–419 帧看与演出相同的十秒位姿。第 420 帧复核终点。','视图中拆开的外壳只为示意。不能以拆开防护作为实物合装、测试或运行方式。'])]
    a.board(groups);a.save()
def axis(a,pp):
    for v in pp:a.L(v,'A-DATUM',.258,dash=True)
def pulse(p,tag):
    A=tag=='T1'
    a=planM(p,3 if A else 6)
    if A:
        drawunit(a,tag,only='07 08 09 10 25',offset=(.006,.032),ppm=5730,basic=True,weight=1.54)
        drawunit(a,tag,only='06 24',offset=(.965,.032),window=(-.811,-.01,-.65,.331),ppm=5790,basic=True,weight=1.48)
        axis(a,[[(-.16,.035),(-.16,.312)],[(.006,.067),(.006,.37)],[(.243,.019),(.243,.361)]])
        a.dim(-.16,.006,.014,False,.092)
        a.dim(.032,.317,.348,True,.298)
        a.L([(-.056,.335),(.065,.335)],Q,.394,dash=True)
        a.L([(-.056,.297),(.065,.297)],Q,.394,dash=True)
        a.dim(.297,.335,.113,True,.064)
        a.dim(.182,.198,.090,True,.037)
        call(a,(-.185,.197),(-.271,.257),'07  电机封装')
        a.box(-.2,.08,.08,.018,U,.315,dash=True)
        call(a,(-.16,.088),(-.269,.101),'09  主动轮')
        call(a,(-.08,.088),(-.271,.044),'08  同步带')
        call(a,(.02,.267),(.089,.393),'25  防转推筒',Q)
        call(a,(.010,.156),(.085,.110),'10  丝杠',Q)
        call(a,(.285,.143),(.31,.096),'06  衬套',Q,3.254)
        call(a,(.258,.278),(.307,.371),'24  柱芯',Q)
        note(a,-.396,.404,'01   由观众侧看中线',4.068,K,'l')
        note(a,.165,.404,'02   右前导向',4.068,K,'l')
        notes=[('01    约束与驱动',['07 经等径轮和同步带令 10 转动。右旋丝杠的轴向位置固定，带防转约束的螺母随 25 推筒和 20 承架上下运动。四角柱芯在衬套内滑动。仅示意一根前柱。','模型取 16 mm / 转。与电机同向的丝杠从零到 +19 mm 转 -1.1875 圈，从 +19 到 -19 转 +2.375 圈。螺纹和带齿按外观留缝。']),
        ('02    偏坐与停住',['电机只负责中线驱动。偏心乘坐的弯矩经导向和底梁传到建筑。11 与 26 预留独立保持路径。保持器内部没有建模，不能以电机制动或传动自锁替代验证。','需复核导向有效长、容差链、单侧满载和卡滞、制动冲击、疲劳、断带及螺母破坏。']),
        ('03    只作观感参考',['十秒名义镜头升至 +19，短停后去 -19，再回中。动感主要来自窗内反向卷景、井铃和送风。禁止按画面要求添加失重或自由落体。'])]
    else:
        drawunit(a,tag,(90,0),offset=(-.231,.034),only='09 10',ppm=6270,basic=True,weight=1.46)
        drawunit(a,tag,(90,0),offset=(.221,.034),only='06 24',ppm=5470,basic=True,weight=1.46)
        axis(a,[[(-.352,.192),(-.043,.192)],[(.078,.192),(.357,.192)],[(-.231,.073),(-.231,.332)],[(-.123,.074),(-.123,.291)],[(.221,.027),(.221,.379)]])
        a.dim(-.231,-.123,.059,False,.156)
        a.dim(.034,.192,.367,True,.324)
        a.L([(.111,.034),(.352,.034)],'A-DATUM',.358)
        for x,r,d in [(-.231,.072,-1),(-.123,.036,1)]:
            a.dot((x,.192),r,U,.29)
            a.arrow([(x+(r+.026)*cos(t),.192+(r+.026)*sin(t))for t in np.linspace(pi/2-d*.72,pi/2+d*.82,36)],Q,3.67,.568)
        call(a,(-.231,.217),(-.299,.332),'10   输出 36 齿',Q)
        call(a,(-.126,.173),(-.069,.114),'09   输入 18 齿',Q)
        call(a,(.226,.297),(.292,.367),'24   承座摇臂',U)
        call(a,(.193,.133),(.126,.076),'06   两端支承',U)
        note(a,-.391,.409,'01    沿轴看末级啮合',4.04,K,'l')
        note(a,.042,.409,'02    右端肩部与通轴',4.04,K,'l')
        notes=[('01    约束与驱动',['电机封装带前级减速和制动。图示末级小齿 18、大齿 36；两节圆半径 36 与 72，中心距 108。输入绕局部 X 正转 2.6°，通轴反转 1.3°，两只摇臂使椅面前低后高。','转矩由轮毂到通轴再到 20。两端支座承重。图中节圆为青线，齿厚为显示留缝。']),
        ('02    载荷路径',['核算最不利前偏坐姿、不同身材、脚踩地时的支点变化、轴扭曲、端部挠度、制动反力、齿侧间隙与误动作。轴端保持与工作制动分开验证。','两端取实际角度，不能只看电机编码。左右差异或两组不同步须由独立保护处理。']),
        ('03    画面尺度',['椅座前缘距轴约 235，转到 -1.3° 后垂直分量约 -5.4。人感觉轻微低头，前方画面并不跟着转。第一遍更小，第二遍由相机快门收住。'])]
    a.L([(-.401,-.015),(.4,-.015)],K,.322)
    note(a,-.391,-.039,('09:12  /  Z  ·  mm' if A else '51:12  /  Rx  ·  °'),3.87,U,'l')
    note(a,.39,-.039,'整联视觉目标    /    禁作控制曲线',3.503,Q,'r')
    rows=jsonread(drive(tag)/'clearance.json')
    x0=-.333;x1=.373;top=-.069;bot=-.158
    lim=(20,-20)if A else (0,-1.4)
    for t in range(11):
        x=x0+(x1-x0)*t/10;a.L([(x,top),(x,bot)],'A-GRID',.2)
        note(a,x,bot-.018,str(t)+(' s' if t==10 else ''),3.38,U)
    def vert(y):return top+(y-lim[0])/(lim[1]-lim[0])*(bot-top)
    for v in ([20,0,-20]if A else [0,-.7,-1.4]):
        y=vert(v)
        note(a,x0-.014,y,str(v),3.53,K,'r')
        a.L([(x0,y),(x1,y)],U,.20,dash=True)
    curve=[(x0+(x1-x0)*i/240,vert(row['m']*(1000 if A else 180/pi)))for i,row in enumerate(rows)]
    a.L(curve,Q,.734)
    for i in [0,24,67,105,123,141,156,230]if A else [0,28,114,175,237]:a.dot(curve[i],.0031,Q,.426,fill=WHITE)
    a.board(notes);a.save()
def skirt(p):
    a=planM(p,7)
    for first in (True,False):
        x=-.196 if first else .196
        tag='T1'if first else 'T2'
        label='导柱组' if first else '转轴组'
        note(a,x,.413,tag+'    /    '+label,5.69,U)
        note(a,x,.382,'前沿截面    ·    活动区位于封闭外饰内',3.617)
        # Y is plotted to the right. Front y=.25 is near centre of detail.
        for yy,zz,w,h,c1 in [(.066,.283,.172,.044,K),(.2285,.1845,.007,.103,Q),(.243,.027,.012,.22,U),(.068,0,.176,.028,K)]:
            a.box(x+yy-.231,zz,w,h,c1,.4,fill={'M-FRAME':WOOL,'M-MOVE':'#F2DBD2','M-IO':PALE}[c1])
        for z in [.074,.099,.124,.149,.174,.199]:
            a.box(x+.024,z-.0055,.008,.011,U,.24)
        for q in [1,-1]if first else [-1]:
            def frame(pt):
                y,z=pt
                if first:return (y+x-.231,z+.019*q)
                y,z=rotate(y,z-.158,q*1.3*pi/180)
                return (x+y-.231,z+.158)
            for y,z,w,h in [(.066,.283,.172,.044),(.2285,.1845,.007,.103)]:
                a.L([frame(v) for v in rectangle(y,z,w,h)],Q,.295,dash=True,close=True)
        a.L([(x-.182,0),(x+.177,0)],'A-DATUM')
        a.dim(.027,.247,x+.136,True,x+.024)
        a.dim(.1845,.2875,x-.100,True,x-.004)
        call(a,(x,.214),(x-.044,.133),'随动内裙',Q)
        call(a,(x+.017,.187),(x+.062,.224),'外罩',U)
        call(a,(x-.136,.296),(x-.082,.354),'上架')
        a.dim(0,.283,x-.156,True,x-.158)
        note(a,x,-.032,'真实搭接按框角最小值复核    /    剖面绘前缘',3.52,U)
        h=jsonread(drive(tag)/'clearance.json')
        for j,(f,n)in enumerate([('side','模型最小侧隙'),('lap','模型最小交叠')]):
            v=min(t[f]for t in h)
            note(a,x+(-.083 if not j else .083),-.088,'%.2f mm'%v,7.95,Q)
            note(a,x+(-.083 if not j else .083),-.116,n,3.81)
        note(a,x,-.153,'241 个位置    /    180–420 帧',3.661,M0)
    a.L([(0,.414),(0,-.156)],'A-GRID')
    a.board([('01    比较边界',['外罩 04、05 固定，内裙 21、23 跟承架一起动。剖面为外缘轮廓。红色虚线为名义极位。前缘和端缘不同，左下数字取四面最小值。','检查恢复了为拍摄拆走的护罩，用各帧实际姿态测外、内层几何。数值是刚性几何间距，不是防夹指标，也没有防夹能力结论。']),
    ('02    外部再隔离',['排演采用外置连续软封套和固定隔离边界的概念。建筑与设备共同处理脚前、椅背、底部和组间封闭，内外两层均不可触达。封套与最终包边待深化，未计入数字间距。','运营前须按适用标准复核可触及性、材料、全行程、惯性余移、故障位及维护状态，验证前使用固定座。']),
    ('03    测试范围',['甲乙共用同一结构的数字副本。横跨两组的躯体、手指、衣带、随身物，柔性变形与碰撞载荷均不在刚体取样结果内。','动画里的分解位、故意剖开的壳件只用于讲解。安装后的维护空间须另行确定。'])]);a.save()

@lru_cache(None)
def motionp():
    return jsonread(TEMP/'gpu/header.json'),np.fromfile(TEMP/'gpu/poses.f32',dtype='<f4')
def moment(shot,d):
    h,body=motionp();z=h['motion'][str(shot)]['channels'];out={}
    for k,n,t,*_ in h['parts']:
        if not t or t not in z or z[t][0]!=1:continue
        r=z[t][1]+16*round(d*12)
        m=body[r:r+16].reshape(4,4)
        out[n]=lambda v,m=m:v@m[:3,:3]+m[3,:3]
    return out
def window(a,k,x=0,off=0):
    v=gaps[k];a.box(x-v['w']*.5,off+v['sill'],v['w'],v['head']-v['sill'],'A-GLAZ',.41,dash=True)
def j1(p):
    a=planM(p,8)
    castcase(a,'J1',shifts=moment(1,7.5),ppm=1207,basic=True,weight=1.37)
    window(a,'V7',.05)
    a.chain([-.2-1.135,-.445,.445,1.335],3.469,False,3.361)
    a.dim(-1.64,1.64,3.195,False,3.19)
    a.dim(.922,2.188,-1.82,True,-1.628)
    a.dim(.25,2.76,1.833,True,1.612)
    a.L([(-1.642,2.188),(1.642,2.188)],'A-DATUM',dash=True)
    note(a,0,3.095,'导轨全长   /   棉衣中心距 694',3.772,U)
    call(a,(1.22,1.964),(1.63,1.688),'04  软手',Q)
    call(a,(1.425,2.317),(1.622,2.51),'横移机',U)
    row(a,[(-.243,2.508),(.139,2.508)],'X   往返',Q,.092)
    note(a,-1.642,2.927,'01:14.5    /    手已翻出',3.653,U,'l')
    for i in range(4):
        x=(i-1.5)*.694+.122
        pathp(a,x,.808,'%02d'%(i+1))
    a.L([(-1.466,.763),(1.466,.763)],K,.336)
    # Profile, side view. The soft hand is an illusion, not a performer.
    for i,t in enumerate([0,6.42,7.25,8.83]):
        x=-1.39+i*.925
        o=moment(1,t)
        castcase(a,'J1',(90,0),(x,-[1.328,1.537,1.441,1.426][i]),shifts=o,part=lambda k,n,c:'Palm'in n,ppm=1897,weight=1.24)
        note(a,x-.262,.376,['翻腕收在衣后','绕领口','两手错开','短臂往里收'][i],3.594,U,'r')
    a.board([('01    用扣住的衣架',['轨道固定在衣库。两条轨道约束滚轮组，闭合带驱动四衣公共横架。仅移动不足一件衣宽，另靠两区窄光和 Q0 偷换。四根固定吊杆伸向顶支座。','01:07 开始时横架在 -231。画面中移至 +131 后略退，末端至 -51。先限速停，再暗回。']),
     ('02    第四件',['末端另有短横臂向衣库后侧折收。两只软手连在衣肩内部的两根短摆臂。低速凸轮或小连杆翻过衣领，右手比另一只迟约 0.19 秒，手套双保险系留。','领子下面的两只空袖不要动。末衣回收靠短臂和遮光，不能同时扫入透明面。底部侧视分解出软手，已错位排开。']),
     ('03    工作口',['V7 前后隔开，衣库不进演员。停用并按维护规程释放储能后，从侧面 S0 检修。顶端无人员操作余量。','静替时用柜内固定的手影和 Q0 空衣影交接。反复被卡或吊点异常，整组停用并封存。'])]);a.save()
def j5(p):
    a=planM(p,9)
    castcase(a,'J5',offset=(-1.15,0),weight=1.35,ppm=1390,basic=True)
    window(a,'V0',-1.15)
    a.dim(-1.89,-.41,3.443,False,3.25)
    a.dim(.52,2.76,-2.143,True,-1.892)
    a.dim(.304,2.996,-.195,True,-.487)
    a.dim(-1.758,-.542,-.092,False,.245)
    a.L([(-2.282,0),(-.253,0)],'A-DATUM')
    note(a,-1.142,3.227,'V0    /    井舱正看',4.046,U)
    x=.796
    for z in (.304,2.996):
        a.dot((x,z),.088,K,.442);a.dot((x,z),.03,U,.372)
        a.L([(x-.259,z),(x+.256,z)],'A-GRID',dash=True)
        a.L([((x+.088*cos(u)),z+.088*sin(u))for u in np.linspace(0,pi,51)if z>2]+[((x+.088*cos(u)),z-.088*sin(u))for u in np.linspace(0,pi,51)if z<2],Q,.88)
    for j in (-1,1):
        a.L([(x+.088*j,.304),(x+.088*j,2.996)],Q,.717)
    a.box(x-.236,.52,.014,2.24,U,.35,fill=PALE)
    a.box(x+.126,.174,.063,2.988,K,.342,fill=WOOL)
    a.L([(x+.074,.196),(x+.239,.196)],U,.308)
    a.arrow([(x-.16,1.152),(x-.16,2.175)],Q,4.45,.731)
    a.arrow([(x+.034,2.175),(x+.034,1.152)],U,4.45,.731)
    a.dim(x-.088,x+.088,3.32,False,3.041)
    call(a,(x,.304),(1.288,.533),'下端张紧与跑偏检查')
    call(a,(x,.984),(1.161,1.03),'空腔，星徽采用平印',Q)
    call(a,(x-.088,2.221),(.492,2.48),'正面',Q)
    call(a,(x+.088,2.395),(1.31,2.656),'遮蔽回程带')
    call(a,(x,2.996),(1.324,3.18),'驱动及单圈基准')
    a.L([(.567,1.631),(.355,1.631),(.396,1.661)],U,.47)
    note(a,.291,1.598,'井舱',3.842,U)
    note(a,.797,3.486,'从东侧看',4.411,U)
    for i,(t,txt)in enumerate([('08:00','暗段上走'),('09:12','星门经过'),('10:26','带停'),('62:57','反向下走'),('63:49','停')]):
        u=2.047;y=2.29-i*.254
        note(a,u,y,t,4.22,Q)
        note(a,u,y-.097,txt,3.46)
    note(a,1.437,-.071,'两滚筒同径的示意带长约 5.94 m，另需适配张紧余量。',3.89,M0)
    a.board([('01    井舱停在原地',['人的前庭感觉由 T1 给出，V0 做方向。带子往上看成下井，原路上井时带子反走。倾听曳引轮方向，星徽只在该看见时才被照亮。','在不透光基布上印砖缝、铁锈和星门，浮雕感来自擦光、前框与压纹。星片、螺栓均不可刚性凸出绕过滚筒。']),
        ('02    如何连续',['轴距 2692，滚筒示意半径 88。上下两端卷景与返回面全罩。接缝放在无图深色区，用非画面侧的标志做圈位反馈。','预演虚拟片节距 264。整卷经过多圈时，粗糙投影遮去重复星徽，或用单独投影叠星。回程丢位以定格剪影代替，不追加倒带追相。']),
        ('03    保护',['运动景片和 X 隔开。工作区 P 清空，先核外罩、跟踪、带边、张紧和停机。跑偏、破带或过载停止，不让卷景决定座椅许可。','T1 静态时仍给完整卷景，卷景停用时仅用暗场井声与 W2。'])]);a.save()
def j6(p):
    a=planM(p,10)
    for i,t in enumerate((0,6.7)):
        x=-1.04 if not i else 1.041
        castcase(a,'J6',shifts=moment(3,t),offset=(x,0),weight=1.266,basic=True)
        window(a,'V1',x)
        a.dim(x-.85,x+.85,2.946,False,2.751)
        note(a,x,3.084,['01    洗印底片    /   26:38','02    首次看见全身    /   26:44.7'][i],4.463,U)
        note(a,x,.343,['11 片各绕中心轴。片距 182。','先把下端提起，最后收成一叠。'][i],3.6)
        if not i:
            a.dim(.69,2.51,-2.052,True,-1.92)
            a.dim(.69,.872,-1.778,True,-1.894)
        else:
            a.dim(2.337,2.727,2.061,True,1.907)
            for j in range(2):a.arrow([(x+(2*j-1)*.674,.874),(x+(2*j-1)*.674,2.14)],Q,4.085,.632)
            note(a,x,1.381,'M    /    头先低下来',4.543,Q)
    for j,v in enumerate((5,23,84,84,14)):
        x=-1.602+.805*j;y=.186
        for i in range(2):
            zz=y-(.039 if j==3 else .182)*i
            a.L([(x+u,zz+z)for u,z in [rotate(y0,z0,rad)for y0,z0 in rectangle(-.009,-.092,.018,.184)for rad in [v*pi/180]]],K,.31,close=True,fill=WOOL)
            a.dot((x,zz),.019,Q,.414,WHITE)
        note(a,x+.134,.11,['投影  5°','错缝  23°','翻平  84°','收束','回合  14°'][j],3.62,U,'l')
        if j<4:a.arrow([(x+.422,.112),(x+.611,.112)],Q,3.33)
    a.board([('01    两个动作分开',['一套双侧同轴卷带控制升降，另一组梯带控制片角。每片有软边，全部约束在两侧封闭导框里。置于隔景后，任何表演者不得站入升降区。','先在放到底的位置把叶片旋至接近平行视线。复核片角和双边位置后再提，回放相反，确认到下停才合片。']),
     ('02    注意片距',['画面中 11 片，单片宽约 1700，弦长 184。收起后中心距只按 39 显示，轴端直径约 38。实装改薄片、错开端部导向，留出经复核的顶箱和容差。','头部遮框是固定景。上端实物堆叠与景框要错层布置，不能照搬穿过景框的动画。叶尖做软封边与叠边，杜绝互撞。']),
     ('03    视线接力',['开幅内的铝盔在 K 侧独立地标，先暗后显。两动作延迟时，先淡出底片，配合远处金属摩擦。','收束失败保持当下状态，换 Q1 高反差剪影，不让演员把卡住的叶片推开。'])]);a.save()
def j3(p):
    a=planM(p,11)
    castcase(a,'J3 B04',weight=1.261,ppm=1815,basic=True)
    a.dim(-.9,.9,1.087,False,.97)
    a.chain([0,.438,.647],-1.093,True,-.922)
    a.L([(-1.351,0),(1.318,0)],'A-DATUM',dash=True)
    a.arrow([(-.505,.765),(-.505,.68)],Q)
    a.arrow([(.142,.765),(.142,.68)],Q)
    call(a,(.621,.703),(.83,.811),'B04',U)
    call(a,(-.56,.39),(-1.153,.249),'台内偏心轮',Q)
    note(a,-1.122,.993,'01    入场时',4.169,U)
    a.box(-.949,.25,1.89,.714,'A-GLAZ',dash=True)
    note(a,.006,.058,'虚线标 V3 窗槛    /    全程空床',3.73)
    castcase(a,'J3 B04',shifts=moment(4,4.02),offset=(0,-1.072),weight=1.282,basic=True,ppm=1930)
    a.dim(.562-1.072,.647-1.072,-1.047,True,-.87)
    a.L([(-.859,-.425),(.859,-.425)],Q,.378,dash=True)
    a.L([(-1.351,-1.072),(1.318,-1.072)],'A-DATUM')
    note(a,-1.154,-.175,'02    26:42',4.16,U)
    call(a,(.28,-.496),(.576,-.286),'床面退进阴影',Q)
    # Section through the tray, deliberately separated on page from the bed.
    a.L([(1.009,-1.038),(1.424,-1.038)],M0,.354)
    for j in range(2):
        x=1.217;t=-.754+.261*j
        a.box(x-.158,t+.031,.316,.039,U,.341,fill=WOOL)
        for v in (-1,1):a.L([(x+.122*v,t+.032),(x+.122*v,t-.09)],K,.479)
        a.dot((x,t+.023*j-.022),.051,K,.33)
        a.dot((x,t-.012),.013,Q,.37)
        a.L([(x-.051,t-.018),(x,t-.012),(x+.052,t+.009)],Q,.382)
        note(a,x,t-.128,'上托'if j else '放低',3.653,Q)
    note(a,1.209,-.981,'偏心原理   /   示意',3.58)
    a.board([('01    影子先走',['支脚和外框固定，床褥内一块有导向的浮板承托软包。下方两点用同轴偏心轮和滚子驱动。支承逐渐让位，看似有人坐下，复位靠原轴送回。禁止放真人。','全宽软包在预演中缩到原高约 47%。实景只动中段并留面套的余褶。演示的缩放并非泡棉压缩试验。']),
     ('02    床头的手',['B04 与面套各有藏在床后的短牵引。轮上另一路低速拉带让枕边错开约一掌宽，松带由限程软回拉收齐。动作面与演员手分层。','贯通版和北侧版的手停在床后独立软边，不能触摸浮板。内循环改用 Q2L 帘面手影。只让观众看到手和枕沿接上。']),
     ('03    节奏与静替',['26:38 保留一口气，约 26:39.3 才开始压，26:42 达到最深，26:43 退压。26:54 前查平稳。','滑枕未回位停用整床，手影按原拍把影子拉回来。演员不进机构下方处理。'])]);a.save()
def j4(p):
    a=planM(p,12)
    castcase(a,'J4',shifts=moment(5,7.63),offset=(0,0),ppm=1500,basic=True,weight=1.411)
    window(a,'V2',.003)
    a.dim(-1.434,1.434,2.848,False,2.704)
    a.dim(-1.17,1.17,1.324,False,1.129)
    a.dim(.804,1.117,-1.057,True,-1.116)
    a.dim(.52,2.76,1.677,True,1.525)
    a.dim(.545,2.70,-1.677,True,-1.432)
    note(a,0,1.983,'34:26      /      V 自行撤身',5.383,U)
    note(a,0,1.81,'窗后留空。无钢索，无真人被拖过风网。',4.195,K)
    call(a,(.356,.913),(.79,1.188),'灰布留在网前',Q)
    x0=-1.442;v=.093
    for i,t in enumerate((0,3.8,5.74,6.36,7.86)):
        x=x0+i*.724
        castcase(a,'J4',(90,0),(x,-.78),shifts=moment(5,t),part=lambda k,n,c:n=='J4-Grate',weight=1.27,ppm=1950)
        a.L([(x+.034,.015),(x+.034,.37)],'A-GRID',dash=True)
        a.dot((x+.034,.024),.025,Q,.37,WHITE)
        note(a,x,-.116,['藏布','轻动','最大画面','回弹','挂住'][i],3.74)
        note(a,x,.418,'+%.2f s'%t,3.546,U)
        if i<4:a.arrow([(x+.314,.128),(x+.57,.128)],Q)
    a.board([('01    谁在拉谁',['先看手到衣领，遮光时 V 自己向后蹲退，接住自己的重心。L 错位抓的是另一段空袖。V 不穿过软网，身上不挂任何牵引。','J4 的网是柔软仿金属织带，背后完全封边。实际通风另设系统，这片景网不能作为通风口的安全屏障。']),
      ('02    现场可做的部分',['道具网下边柔铰固定，背后独立短臂只带网和备份布片。软限位与阻尼限制回摆。镜头里大角度只是网的有效挠曲，现场可只动中段。','灰围巾有两段。实物随演员自行松开，复制件预藏在网槽。短带松开后复制件落在网前。保持和阿妮亚领口的芥黄色不同。']),
      ('03    隔开人和景',['先确认演员退出，再给网动。窗口后设物理隔面，让表演者动作只与网影叠合。需要演员靠近时锁住活动件改用手影。','网不动或灰布释放失败，留一截固定备份布，加 F27 短音并让光往左下方走。不得跨窗补救。'])]);a.save()
def j2(p):
    a=planM(p,13)
    castcase(a,'J2',(-90,0),weight=1.31,ppm=1582,basic=True)
    window(a,'V4')
    a.dim(-1.68,1.68,3.376,False,3.241)
    a.dim(-1.595,1.595,-.028,False,.155)
    a.dim(.25,2.76,-1.866,True,-1.643)
    a.dim(.21,2.79,1.983,True,1.61)
    a.box(-1.567,.211,3.134,2.579,U,.433,dash=True)
    for i in range(12):
        y=2.767-.106*(i+1)
        a.box(-1.55,y,3.1,.098,Q,.289,fill='#F7EFEB'if i%2 else WHITE)
    a.box(-1.573,1.421,3.146,.072,Q,.59,fill=WOOL)
    note(a,0,2.176,'J2  /  闸卷落下约一半    ·    条纹为印刷表面',4.846,Q)
    a.arrow([(-1.22,1.347),(-1.22,.442)],Q,4.018,.644)
    a.arrow([(1.22,1.347),(1.22,.442)],Q,4.018,.644)
    note(a,0,.971,'表演面在两侧固定透板之外',5.161,U)
    note(a,0,.744,'V4    /    观众看向东',3.977)
    for i,(t,st)in enumerate([('44:00','仅白幕'),('46:57','收白幕'),('59:12','申请'),('59:20','静止')]):
        y=2.853-i*.70;note(a,2.295,y,t,3.94,Q);note(a,2.295,y-.123,st,3.686)
    note(a,0,-.199,'V4 是舞台隔景窗，观众、设备和演员出入均不穿幕槽。',4.16,U)
    a.board([('01    两卷独立',['白卷用半透影材，闸卷用轻质消光印花层，深浅横格做出金属层压感。两者都在封闭夹层里。滚筒、边导、收边和看得见的假电机分开。','图中一半高度展示横格。预演以缩放表现收卷，实景纹理应自上而下逐条进入。不要使用真实重型金属帘。']),
      ('02    两张脸',['46:49 申请，46:57 收白卷，显出实景。59:08 再核两侧，59:12 申请闸卷，风门声先走。人员与装置由两片固定透明面隔开。','白卷上位未证实，闸卷保持。任何防护异常，闸不能靠演员示意继续。光学替代保留相同上下遮蔽。']),
      ('03    余量',['V4 名义宽 3280。卷材名义宽约 3135。两侧差口安排固定黑边及内导槽。上部罩箱与顶支架需结合声学、材料卷径和维护方式复核。','落至下沿仍在夹层里。绝不经过玩家、演员或疏散口。两卷的分层见 M14。'])]);a.save()
def twin(p):
    a=planM(p,14)
    note(a,-.387,.532,'A    /    上箱避让   ·   地面以上 2 700 附近',3.968,K,'l')
    note(a,.048,.532,'B    /    双掌的视线错位   ·   水平剖面',3.967,K,'l')
    # separate origins in one sheet, headbox in elevation and the hands in plan
    px=-.244;off=-2.731
    a.box(px-.155,.017,.335,.49,K,.485)
    for y,h,r,lbl,direc,k in [(.062,2.866,.071,'白卷',1,U),(-.045,3.05,.074,'闸卷',-1,Q)]:
        a.dot((px+y,h+off),r,k,.576,fill=PALE if k==U else'#F5E4DE')
        a.dot((px+y,h+off),.018,k,.333,fill=WHITE)
        a.L([(px+y-.095,h+off),(px+y+.09,h+off)],'A-GRID',dash=True)
        a.L([(px+y,h+off-.1),(px+y,h+off+.1)],'A-GRID',dash=True)
        a.L([(px+y+r*direc,h+off),(px+y+r*direc,h+off-.102),(px+(.045 if k==U else -.062),h+off-.139),(px+(.045 if k==U else -.062),-.155)],k,.712)
        a.dot((px+(.045 if k==U else -.062),h+off-.139),.01,k,.49,WHITE)
        note(a,px+y,h+off+.035,lbl,3.808,k)
    for xx in (px-.136,px+.148):a.box(xx,-.156,.011,.200,'A-GLAZ',.34,fill=PALE)
    a.dim(-.136+px,.148+px,-.197,False,-.157)
    a.dim(.017,.507,px-.205,True,px-.155)
    a.dim(px-.155,px+.18,.453,False,.427)
    note(a,-.222,.488,'宽度沿纵深    /    罩体预留',3.509,U)
    note(a,-.372,-.106,'西',3.494)
    note(a,-.095,-.106,'东',3.494)
    a.L([(0,-.172),(0,.542)],'A-GRID')
    for i,x in enumerate((.202,.486)):
        a.box(x,-.043,.011,.47,'A-GLAZ',.447,fill=PALE)
        a.box(x-.013,-.048,.038,.034,K,.356,fill=WOOL)
        a.box(x-.013,.405,.038,.034,K,.356,fill=WOOL)
        note(a,x,.466,['外片','内片'][i],3.697)
    for x,txt,k in [(.275,'闸材',Q),(.382,'白幕',U)]:
        a.L([(x,-.022),(x,.417)],k,.68,dash=k==U)
        note(a,x,.086,txt,3.618,k)
    a.L([(.024,.183),(.61,.183)],'A-DATUM',dash=True)
    a.arrow([(.047,.183),(.175,.183)],Q,4.113,.61)
    a.arrow([(.619,.183),(.523,.183)],U,4.113,.61)
    for x,k in [(.184,Q),(.518,U)]:
        a.box(x-.011,.11,.022,.145,k,.556,fill=WHITE)
        a.dot((x,.183),.008,k,.38)
    for x,label,k in [(.104,'N / 姐姐',Q),(.346,'夹层无人',K),(.558,'L / 妹妹',U)]:note(a,x,.314,label,3.925,k)
    a.dim(.202,.486,-.086,False,-.047)
    note(a,.34,-.137,'手势对齐窗上的反光点。两只手均在板外。',3.771,U)
    note(a,.34,-.197,'示意错开手位以看清层次，面距按视差和现场样片调整。',3.367,K)
    a.board([('01    卷轴布置原则',['两轴前后错层。图中为演示罩体可容纳两卷的名义空间。白卷从较低轴向内出带，闸卷应绕开白卷，从更靠西侧独立垂下。','以芯半径 60、料厚 0.6、长度 3000 作卷径试算，满卷半径约 64.6。未含接头、跑偏、伸缩公差和张力。图上预留更大的包络。']),
      ('02    固定透板',['能碰到的只有固定片的外表面。外层在 V4 框，另一层单独装在 T 侧。要求结构工程核实面板、边缘、防坠、检修门与光学反射。','两片厚度只表示层次。透板间约 284 为示意间距，手势按视线做微调。侧视差较大时，让手掌轮廓相互追随。']),
      ('03    现场处理',['屏蔽幕材处于两片之间，任何人不进入。侧照保留近手，远手走光先暗，隔断发生在画面里。','若净空间容不下两卷，应整套改成固定片夹静止纱幕的投影遮蔽。不能减少任何一层隔离来换取运动。'])]);a.save()

def runall():
    from pypdf import PdfReader
    p=Page(MD/'机械原理与分解_A2.pdf','机械原理与分解',*A2)
    for id in ['T1','T2']:
        elev(p,id);exp(p,id);pulse(p,id)
    for f in [skirt,j1,j5,j6,j3,j4,j2,twin]:f(p)
    p.done()
    f=PdfReader(p.path);assert len(f.pages)==len(f.outline)==14
    aud=sheetcheck(DX)
    savej(TEMP/'mechcheck.json',aud)
    assert len(aud)==14 and not any(x['repairs']for x in aud)
    print('SHEETS',len(aud),sum(x['dimensions']for x in aud),sum(x['entities']for x in aud))
    csvfile(MD/'机械图号索引.csv','图号 名称 比例 文件'.split(),[
      ['M%02d'%i,q[0],'1 : %s'%q[2],aud[i-1]['sheet']]for i,q in enumerate(titles,1)])
    rows=[];tests=[]
    for tag in ('T1','T2'):
        h=jsonread(drive(tag)/'header.json')
        for code,label in sorted(h['pieces'].items()):
            n=code[-2:]
            kind='直线随动'if tag=='T1'else'绕通轴随动'
            if n=='09':kind='末级输入'
            elif n=='10':kind='丝杠随轮旋转'if tag=='T1'else'输出到通轴'
            elif int(n)<20:kind='固定'
            rows.append([tag,code,label,kind,'随动隔离'if n in ('21','23')else '固定外罩'if n in ('04','05')else'','机电演示_'+tag+'.blend'])
        for r in jsonread(drive(tag)/'clearance.json'):
            tests.append([tag,r['f'],round((r['f']-180)/24,5),round(1000*r['m']if tag=='T1'else r['m']*180/pi,5),'mm'if tag=='T1'else '°',round(r['side'],4),round(r['lap'],4),len(r['hits'])])
    csvfile(MD/'两套详模部件.csv','机型 部件 含义 名义运动 罩件 文件'.split(),rows)
    csvfile(MD/'十秒刚体取样.csv','机型 帧 相对秒 视觉目标 单位 侧向余隙mm 竖向交叠mm 所检跨组相交对'.split(),tests)
if __name__=='__main__':runall()
