from sheets import *
from score import table
from shapely.geometry import Point,Polygon,LineString,box as polygon
from shapely.ops import unary_union
D=DEPT['03']
def fmt(k):return str(round(1000*k))
def label(r):return r+'  '+rooms[r][0]
def archpages():
    cv=document(D/'ST12_空间图册.pdf',title='十二号站 · 方案设计图集')
    a=Plot(cv,dxfdoc());a.head('A01','基准平面与洞口','SHELL   /   OPENINGS')
    a.shell()
    for x,u in zip(X,X[1:]):a.dim(x,u,10.49)
    a.dim(0,15,10.99)
    for y,v in zip([0,4.2,5.8],[4.2,5.8,10]):a.dim(y,v,-.75,True)
    a.dim(0,10,-1.19,True)
    for r,(x,y) in mids.items():
        nm,x1,y1,x2,y2=rooms[r];w=x2-x1;d=y2-y1
        if r=='K':
            a.T(x,y,'K   检修廊    /    1 460 净宽',h=.195,code='K   SERVICE 1460 CLEAR')
        else:
            a.T(x,y+.18,label(r),h=.237,code=r)
            a.T(x,y-.16,f'{w:.1f} x {d:.1f} m    {w*d:.2f} m²',h=.141,c=muted)
    a.side([('01   场地假设',['首层独立矩形，15 000 × 10 000，轴线分区总计 150 m²。净高按 3 400 预留，外围须另有合法开放接应面。','南北两排各 63 m²，K 轴线区 24 m²。轴线面积包含墙厚，不能作为可站立净面积。外墙 160，内隔断 140，仅作占位。']),
    ('02   通行图例',['E1–E6 每间各有直出平开门，W0 / E0 为检修廊两端外开，洞宽 1 460。图示开启扇，门外回旋空间、净宽、开启力、五金需实测。','D 为房间转场，S 为检修与跨廊。内门按无锁通口简记，详 A14、A15。演出用隔声遮光层须深化，过人时让开，绝不遮挡出口。V 为演出观察窗。']),
    ('03   设计限制',['不把 K 计入任何房间的唯一疏散路线。门外接应面、候场、监控值班、机房、更衣、卫生间不在本主题 150 m² 内。','实际场地若无周边通行面，须重排外门与疏散空间后再深化。坐标见洞口表。'])])
    a.save(D/'A01_shell.dxf');a.next()
    a=Plot(cv,dxfdoc());a.head('A02','实景与设备占地','SET   /   FOOTPRINTS')
    a.shell(ids=True);a.setplan()
    for r,(x,y) in mids.items():
        if r=='K':continue
        a.T(x,y+(.41 if y<5 else -.31),label(r),h=.176,code=r)
    for x,y,n in [(2.68,1.13,'P02/03/07'),(12.45,1.24,'P14/15/30'),(13.72,8.84,'P22/24'),(2.65,8.76,'P26/29'),(12.29,8.42,'P31')]:
        a.T(x,y,n,h=.124)
    for i in [2,5]:
        y=1.02 if i==2 else 8.98
        a.dim(8.8,10.13,y+(.68 if i==2 else -.84))
    a.T(7.5,5,'K   /   窗后借位区     一次只启用一面',h=.176,code='K    ONE VIEW AT A TIME')
    a.side([('01   组件与标记',['P = 实景道具，G = 景窗与戏内机关，T = 乘坐模块。小件定位见资产坐标表，顶置件见 A04。','观察口的透明防护面与机械护罩相互独立。遮光层、反光片、拟音件不得侵入两侧通路。']),
    ('02   两组运动座架',['R2 面北，R5 面南。每舱 3+3 个分组运动席，另设 F 固定席。运动区域与通行区域分状态使用。','F 东侧至隔墙设计空档 1 330，须扣除饰面、外露件与门扇实测。T1 / T2 不同向运动。一个三联组可以整组不动。']),
    ('03   陈设与净空',['R3 + R4 隔 K 相对，现场双线观看之间必须有实测不透视的隔层。演区相互错时，严禁把临时活动布景铺在通道。','符号仅画投影。零件、服装外廓、观众站位和收纳路径须实地放线。'])])
    a.save(D/'A02_set.dxf');a.next()
    a=Plot(cv,dxfdoc());a.head('A03','两组动线与直出方向','SHOW   /   EXIT')
    a.shell(True,False);a.setplan(True)
    common=[(1.02,-.28),(1.02,1.34),(2.27,2.65),(5.51,2.65),(7.0,2.12),(8.58,2.65),(10.8,2.65),(12.23,2.34)]
    A=[(12.23,2.34),(11.59,1.68),(13.72,1.87),(13.93,2.42),(14.06,4.83),(5.64,4.83),(5.64,6.55),(6.66,7.39)]
    B=[(12.23,2.34),(13.94,2.68),(14.01,4.2),(14.01,5.8),(13.97,7.61),(12.36,8.00),(11.06,7.39),(8.72,7.39),(6.66,7.39)]
    finish=[(6.66,7.39),(4.11,7.39),(2.47,7.85),(1.33,8.52),(-.34,8.52)]
    a.path(common,interval=3);a.path(B,'B_LINE',3);a.path(A,'A_LINE',3);a.path(finish,interval=3)
    for x,y,n in [(12.23,2.34,'01'),(6.66,7.39,'02')]:
        a.C(x,y,.23,'ROUTE',ink);a.T(x,y,n,h=.155,c=white)
    for x,y,n in [(2.42,3.3,'R1 / 00:00'),(7.42,3.47,'R2 / 09:00'),(11.94,3.22,'R3 / 19:00'),(11.98,6.63,'B / 23:00'),(7.65,6.63,'R5 / 35:30'),(2.34,7.14,'R6 / 52:00'),(9.32,5.18,'A / 33:30  <')]:
        a.T(x,y,n,h=.144,back=white)
    for key,(x,y,width,side) in doors.items():
        if key[0] not in 'EW':continue
        xx,yy=dict(N=(0,.69),S=(0,-.69),E=(.64,0),W=(-.62,0))[side]
        a.path([(x-xx,y-yy),(x+xx,y+yy)],'EGRESS')
        a.T(x+(.26 if not xx else 0),y+(.29 if xx else .095),key,'EGRESS',.146,back=white)
    a.side([('01   玩家路线',['蓝色共线。R1 避风，R2 下行，R3 拆分。回到 R5 同乘，R6 北闸，E6 交接。所有高低楼层在同一平面错觉呈现。']),
    ('02   两路并进',['青绿色 A 由马拉特留在 R3，33:30 经 S3、K、S5 到 R5。红色 B 由阿妮娅先过 S3、K、S4 到 R4，再由 D45 汇合。箭头为走向，重合部分仅错时通过。','01 分组，02 汇合。两组按 2+2、2+3、3+3、3+4。先到的组准备上车，后到的组收到开位信号再走。']),
    ('03   绿色为就近退出',['优先由本房外门离场。K 东西双向退出。演出通路禁止作为唯一逃生手段，E6 在北闸演出中始终可通。','地图不代替现场公布的疏散图。遇停演，退出角色、升灯、人工引导、交接复点。'])])
    a.save(D/'A03_route.dxf');a.next()
    a=Plot(cv,dxfdoc());a.head('A04','顶面、声音与中控点位','CEILING   /   SIGNALS')
    a.shell(True,False)
    points=[]
    for i in range(1,7):
        r='R'+str(i);nm,x,y,u,v=rooms[r];mx,my=mids[r];sgn=1 if i<4 else -1
        for code,x0,y0,lev,ly,txt0 in service_marks(i):
            points.append([r,code,txt0,fmt(x0),fmt(y0),fmt(lev),'中心标高' if not (code.startswith('L') and not code.startswith('LX')) else '底面标高'])
            if code[0]=='L' and code[1]!='X':
                a.B(x0-.87,y0-.155,1.74,.31,ly,white);a.T(x0,y0,code,ly)
            elif code[0]=='C':
                a.C(x0,y0,.105,ly,white);a.T(x0+(.24 if code[-1]=='a' else -.24),y0,code,ly,.13)
                ux,uy=mx-x0,my-y0;ang=math.atan2(uy,ux)
                for z in [-.55,.55]:a.L(x0,y0,x0+.79*math.cos(ang+z),y0+.79*math.sin(ang+z),ly)
            elif ly=='AIR':
                a.B(x0-.25,y0-.146,.50,.292,ly,white);a.T(x0,y0,code,ly,.135)
            else:a.C(x0,y0,.166,ly,white);a.T(x0,y0,code,ly,.131)
        a.T(mx-.92,my+.03,r,h=.13)
        for u0 in [.52,1.23]:
            a.L(x+.24,my+u0*sgn,u-.23,my+u0*sgn,'ELEC',lw=.18,dash=[2,1])
    for i in range(3):
        a.T(2.5+i*5,5,'K'+str(i+1)+'   /   AV',h=.134)
        points.append(['K','K'+str(i+1),'廊内覆盖复核位',2500+i*5000,5000,2950,'预留音视频'])
    a.side([('01   编号图例',['Q 喇叭／对白，A 环境声，C 低照度摄像预留，L 审图灯，LX 遮扉切光，SA 送风，RA 回风，X 停演呼叫。棕虚线为两类独立桥架意向。','上述仅表意向，不指定消防、探测、应急灯或喷头最终位置。所有房间设备需做覆盖盲点测试。']),
    ('02   串音验收',['A/B 的常态声景分区。互听只在 Q2930 与 Q3130 等指定通话发生。管井、软接、穿墙线孔与门缝逐项做漏声漏光测试。','自然风声可留底。通风不得依赖开门。平时通风与消防排烟分别设计，不以演出雾替代。']),
    ('03   外接条件',['X 点在外门附近立面，按钮须看得见、够得到。随身通话和定位另配。K 两端设工作人员呼叫。','监控值班、中控及设备在主题外。每条支线要有单独监听、双向呼叫和中止通路。光束与屏幕不得正对玩家视线。'])])
    table(D/'顶面与控制点.csv',[['分区','编号','用途','X mm','Y mm','Z mm','说明']]+points)
    a.save(D/'A04_ceiling.dxf');a.next()
    a=Plot(cv,dxfdoc());a.head('A05','演员通路与观察窗时序','PERFORMANCE   /   K')
    a.shell(True);a.setplan(True)
    for n,t in [(1,'04:17–07:32'),(2,'14:30–14:45'),(3,'25:40–27:03'),(4,'28:50–30:24'),(5,'41:40–43:40 / 46:20–49:40'),(6,'54:00–64:13  间歇')]:
        xx,yy,w,_=windows['V'+str(n)]
        a.T(xx,yy+(-.66 if yy<5 else .67),t,'CAST',.127,code=t.split('  ')[0],back=white)
        a.T(xx,yy+(-.96 if yy<5 else .98),'V'+str(n)+'   /   G'+str(n),'CAST',.16,back=white)
    for x0,x1,q,k in [(.21,2.98,5.26,'L'),(14.78,12.06,4.72,'M'),(.21,7.37,4.72,'L'),(14.78,8.82,5.26,'M')]:
        a.path([(x0,q),(x1,q)],'CAST')
        a.C(x1,q,.15,'CAST',white);a.T(x1,q,k,'CAST',.15)
    for f,v in [('R1','P / F / V'),('R2','P / F'),('R3','P + A'),('R4','F / V + B'),('R5','P / F / V'),('R6','F / V / L')]:
        xx,yy=mids[f];a.T(xx,yy,v,h=.166)
    a.side([('01   金色路线分时占用',['窗旁时间为可见段首尾，标记为演员出现位置，并非两条可对行的走廊。K 净宽 1 460，禁止越身、追跑和背向倒退穿行。候位、换装、冷却均在廊外。','两端各自进退。V5 对峙时 L 西、M 东，只有视线交叉。V1 先生退到侧翼，后见短装。']),
    ('02   交接优先',['B 过街 22:00–23:40，A 通过 32:50–35:30。两段封演，清除临时灯、软臂、服装等。K 每次换面单独报清。','S6 是戏内绕行口，演员向西撤出，室内亮 H10 接力。G6 收口前须明确 K 已清空。']),
    ('03   视口依据',['只一面发光，另一面保持实遮光。虚拟井壁、衬景、垂帘在预演中为光学层。工程深化须按投影或内藏屏实现，廊内无固定背墙。'])])
    a.save(D/'A05_cast.dxf');a.next()
    a=Plot(cv,dxfdoc(),x=43,y=63,k=25);a.head('A06','六面演出窗展开','INTERIOR ELEVATIONS')
    for row,keys in enumerate([['G1','G2','G3'],['G6','G5','G4']]):
        base=5.92 if not row else .37
        a.T(0,base+3.89,'A   南区看北   /   自西向东' if row==0 else 'B   北区看南   /   平面同序，沿西东轴投影',h=.195,align='l',code='SOUTH' if row==0 else 'NORTH')
        for j,n in enumerate(keys):
            x=X[j];u=X[j+1];i=n[-1];p=props[n];ww=p['w'];hh=p['h'];x0=p['x']-ww/2;z0=base+p['z']
            a.B(x,base,u-x,3.4,'SECTION',bg)
            a.B(x0,z0,ww,hh,'MACHINE',sea)
            a.B(x0+.12,z0+.33,ww-.24,hh-.58,'GLAZING',white)
            if n in ['G3','G1']:
                for l in range(12):
                    z=z0+.45+l*.18
                    if n=='G3':a.L(x0+.12,z,x0+ww-.12,z,'MACHINE')
                    else:
                        for u0 in [x0+.13,x0+ww-.51]:a.B(u0,z,.38,.07,'SET')
            if n in ['G2','G5','G4']:
                for dx in [-.5,.5]:
                    xx=p['x']+dx*(ww-.69)
                    a.B(xx-.053,z0+.34,.106,hh-.62,'SET',faint)
            if n=='G6':
                for l in range(6):a.B(x0+.13+l*.38,z0+.33,.367,hh-.61,'MACHINE',faint)
            x2,_,w2,_=doors['S'+i]
            a.B(x2-w2/2,base,w2,2.88,'DOOR',white)
            a.T(x2,base+1.48,'S'+i,'DOOR',.15)
            a.T(p['x'],base+3.12,n+'  /  '+fmt(ww)+' x '+fmt(hh),h=.164)
            a.dim(x,u,base-.29)
        a.dim(base,base+3.4,-.46,True)
    a.side([('01   读图',['上下各三跨，按平面 X 坐标从西至东取正投影，单位 mm。尺寸为道具外包络。南北反向观看时左右关系需跟实体走位确认。']),
    ('02   高程与借位',['室内地坪 ±0，概念净高 3 400。普通通口门头 2 400，检修口 2 880，视窗基台 380，窗楣 2 800。铝罐 2 500，在 K 穿行前扫查软管、桥架和灯位。','窗外为独立走位带。帘幕、百叶、景门均在玩家和演员均不可触及的独立夹层。']),
    ('03   后续实测',['对峙按站姿和坐姿复核。4 人 / 7 人各试一次，记录两端座位能见的头盔与长臂，前排遮挡应有声音及反应补偿。','携器具及行动不便者单独验证。周边接应、各架体固定、地面承载与无障碍条件待场地确定。'])])
    a.save(D/'A06_elevations.dxf');a.next()
    from verify_space import marks,marks5,verify
    verify()
    a=Plot(cv,dxfdoc());a.head('A07','满员排位与两端视线','BLOCKING   /   SIGHTLINES')
    a.shell(True,False);a.setplan(True)
    for zone,pp in marks.items():
        i=zone[1];xx,yy,w,side=windows['V'+i];sgn=1 if int(i)<4 else -1
        ux=[e for e in pp if e[0][0]=='U']
        for name,x,y,rad in [min(ux,key=lambda j:j[1]),max(ux,key=lambda j:j[1])]:
            a.L(x,y,xx,yy,'DIMS',petrol,.22,[1.4,1.4])
        for name,x,y,rad in pp:
            player=name[0]=='U';clr=petrol if player else rust
            a.C(x,y,rad,'CAST' if not player else 'ROUTE',clr,clr)
            a.T(x,y,name[1:] if player else name,h=.132,c=white)
        a.T(xx,yy-.52*sgn,zone+'  /  V'+i,h=.14,back=white)
    a.T(7.54,5,'K    /    不设观众常驻点位',h=.148,code='K  SERVICE')
    a.side([('01   代表性时刻',['R1 回风口前，R2 下井，R3 分组前，R4 四人支线，R5 对峙，R6 北闸。各房是不同时间的站位快照。','蓝绿为玩家，铜红为演员。虚线为两端至窗口中心的平面视轴。按《排位与遮挡》逐位验两种眼高。R3 分组后留 1、2、3 面朝百叶。R6 后段另见 A10。']),
    ('02   视线不足时',['移动前排演员、调整光区和动作高度，保留可独立听懂的对白及声音。任何一端看不清完整头盔和挡人动作，都须重排后复测。','R5 下车后另用 R5bis 站位，见排位坐标。4 人试演时保留最左及最右视点。']),
    ('03   几何检验范围',['半径 230 的圆仅作缩尺排位，不能代替身体摆动、行李、特殊观众、轮椅或服装全尺寸包络。','通行抽查使用平面中心线对静态物件与墙身，未计算人流、门框和动态余量。严禁用抽查段长作为法定疏散距离。'])])
    a.save(D/'A07_marks.dxf');a.next()
    a=Plot(cv,dxfdoc());a.head('A08','逐件定位与工程控制线','COORDINATES   /   DATUMS')
    a.shell(True,False);a.setplan()
    for j,x in enumerate(X):
        a.L(x,-.14,x,10.55,'DIMS',dash=[1,2]);a.C(x,10.69,.156,'DIMS',white);a.T(x,10.69,chr(65+j),h=.162)
    for j,y in enumerate([0,4.2,5.8,10]):
        a.L(-.57,y,15.02,y,'DIMS',dash=[1,2]);a.C(-.725,y,.16,'DIMS',white);a.T(-.725,y,str(j+1),h=.16)
    for nn,(x,y) in devices.items():
        if nn in ('AIR','RF','VHS'):continue
        a.L(x,y-.09,x,y+.09,'POINTS');a.L(x-.09,y,x+.09,y,'POINTS')
    for i,(x,y) in enumerate([(2.76,.60),(6.57,1.02),(12.32,.64),(12.01,9.12),(6.57,8.98),(2.65,9.37)]):
        u,v=mids['R'+str(i+1)];dd=1 if i<3 else -1
        a.L(x,y+.41*dd,x,v,'DIMS')
        a.T(x,v,'X '+fmt(x)+' / Y '+fmt(y),h=.136,back=white)
    for x,u in zip(X,X[1:]):a.dim(x,u,10.29)
    a.side([('01   控制轴',['A—D 为 X 0 / 4800 / 10200 / 15000。1—4 为 Y 0 / 4200 / 5800 / 10000。外墙向内取厚，内墙居中。','R1 桌心、R2 双组摆轴中点、R3 调度台、R4 病床、R5 双组升沉中点、R6 闸台均标 X/Y。纵横小十字为装置请求位置。']),
    ('02   数字交换',['每张 DXF 为 1:1 毫米模型空间。Blender 为米。CSV 列出道具名称与原点。模型局部 X 为面宽，正面朝局部负 Y，绕 Z 旋转。','A06、A09 起的详图采用局部坐标。A04 未出详图的灯和音视频点仅为预留。通口、窗、机械点均须使用现场饰面完成面复测。']),
    ('03   高程参照',['楼地面为零。运动基座、罩体、背投箱和声闸需在厂家选型后再做剖面校验。设备覆盖不能挤占门扇、通行与出口。'])])
    a.save(D/'A08_datum.dxf');a.next()
    from elevations import linings
    linings(cv);a.next()
    from north import sheet
    sheet(cv)
    from sections import pages
    pages(cv)
    from doorplan import interior
    interior(cv)
    from opticplan import optical_sheet
    optical_sheet(cv)
    from witness import witness
    witness(cv)
    cv.showPage();cv.save()

    table(D/'洞口表.csv',[['ID','X 中心 mm','Y 中心 mm','毛宽 mm','类型','名义包边后宽 mm','名义框下净高 mm','备注']]+[[k,fmt(x),fmt(y),fmt(w),s,fmt(w-.104) if k in doors else '—',(2840 if k.startswith('S') or k in ('W0','E0') else 2360) if k in doors else '—','固定隔景' if k.startswith('V') else '现场深化核净宽及开启方向'] for k,(x,y,w,s) in {**doors,**windows}.items()])
    library=json.loads((DEPT['04']/'inventory.json').read_text())
    table(D/'资产坐标表.csv',[['模型','区','名称','原点X mm','Y','Z','朝向Z deg','局部宽 mm','深','高','Blender文件']]+[[n,p['room'],p['name'],*map(fmt,p['origin_m']),props[n]['a'] if n in props else (180 if n in ['H1','H2','H3','H6','H13','H14','J1','J2','J3','J6'] else 0),*map(fmt,p['size_m']),p['file']] for n,p in library.items() if p['room']!='CAST'])
if __name__=='__main__':archpages()
