"""Scenic leaves and four consecutive transfers. Plot units in metres."""
from sheets import *
from portals import pivots,tip,state,hand,slots,clock
from circulation import interp,combined,geom,mm
from shapely.geometry import LineString,box
D=DEPT['03']
def arc(a,k,frac=1,show=True,mapxy=lambda x,y:(x,y)):
    for p in pivots(k):
        x,y=mapxy(*p['origin'])
        u,v=mapxy(*tip(p,frac))
        if show:
            a.L(x,y,*mapxy(*tip(p,0)),'DIMS',muted,.18,[1.5,.7])
            pts=[mapxy(*tip(p,i/36)) for i in range(37)]
            for r,s in zip(pts,pts[1:]):a.L(*r,*s,'DOOR',gold,lw=.25)
        # Explicit rectangular reserve in the DXF, including 24 mm half-thickness.
        ax=(u-x)/p['span'];ay=(v-y)/p['span'];sg=.024
        corners=[(i+ax*r-ay*w,j+ay*r+ax*w) for i,j,r,w in [(x,y,-sg,-sg),(x,y,-sg,sg),(u,v,sg,sg),(u,v,sg,-sg)]]
        fc=rust if show else muted
        for r,s in zip(corners,corners[1:]+corners[:1]):a.L(*r,*s,'DOOR',fc,.27)
        a.C(x,y,.032,'DOOR',white,fc)
def floor(c):
    a=Plot(c,dxfdoc());a.head('A14','内门扇区与摆向','D  +  S    /    MANUAL LEAVES')
    a.shell(True,False);a.setplan(True)
    for k,(name,x,y,u,v) in rooms.items():
        if k!='K':a.T((x+u)/2,(y+v)/2+.134,k+'   '+name,h=.164,code=k,c=muted)
    a.T(7.5,5.,'K    /    过街与演出分时，扇在房内','ROUTE',.156,code='K    /    SWING INTO ROOMS')
    for k in hand:
        x,y,w,_=doors[k]
        arc(a,k)
        a.T(x,y-.244 if y<5 and k.startswith('S') else y+.242 if k.startswith('S') else y,k,'ID',.138,c=ink,back=bg)
    for k,pt,v,side in [('P04',(1.087,3.318),(.714,3.78),1),('P17',(14.337,2.126),(14.5,3.615),-1)]:
        p,q=pt
        if k=='P17':p,q=(13.909,1.929)
        else:p,q=(1.055,2.346)
        a.L(p,q,*v,'DIMS',rust,.33)
        a.C(*v,.077,'POINTS',white,rust)
        cap=k+('    42' if k=='P04' else '    45')
        a.T(p,q,cap,'CAST',.154,c=rust,back=bg)
    for code,(x,y,w,d) in doors.items():
        if code in hand:continue
        a.T(x,y,code,'DOOR',.118,back=white)
    a.txt(28,355,'01    /    铰点、开位、收位与 90° 扇区叠画。内门均向房内让出。画在一起用于比较包络。',4.1,ink,'CB')
    a.txt(28,346,'双扇 D　 1 004        S3 / S4 / S5　 1 040        S1 / S6　 980        均为扣除本图扇厚与示意铰轴后的平面尺寸，五金未定。',3.65,muted)
    a.txt(91,61,'S1 与 P04 的角部只余 42，S3 与 P17 只余 45。两处须先放大样验侧封与手位。',3.77,rust,'CB')
    a.side([('01   门在何处',['D12、D23、D56 为东西向通口，扇向东。D45 向西。双扇按同宽示意，每侧轴心到前缘圆心 501。厅内工作人员先清扇区，确认保持开位，领队才通行。','S1、S2、S3 向南。S4、S5、S6 向北。S3 西轴，其余东轴。S2 与 S6 在本场次中合位，无剧情过人动作。均不得设置剧情锁。']),
    ('02   限制与试样',['门扇厚暂按 48，纵向端头按圆角包络。门缝、隔声条、门头、实装铰链、闭门回力、定位件、密封和把手另试。尺寸只作图上核对，不代表可批准净宽。','S5 东轴避开 D56。柜门 P04、P17 固定合位，角部不堆东西。双扇中央和铰轴侧都须复核夹手与照看。人员可随时退出，任何帘布都不能侵占通道。']),
    ('03   调用与隔声',['门侧交接表共 12 次。正式通行按现场完成状态，收门晚于声点时跟人顺延。S3 与 S4 只有 B 过街才一起开。门上闪回光另用朝地的切光，不借外场真光。','内门道具不关联载人设备。外门仍以 A01 外开与实际建筑审查为准。A15 另看人、门和身后转角。'])])
    a.save(D/'A14_swing.dxf')
def transfer(c):
    a=Plot(c,dxfdoc(),x=26,y=54,k=40)
    a.head('A15','四处转角，七人场','PASSAGES    /    07 PEOPLE','1 : 25')
    pp,mapping=combined(7)
    # x, y, sheet offset and time for a 4.9 m by 3.3 m crop.
    stages=[('0849',2.94,.695,0,4.126,'01   末人走直，等扇收好再转','D12 · R1 / R2'),
            ('1811',8.872,.68,5.277,4.126,'02   警察先到台边，留出门后位置','D23 · R2 / R3'),
            ('3429',3.96,5.384,0,0,'03   警察向西，东轴向舱内开','S5 · K / R5'),
            ('5144',2.085,6.223,5.277,0,'04   后排进门后再分散','D56 · R5 / R6')]
    for seq,(time,x,y,i,j,cap,sub) in enumerate(stages):
        t=clock(time);u,v=x+4.90,y+3.30
        def trans(px,py):return px-x+i,py-y+j
        def crop(l,b,r,h,layer,fill):
            m,n=max(x,l),max(y,b);w,z=min(u,r)-m,min(v,h)-n
            if w>0 and z>0:a.B(*trans(m,n),w,z,layer,fill,muted,.26)
        a.B(i,j,4.9,3.3,'SECTION',bg)
        a.T(i,j+3.568,cap,h=.104,align='l',code=sub.replace('·','/'))
        a.T(i+4.9,j+3.56,mm(t),h=.129,c=rust,align='r')
        a.T(i,j-.167,'X '+str(round(x*1000))+'     Y '+str(round(y*1000))+'      /      '+sub,h=.078,c=muted,align='l')
        for _,l,b,r,h,th in walls:
            vert=l==r;f=th/2 if vert else 0;g=0 if vert else th/2
            crop(l-f,b-g,r+f,h+g,'WALL',muted)
        for l,b,w,_ in windows.values():crop(l-w/2,b-.065,l+w/2,b+.065,'GLAZING',sea)
        for code,g in geom.items():
            if code=='墙窗':continue
            l,b,r,h=g.bounds;crop(l,b,r,h,'SET','#dde5db')
            z1,z2=(max(x,l)+min(u,r))/2,(max(y,b)+min(v,h))/2
            if min(u,r)-max(x,l)>.34 and min(v,h)-max(y,b)>.23:
                a.T(*trans(z1,z2),code,'DIMS',.078)
        for k in hand:
            p,q,w,_=doors[k]
            if x+.03<=p<=u-.03 and y+.03<=q<=v-.03:
                if k!=sub.split()[0] and (q-y<1.2 or v-q<1.2 or p-x<1 or u-p<1):continue
                m,frac=state(k,t)
                arc(a,k,frac,True,trans)
        visible=box(x+.07,y+.07,u-.07,v-.07)
        markers=[]
        for key,r in pp.items():
            pt=interp(t,r['p'])
            if not pt or not (x+.08<pt[0]<u-.08 and y+.08<pt[1]<v-.08):continue
            center=trans(*pt);name=r['actor']
            co={'A':petrol,'B':'#1b61a0'}.get(name[0],rust)
            data=[pt]+[row[1:]for row in r['p'] if t<row[0]<t+9]
            endpoint=interp(t+9,r['p'])
            if endpoint:data.append(endpoint)
            for prev,end in zip(data,data[1:]):
                if math.dist(prev,end)<.06:continue
                piece=LineString([prev,end]).intersection(visible)
                if piece.length>.001:
                    a.L(*trans(*piece.coords[0]),*trans(*piece.coords[-1]),'ROUTE',co,.61,[2,1])
                    a.C(*trans(*piece.coords[-1]),.027,'POINTS',co,co)
            markers.append((center,co,name))
        for center,co,name in markers:
            a.C(*center,.144,'CAST',co,co);a.T(*center,name,h=.094,c=white)
    a.side([('01   图例与时点',['取开灯排练中四个时刻。每一格独立，左下角写全场基准坐标。绿色 A 线，蓝色 B 线，红色演职，虚线为此后 9 秒内名义的位移。演员和玩家标记为缩小符号。','右侧一格只看到警察的一部分走线。B 先向南转，再沿调度台站定。A 直行。开扇在前，末人报清后收回。']),
    ('02   手势给谁看',['08:49 先把座 1 的末人向前送到 X 5708，门扇合位后再向西回。不要让人贴着打开的南扇去找座椅。','34:29 警察贴西接人。跟尾直进，34:38 收到过门确认后，D45 与 S5 再各自行事。51:44 后排由门内拐向北侧，教授最后过。']),
    ('03   读数边界',['扫区按弧段含边厚。移动期间把整个四分之一扇区都留空，保持阶段只画定位扇。转轴、扇外缘及门侧员实际站位仍须测量。','看全程人员调度与内门扇逐段抽查。门外建筑、人实际体型及遮光、设备箱、独立应急照明另核。'])])
    a.save(D/'A15_corners.dxf')
def interior(cv):
    for fn in (floor,transfer):
        Paper(cv).next();fn(cv)
if __name__=='__main__':
    cv=document(BUILD/'doors.pdf');floor(cv);Paper(cv).next();transfer(cv);cv.showPage();cv.save()

