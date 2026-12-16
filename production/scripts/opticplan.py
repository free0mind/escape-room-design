"""A16  |  functional coordinates in the same ground plan as A01."""
from sheets import *
from lighting import sites
def optical_sheet(cv):
    cv.showPage();cv.scale(mm,mm)
    a=Plot(cv,dxfdoc());a.head('A16','演出光区与截光方向','OPTICAL MASKS   /   37 GROUPS')
    groups=sites()
    a.shell(True,False);a.setplan(True)
    a.T(5.56,11.31,'01   局部焦点    /    02   通行层独立    /    03   演出压光',h=.161,code='01   FOCUS     /     02   INDEPENDENT WAYFINDING    /    03   SHAPERS')
    def optical(k,x,y,v,z):
        a.L(x,y,v,z,k,dash=[1.8,1])
        t=math.atan2(z-y,v-x)
        for p in [-.52,.52]:a.L(v,z,v-.16*math.cos(t+p),z-.16*math.sin(t+p),k)
    for n,p in groups.items():
        if p['ref_m'] is None:continue
        x,y,z=p['ref_m'];cls=p['kind']
        c={'媒体面':'MEDIA','上方':'LIGHT','地面参考':'EGRESS','廊侧':'FX','室内':'FX','道具内':'ELEC','边界':'EGRESS'}[cls]
        # Coverage symbols refer to a receiving plane or a set of shutters, not fixture envelopes.
        s=1 if y<5 else -1
        dx,dy=.38,0
        if n.startswith('RIM'):
            t=windows['V'+n[-1]][0]
            optical(c,x,y,t,5-.09*s)
            dx,dy=.38,.15*s
        if n.startswith('SIL'):
            t=windows['V'+n[-1]][0]
            optical(c,x,y,t,y+.36*s)
            dx,dy=-.03,-.23*s
        if n.startswith('LX'):
            dx,dy=-.31,0
        if n.startswith('TAB'):dx,dy=0,.31*s
        if n.startswith('EDGE'):dx,dy=-.42,0
        if n in ['EDGE6','EDGE4']:dx=.435
        if n=='EDGE6':dy=-.23
        if n in ['EDGE2','EDGE5']:dx,dy=0,.225*s
        if n in ['TAB5','EDGE1']:dx,dy=-.41,-.06
        if n=='TAB6':dx,dy=.45,0
        if n in ['G2','G5','G6V']:dx,dy=.27,-.29*s
        if n=='P14':dx,dy=.36,0
        if n=='KE':dx,dy=.23,0
        if n=='KW':dx,dy=-.25,0
        if n=='OUT':dx,dy=-.24,-.25
        if n in ['KW','KE']:
            a.L(x,y-.53,x,y+.53,'EGRESS',lw=.47,dash=[1,2])
        if c in ['LIGHT','FX']:
            a.C(x,y,.091,c,white);a.L(x-.042,y,x+.042,y,c);a.L(x,y-.042,x,y+.042,c)
        elif c=='EGRESS':a.B(x-.061,y-.055,.122,.11,c,white)
        else:a.C(x,y,.076,c,layers[c][1])
        a.T(x+dx,y+dy,n,c,.135,back=white)
    for k in range(1,7):
        mx,my=mids['R'+str(k)]
        a.T(mx+.2,my,'R'+str(k),h=.191,c=muted)
    a.T(2.05,5,'K     /     23:00     +     33:30',h=.136,c=muted)
    a.T(10.69,5,'K   /   A + B',h=.123,c=muted)
    a.L(5.64,5.23,14.06,5.23,'EGRESS',lw=.36,dash=[3,2])
    for x,tag,cap,ly in [(1.45,'LX','顶面局部','LIGHT'),(4.07,'TAB','道具表盘','ELEC'),(6.90,'SIL + RIM','窗沿与廊侧','FX'),(11.61,'P / G','画面','MEDIA'),(13.84,'EDGE + K','补光','EGRESS')]:
        a.T(x,10.84,tag,ly,.156);a.T(x,10.53,cap,ly,.13,code={'LX':'OVERHEAD','TAB':'DIALS','SIL + RIM':'VIEWS','P / G':'SCREENS','EDGE + K':'EDGES'}[tag])
    a.side([('01   坐标用途',['共 37 组，图上 36 个参照点。手电 H5 随人，未画。每组代指一项功能，可含数个预切光区。图示方向为切向目标，不代表真实光锥和数量。','LX 与 A04 同位。TAB 取道具中心。EDGE、KE、KW 取照到的面。OUT 在 E6 外。完整 XYZ 见演出灯组表。']),
    ('02   间接观察',['RIM 在廊上方切光，遮板封住对窗。SIL 只照固定框。先藏好助理、套装接头、换景缝和屏幕倒影，再看后排能否读懂手势。','V3 与 V4 分时切换，禁对向互照。V5 两人隔位不追光。V6 接袖压住支点。灯具、罩和线槽不得占通行净宽、净高或装具包络。']),
    ('03   过街与退场',['23:00 与 33:30 过廊前复核所有窗暗，先开连续通行层，按队尾过清复核。绿线为补光位置。基础通行、疏散指示与应急照明另行独立。','演出光表含 171 次提示，均跟现场。Blender 里的发光体含虚拟反射，不按模型能量配灯。此页不作施工放样或配电设计。'])])
    a.save(DEPT['03']/'A16_light.dxf')

