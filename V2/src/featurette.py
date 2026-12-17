"""Long form and vertical picture edits. Rebuild after printreels.py, plates.py,
gallery photography and the two rackplate rolls. Hero angles use the original
1920 negatives. No changes to the lighting in the dark takes.
"""
from inserts import *
import csv
FILM=D['09']/'十二号站_完整介绍.mp4'
SHORT=D['07']/'十二号站_先导片.mp4'
CH=[(0,'电话里的人'),(18,'一口井走两次'),(36,'亮灯看实景模型'),(54,'人物与随身物件'),(69,'一只方戒，两份记录'),(84,'两套体感座舱'),(96,'各自看到的十二分钟'),(108,'八个玩家眼位'),(144,'认出她的办法'),(165,'快门之后')]
NOTES=[
 (1.,5.64,'昨天，封了十年的实验站打来一通电话。'),
 (6.,10.21,'有人贴着话筒，叫了一声“姐”。'),
 (12.57,17.43,'十二号站　｜　真人沉浸密室'),
 (18.26,23.63,'沙暴里，几名实习生躲进了废气象站。'),
 (23.99,29.6,'一位老教授要下井找女儿。我们跟着他走了。'),
 (30.19,35.78,'同一座井舱，下去找人，回来时还要再坐一次。'),
 (36.22,41.74,'门外的沙子顺着窗框进来。转过风斗，就看不见入口了。'),
 (42.12,47.74,'井下值班厅里，阿妮亚抱着一部旧电话。'),
 (48.19,53.71,'东西两条走廊，声音都能传过来，人却看不见。'),
 (54.18,59.66,'教授在找阿妮亚。她在找失踪十年的妹妹莉达。'),
 (60.03,64.64,'铝罐底下，曾经是个和我们一样高的人。'),
 (65.04,68.78,'父亲的旧相机，拍下过一家三口的合影。'),
 (69.16,74.76,'1978 年，教授已经在替军方做人体实验。'),
 (75.12,79.28,'两年后，他从福利院接回了一对姐妹。'),
 (79.61,83.72,'莉达病危时，他偷走实验材料，想救她。'),
 (84.11,89.74,'井壁往上掠过，座椅却在我们身下往下沉。'),
 (90.12,95.68,'放映席轻轻前倾。我们离那扇窗又近了一点。'),
 (96.15,103.85,'西边的洗印室里，一卷旧片拍下了教授的手。'),
 (104.1,107.82,'东边的病房里，床头藏着两姐妹的合影。'),
 (108.14,113.22,'回到开场。每件棉衣都有两条空袖子。'),
 (113.83,119.59,'那扇门已经砌死了。教授为什么还要伸手去挡？'),
 (120.24,123.88,'此刻，两组人隔着几间屋子。'),
 (124.1,128.69,'一边，有人低着头才能进门。另一边，一只手扶住了枕头。'),
 (129.24,133.39,'我们刚在值班厅会合，就看见有人伸手去抓教授。'),
 (134.87,137.94,'那半截灰围巾，挂在了铁网上。'),
 (138.39,143.65,'两边的东西都逼过来了。她却背对着我们。'),
 (144.22,149.47,'小时候，莉达总爱在姐姐头顶比一对兔耳朵。'),
 (152.11,155.86,'阿妮亚没回头，就认出了她。'),
 (156.32,160.06,'隔着玻璃，两只手贴在了一起。'),
 (160.47,164.82,'门关上了。父亲留在妹妹那一边。'),
 (165.37,169.97,'人都走了，旧相机又响了一声。'),
 (170.2,173.73,'我们终于看到，那张合影拍完以后发生了什么。'),
 (174.5,179.55,'十二号站　｜　4 至 7 人　·　70 分钟　·　全程无解谜')]
# Time, end, scene label, source and in-point. Negative time starts from zero.
CUTLIST=[
 (0,3,'电话','K5',0),(3,7.5,'沙暴','Q0b',4),(7.5,10.5,'衣架','D1',4.875),(10.5,12,'百叶','D3',5.25),
 (12,18,'片头','MARK',0),(18,30,'拆顶全景','G',0),(30,36,'两路的落点','MAP',0),
 (36,39,'候车室','K1',.5),(39,42,'风斗','K2',1),(42,45,'升降井','K3',1),
 (45,48,'值班厅','K4',.25),(48,51,'西折廊','K7',1.5),(51,54,'东岔廊','K10',.75),
 (54,63,'角色阵容','G',12),(63,69,'物证桌','G',22),
 (69,75,'站里那把椅子','Q1a',21),(75,79.5,'福利院来信','Q2b',21),(79.5,84,'回执','Q2b',157),
 (84,90,'井舱升沉','T1',0),(90,96,'放映席俯仰','T2',0),
 (96,99,'洗印室','K8',.25),(99,102,'松脱的胶片','K9',1.5),(102,104,'方戒','Q1a',99),(104,108,'隔离病房','K11',.75),
 (108,113.5,'第四只袖子','P1',4),(113.5,120,'砌死的门','P2',.375),
 (120,129,'底片活了 · 床上有人','DUAL',.5),(129,138,'回风窗','P5',.25),(138,144,'她背对着我们','P6',2.5),
 (144,147,'旧合影','K6',1.75),(147,156,'照片里的人','P7',.375),(156,165,'隔了一只手','P8',0),
 (165,168,'照片前的空房间','K12',1.625),(168,174,'多拍一张','Q4a',224),
 (174,180,'海报与题签','POST',0)]
def anchor_key(t):
    return next((v for v in CUTLIST if v[0]<=t<v[1]))
def fn(i):
    return i/24
def fshot(k,u,rough):return negative(k,round(24*u)/24,rough)
def slice_foot(k,t,r):
    frames=[(0,0),(1.,2.75),(2.125,8.125),(4.125,12.325),(5.25,15.25)]
    f,i=next((a,b)for a,b in frames[::-1]if a<=t)
    if r:
        key=[1,90,246,311,392][next(k for k,p in enumerate(frames)if p[0]==f)]
        a=sample(D['05']/'分解'/f'{k}_{key:03}.jpg')
        return cover(a)
    return fshot(k,i+t-f,False)
def spool_foot(k,p,r):
    if r and not list((D['06']/'放映').glob(k+'_*.mp4')):
        if k=='Q4a':return inside(sample(next((D['06']/'照片').glob(('1983_下一格'if p>=249 else '1983_合影')+'.png'))),1280,720,color='#000000')
        if k=='Q2b':return inside(sample(next((D['06']/'照片').glob(('1980_接回家'if p<45 else '1990_合影')+'.png'))),960,720,color='#000000')
    return spool(k,p)
@lru_cache(1)
def tracks_data():
    return json.loads((D['02']/'走位/轨迹.json').read_text())['paths']
def mt(x,y):return(round(118+x*76),round(909-y*76))
@lru_cache(1)
def baseplot():
    a=flat(color='#132120')
    for k,(title1,pts)in ZONES.items():
        cv.fillPoly(a,[np.array([mt(x,y)for x,y in pts],np.int32)],bgr({'A':'#55362f','B':'#224344','X':'#464637','K':'#1f302e','P':'#182827','F':'#1c3130','W':'#1c3130','R':'#1c3130'}.get(k,'#223836')),cv.LINE_AA)
    for u in range(16):
        for v in range(11):
            cv.circle(a,mt(u,v),1,bgr('#49605d'),1,cv.LINE_AA)
    for s in walls:ln(a,*mt(*s['a']),*mt(*s['b']),PAPER,5 if s['t']>.13 else 3)
    for v in gaps.values():
        if v['kind']=='w':ln(a,*mt(*v['a']),*mt(*v['b']),DULL,2)
    for k,x,y in [('H',1.42,2.91),('A',1.24,9.26),('X',7.85,.55),('E',8.86,7.89),('B',13.93,9.2),('C',13.69,.81),('K',7.34,9.28)]:
        title(a,*mt(x,y),NAMES[k],30 if k!='K'else 24,'b',DUST if k=='K'else CREAM,2,'m',val='m')
    xx=1372
    title(a,xx,188,'场地内轮廓',29,'b',CYAN,5)
    title(a,xx,249,'15 × 10 m',62,'n',PAPER)
    title(a,xx,353,'共享后台另计，约 58 m²',27,'c',DUST,4)
    ln(a,xx,431,1804,431,'#4a6261')
    title(a,xx,496,'19:30    /    31:30',29,'n',CREAM)
    title(a,xx,564,'两组同时走十二分钟',33,'b',WHITE,3)
    for y,col,k,z in [(680,RED,'A','洗印室'),(755,CYAN,'B','隔离病房')]:
        ln(a,xx,y+12,xx+63,y+12,col,6)
        title(a,xx+96,y,k,29,'n',col);title(a,xx+148,y,z,28,'b',PAPER,2)
    title(a,xx,873,'两位玩家的预排路线',24,'c',DUST,1)
    return a
def mapframe(t):
    a=baseplot().copy()
    fvals=[0,.24,1.12,1.4,2.06,2.28,2.99,3.25,3.77,4.06,4.68,4.87,5.3,5.64,5.99]
    real=[0,397,425,662,744,1155,1235,1811,1900,2570,2708,3675,3780,3820,3929]
    t1=float(np.interp(t,fvals,real))
    for k,color in [('P4',CYAN),('P1',RED)]:
        xx,yy,zz=np.asarray(tracks_data()[k]).T
        last=np.array(mt(float(np.interp(t1,xx,yy)),float(np.interp(t1,xx,zz))))
        coords=np.array([mt(x,y)for r,x,y in tracks_data()[k]if r<t1]+[last],np.int32)
        if len(coords)>1:
            cv.polylines(a,[coords],False,bgr('#1a2828'),9,cv.LINE_AA)
            cv.polylines(a,[coords],False,bgr(color),4,cv.LINE_AA)
        cv.circle(a,tuple(last),11,bgr('#102020'),-1,cv.LINE_AA)
        cv.circle(a,tuple(last),8,bgr(color),-1,cv.LINE_AA)
    return a

# Print titles. Light leak and perforations are generated on the editorial
# track. The original grade is retained in the picture.
@lru_cache(4)
def stock_colour(w,h,ox,oy):
    y,x=np.ogrid[:h,:w]
    q=np.zeros((h,w,3),dtype='u1')
    falloff=np.maximum(0,1-np.hypot((x/w-ox)*1.46,(y/h-oy)*1.39))**1.6
    tone=np.random.default_rng(1200).normal(0,1.15,(h,w))
    for i,(f,j)in enumerate([(8,18),(9,23),(9,83)]):q[:,:,i]=np.clip(f+falloff*j+tone,1,255)
    return q
def wheel(a,x,y,r,angle,c,duration=1):
    # Lenticular shutter on film leader.
    co=bgr(c)
    for R0 in [.76,.881,.9,.986,1.]:
        cv.circle(a,(int(x),int(y)),round(R0*r),co,2 if R0==.9 else 1,cv.LINE_AA)
    for i in range(120):
        p=i*math.pi/60+angle
        ca=math.cos(p);sa=math.sin(p)
        rr=(.906 if i%5 else .883)*r
        t=.925*r if i%5 else .957*r
        ln(a,x+ca*rr,y+sa*rr,x+ca*t,y+sa*t,c,1 if i%5 else 2)
    for i in range(12):
        p=math.pi*i/6+angle
        pts=np.array([[round(x+radius*r*math.cos(p+q)),round(y+radius*r*math.sin(p+q))]for q,radius in[(0,.387),(.05,.704),(.16,.764)]],np.int32)
        cv.polylines(a,[pts],False,co,1,cv.LINE_AA)
    cv.ellipse(a,(int(x),int(y)),(round(r*.966),)*2,0,-90,-90+bound(duration)*360,bgr('#a64731'),3,cv.LINE_AA)
def mark(t,portrait=False):
    w,h=(1080,1920)if portrait else(W,H)
    a=stock_colour(w,h,.44,.45).copy()
    u=sm(t/5.95);g=easy(t,0,.84)
    x=w//2;y=round(h*(.46 if portrait else .48))
    wheel(a,x,y,round((495 if portrait else 534)*(1-.061*u)),.264-u*.603,'#542e25',u)
    s=160 if portrait else 179
    title(a,x,y,'十二号站',s,'t',CREAM,29 if portrait else 45,'m',g,.7,'m')
    title(a,x,y+149,'S T A T I O N     1 2',29,'n',RED,5,'m',g)
    if portrait:
        title(a,x,y-218,'真 人 沉 浸 密 室',34,'c',CREAM,5,'m',g)
        title(a,x,1603,'4 – 7 人     /     70 分钟',39,'b',CREAM,4,'m',g)
        title(a,x,1691,'无 解 谜     ·     中 恐 偏 上',29,'c',DUST,4,'m',g)
    else:
        title(a,x,y-202,'真 人 沉 浸 密 室',28,'b',CREAM,5,'m',g)
        title(a,84,72,'18   IV   2000',21,'m',DUST,3,'l',g)
        title(a,w-84,72,'ARAL    /    KZ',21,'m',DUST,3,'r',g)
        title(a,84,h-89,'主题介绍   /   含完整剧情',23,'c',DUST,1,'l',g)
        title(a,w-84,h-89,'第二版     02',24,'c',DUST,2,'r',g)
        title(a,x-2,881,'4 – 7 人      /      70 分钟      /      全程无解谜',31,'c',CREAM,3,'m',easy(t,.8,1.55))
    return a
def post(t):
    a=stock_colour(W,H,.0,.52).copy()
    wheel(a,150,416,626,-.58+t*.029,'#552321',t/5.95)
    e=easy(t,0,.63)
    for k,x in [('A',594),('B',1232)]:
        u=easy(t,0 if k=='A'else .25,.98 if k=='A'else 1.23)
        im=poster(k,596);y=round(79+58*(1-u))
        stamp(a,im,x,y,u)
        title(a,x+2,999,k+'   /   '+('铝罐'if k=='A'else'镜头里的人'),21,'b',DUST,2,'l',u)
    badge(a,81,86,1.29,RED,e)
    title(a,81,299,'十二号站',88,'t',CREAM,10,'l',e,.5)
    title(a,85,437,'S T A T I O N     1 2',21,'n',RED,2,'l',e)
    title(a,85,606,'4 – 7 人    /    70 分钟',32,'b',WHITE,2,'l',e)
    title(a,85,693,'中恐偏上   ·   无解谜',26,'c',DUST,1,'l',e)
    title(a,85,913,'原创配乐   《站窗以南》',22,'c',DUST,1,'l',e)
    title(a,85,963,'实景模型与演出预演    02',22,'c',DUST,1,'l',e)
    return a
def tag(a,k,text,subtitle,col=RED,x=76,y=71,g=1):
    n=title(a,x,y,k,29,'n',col,1,'l',g,.8)
    title(a,x+n+22,y-5,text,34,'b',WHITE,2,'l',g,.84)
    if subtitle:title(a,x+1,y+53,subtitle,22,'c',PAPER,2,'l',g,.76)
def proof(a,t):
    # Colour-keyed footage labels isolate explanatory and near-dark takes.
    vign(a,0,0,1920,239,level=.78,kind='T')
    title(a,1842,78,'三维预演',22,'b',PAPER,3,'r',1,.85)
def cap(a,t):
    note=next((v for v in NOTES if v[0]<=t<v[1]),None)
    if note and not (12<=t<18 or t>=174):
        x,y,s=note
        w=tw(s,42,'b',1)
        assert w<1695,(w,s)
        g=edge(t,x,y,.125,.125)
        if not (30<=t<36 or 69<=t<84 or 120<=t<129):vign(a,0,801,1920,279,color='#020506',level=.78*g,kind='B')
        title(a,960,979,s,42,'b',WHITE,1,'m',g,.96)
    return a
def framed(k,p,t,rough):
    # A set of documentary inserts. Pair the first generation with its paper trail.
    a=flat(color='#101614')
    if t<75:
        side=0;v=t-69
        t1=21+v if v<2.625 else (98+v if v<4 else 197+.8*(v-4))
        id1='P03';era='1978';title1='军方旧卷'
        base='洗印室';count='01';usage='第 043-Б 号'
    elif t<79.5:
        side=1;v=t-75;t1=20+v
        id1='P01';era='1980';title1='福利院来信'
        base='隔离病房';count='02';usage='同一天接走两个孩子'
    else:
        side=0;v=t-79.5;t1=159+v
        id1='P04';era='1990';title1='人事退件'
        base='洗印室';count='03';usage='擅自取走了实验材料'
    paper=sample(D['06']/'凭证/底图'/(id1+'.jpg'),397)
    m=spool_foot(k,t1,rough)
    cx=36 if not side else 742
    sy=round(118-18*sm(v/4))
    stamp(a,cv.resize(m,(1140,855),interpolation=cv.INTER_LINEAR),cx,54)
    edge_x=1215 if not side else 78
    stamp(a,paper,edge_x+207,sy)
    title(a,edge_x,156,era,75,'f',RED,4)
    title(a,edge_x,261,base,28,'b',CYAN,3)
    title(a,edge_x,389,k.upper(),28,'n',DUST)
    title(a,edge_x,450,id1,28,'n',DUST)
    ln(a,edge_x,739,edge_x+598,739,'#48605b')
    title(a,edge_x,783,title1,44,'t',CREAM,3)
    title(a,edge_x,856,usage,27,'c',DUST,2)
    return a
def past(k,p,t,r):
    if k=='Q4a':
        # Original silent coda. Show the first photograph before the next.
        q=spool_foot(k,p if t<170.875 else 250+t-170.875,r)
        a=inside(q,W,H,0,'#050707')
        return a
    if k=='Q0b':
        a=flat(color='#080e0d')
        im=spool_foot(k,p,r)
        stamp(a,cv.resize(im,(1440,1080)),240,0)
        title(a,128,756,'2000',41,'f',CREAM,4,'m')
        title(a,128,822,'04.18',22,'n',DUST,2,'m')
        for j,l in enumerate('咸海东岸'):title(a,1790,186+52*j,l,32,'t',PAPER,1,'m')
        return a
    if 69<=t<84:return framed(k,p,t,r)
    return inside(spool_foot(k,p,r),W,H,0,'#0c1110')
def lightlabel(a,idx,u):
    name,z,tm,*_=CUTS[idx-1]
    tag(a,'%02d'%idx,name,tm+'   /   '+NAMES[z])
def pov(k,p,t,r):
    i=int(k[1:]);changes={1:(.10,1.18),2:(1.68,2.67),5:(1.49,2.54),6:(1.01,1.88),7:(2.7,3.39),8:(.97,1.9)}
    start,end=changes[i]
    a0,e,_,_,inc=anchor_key(t);v=t-a0;u=easy(v,start,end)
    # In one continuous gesture, change from inspection lamps to the dark state.
    x=fshot('B'+str(i),p,r)if u<1 else None
    y=fshot('D'+str(i),p,r)if u>0 else None
    a=x if y is None else(y if x is None else mix(x,y,u))
    vign(a,0,0,W,225,level=.655 if u<.7 else .42,kind='T')
    lightlabel(a,i,u)
    tx=1811
    title(a,tx,78,'照明检视'if u<.5 else'压光预演',24,'c',PAPER if u<.5 else CYAN,3,'r',1,.76)
    stamp(a,flat(9,21,RED if u<.5 else CYAN),1836,79)
    return a
def twin(t,u,r):
    a=flat(color='#0e1717')
    tag(a,'03',CUTS[2][0],'A 路   /   洗印室',RED,79,105)
    tag(a,'04',CUTS[3][0],'B 路   /   隔离病房',CYAN,1040,105)
    title(a,1834,137,'26:%02d'%(38+int(u)),52,'f',WHITE,3,'r')
    for i,x,col in [(3,0,RED),(4,964,CYAN)]:
        # Reveal starts under inspection lighting and does not loop in either lane.
        g=easy(t,125.75,126.585);s=str(i)
        z=fshot('B'+s,u,r)if g<1 else None
        m=fshot('D'+s,u,r)if g>0 else None
        q=z if m is None else m if z is None else mix(z,m,g)
        cp=.595 if i==3 else .64
        stamp(a,cover(q,956,676,cp,.50),x,230)
        box(a,x,225,956,5,col)
    return a

LABEL=[(18,30,'01','拆顶总装','Blender   /   150 m² 主题区'),
       (36,54,'02','实景模型','亮灯检视   /   空场摄影'),
       (54,63,'03','演员与异变者','角色体态   /   身高对照'),
       (63,69,'04','近景道具','随身物件   /   物证'),
       (96,102,'A','洗印室','西折廊   /   19:30 — 31:30'),
       (102,104,'A','方戒','1978   /   洗印室旧卷'),
       (104,108,'B','隔离病房','东岔廊   /   同一时刻'),
       (144,147,'05','那张合影','1983   /   照片背后的手'),
       (165,168,'06','快门之后','65:30   /   人物退场')]
def master(i,r=False):
    assert 0<=i<4320
    t=i/24;a0,end,nm,k,start=anchor_key(t)
    u=t-a0;p=start+u
    if k=='POST':a=post(u)
    elif k=='MAP':a=mapframe(u)
    elif k=='MARK':a=mark(u)
    elif k=='DUAL':a=twin(t,p,r)
    elif k.startswith('P'):a=pov(k,p,t,r)
    elif k.startswith('Q'):a=past(k,p,t,r)
    elif k.startswith('T'):
        a=slice_foot(k,u,r)
        vign(a,0,0,W,231,level=.78,kind='T')
        tag(a,k,nm,'原理详模   /   '+('导柱与丝杠' if k=='T1'else '通轴与齿轮'))
        title(a,1833,73,'分解演示   /   三席一联',25,'b',PAPER,2,'r',1,.86)
    else:a=fshot(k,p,r)
    for x,y,num,note,sub in LABEL:
        if x<=t<y:
            if t>=36:proof(a,t)
            tag(a,num,note,sub,CYAN if num=='B'else RED,g=edge(t,x,y,.24,.23))
            if 36<=t<54:
                title(a,1842,131,NAMES[STOPS[int(k[1:])-1][0]],29,'b',WHITE,4,'r',1,.96)
            if 18<=t<30:
                g=edge(t,18.4,29.7,.36,.44)
                title(a,1838,74,'每条路线',26,'b',DUST,3,'r',g,.84)
                title(a,1838,128,'超过半程无领队陪同',29,'b',CREAM,2,'r',g,.84)
            break
    cap(a,t)
    for x,y,b,d in [(0,12,.56,.145),(12,18,.15,.43),(18,36,.31,.22),(36,69,.25,.24),(69,84,.17,.22),(84,108,.25,.24),(108,144,.15,.15),(144,165,.125,.26),(165,174,.25,.3),(174,180,.17,.72)]:
        if x<=t<y:return fade(a,edge(t,x,y,b,d))
    return a
def soundtrack():
    m=Trackmix(180,'feature')
    m.add('S01',0,0,0,0,180,.13,1.22)
    m.gain([(0,-11),(4,-6),(10,-6),(11.83,-17),(12.1,-1.5),(17,-.72),(18,0),(58,0),(63,-2),(68,-3),(84,-4),(92,-2),(95,-1),(105,-2.5),(107.89,-6.8),(136,-6.2),(143,-8.1),(146,-5.35),(156,-5.32),(162,-8.9),(167.85,-15),(169,-5),(174,-1.8),(179,-2)])
    for f in [(6,.18,-4,-.36),(20,2.6,-14,.4,4),(1,3,-11,.12,6,0,.22,.68),(10,5.04,-11,.37),(31,10.03,-12,.27),(25,11.95,-5),(11,12.06,-12,-.5,5.6),(3,17.56,-11),(8,24.13,-17,.64),(14,29.79,-11),(4,30.71,-15,.14),(20,35.94,-12,-.52),(7,38.6,-16,.44,6,0,.47,.85),(5,41.75,-16,-.14,4.1),(6,45.69,-12,-.54),(19,48.93,-13,.36),(31,52.71,-11,-.44),(17,55,-11,-.3),(9,58.28,-16,.09),(16,60.01,-15,.3),(3,63,-9,-.06),(25,68.76,-8,-.22),(24,68.7,-14,.14,6.9),(25,71.62,-11),(25,72.99,-11),(11,74.73,-8,-.25,9.44,0,.3,.42),(40,79.14,-17,.2,1.9),(4,83.89,-9,.55),(24,94.94,-12,.46,7.7),(19,102.13,-8,-.62),(15,105.27,-11,.49),(8,118.12,-17,-.6),(31,124.74,-12,-.44),(27,133,-13),(25,144.17,-9,-.3),(28,145,-16,.49),(23,157.96,-10,-.25),(14,163.79,-12,.24),(35,164.61,-14,.47),(3,165.82,-8,-.51),(25,167.97,-6),(24,168.01,-16,.44,5.84),(25,170.79,-9,-.28),(17,172.3,-15,.36),(38,173.9,-15),(11,174,-13,-.12,5.8,6,.13,.79)]:
        m.effect(*f)
    for z in [(1,7.5,3,4.875,-6),(3,10.5,1.5,5.25,-5),(2,84,6,1.625,-7),(7,90,6,1.875,-8),(1,108,5.5,4,-2),(2,113.5,6.5,.375,1),(3,120,9,.5,-3,-.54),(4,120,9,.5,-3,.54),(5,129,9,.25,-2),(6,138,6,2.5,-1),(7,147,9,.375,0),(8,156,9,0,0)]:
        m.actual(*z)
    return m.write(-19.08)
def notes_export():
    assert CUTLIST[0][0]==0 and CUTLIST[-1][1]==180
    assert all(p[1]==q[0]for p,q in zip(CUTLIST,CUTLIST[1:]))
    csvfile(D['09']/'镜头来源.csv',['秒','止','首帧 0','末帧 0','画面','素材','源起秒','成片说明'],[[x,y,round(x*24),round(y*24)-1,z,key,t,
        {'MARK':'片名','POST':'海报 A 与 B','MAP':'P1 与 P4 轨迹','DUAL':'A 与 B 同步，先亮后暗','T1':'成套、层次、传动、联动、导柱','T2':'成套、层次、传动、联动、轴套','Q1a':'试坐、方戒、封衣的节选'if x<75 else '方戒特写','Q4a':'前后两张相纸','G':'展示摄影'}.get(key,('检视切压光，同帧对齐'if key[0]=='P'else'空场摄影第 '+key[1:]+' 镜'if key[0]=='K'else'卷内摘录'if key[0]=='Q'else'压光预演'))]for x,y,z,key,t in CUTLIST])
    write_subs(FILM,NOTES)
def conform():
    notes_export()
    a=soundtrack()
    cut=Cut('feature',FILM,180,'十二号站 · 完整介绍','主题模型与关键表演的数字预演，含完整剧情。配乐《站窗以南》。',CH,a,crf=15.9)
    for i in range(4320):cut.frame(master(i))
    cut.close()
    shutil.copyfile(ED/'feature-mix.csv',D['09']/'声音剪辑表.csv')

VNOTES=[(.32,2.31,'2000 年 4 月，咸海东岸。'),(2.71,6.11,'实验站封了十年。'),(6.56,8.6,'昨天深夜，'),(8.92,11.15,'谁从井下打来了电话？'),(14.58,16.14,'“姐。”'),(25.44,29.77,'十二号站　｜　真人沉浸密室　｜　4 至 7 人　70 分钟')]
VPLAN=[(0,'BUS'),(60,'K5'),(150,'D2'),(210,'ASK'),(270,'K9'),(330,'D4'),(390,'K7'),(450,'D1'),(510,'D3'),(600,'MARK')]
def leader(t):
    a=flat(1080,1920,'#0a1111')
    m=spool('Q0b',5+t)
    v=cv.resize(m,(1080,810))
    stamp(a,v,0,544)
    badge(a,92,208,1.64,RED)
    title(a,982,236,'04  /  00',30,'m',DUST,2,'r')
    title(a,94,438,'2000 年 4 月',47,'t',PAPER,4)
    title(a,983,450,'咸海东岸',38,'c',CREAM,6,'r')
    ln(a,95,1453,972,1453,'#6a5548',2)
    title(a,94,1504,'12',50,'n',RED,3)
    title(a,987,1507,'地质实习队  /  手持摄影',36,'b',DUST,3,'r')
    return a
def tail(i,r=False):
    from vertical import FRAMING
    j,k=next(e for e in VPLAN[::-1]if i>=e[0]);n=i-j;t=i/24;u=n/24
    if k=='MARK':return fade(mark(u,True),edge(t,25,30,.12,.43))
    if k=='BUS':return fade(leader(t),edge(t,0,2.5,.13,.15))
    if k=='ASK':
        a=stock_colour(1080,1920,.18,.25).copy()
        wheel(a,419,1389,824,-.901+u*.15,'#421e19',u/2.5)
        g=edge(u,0,2.5,.25,.19)
        title(a,121,586,'谁从井下',91,'t',CREAM,9,'l',g)
        title(a,121,769,'打来了电话？',98,'t',CREAM,8,'l',g)
        for m in range(88):
            x=131+9*m;h=(1+.3*math.cos(m))*(1+math.sin(.83*m+.14*math.sin(u*4)))**2
            lt=math.exp(-((m-23-11*u)/12)**2)+.45*math.exp(-((m-63)/6)**2)
            h=2+(17*h+32*abs(math.sin(7*m)))*lt
            ln(a,x,1094-h,x,1094+h,RED if m<u*42 else '#734035',3)
        return fade(a,edge(u,0,2.5,.15,.14))
    m=FRAMING[k][1]
    assert 0<=n<m
    if r:
        pos=min([0,m//2,m-1],key=lambda a:abs(n-a))
        a=cover(sample(TEMP/'tallproof'/f'{k}-{pos:03d}.jpg'),1080,1920)
    else:a=sample(R/'tall'/f'{k}-{n:03d}.jpg')
    assert a.shape==(1920,1080,3)
    if k.startswith('K'):
        # Editorial vignette over object footage only. Do not lift any dark take.
        vign(a,0,0,1080,649,color='#060a0a',level=.94,kind='T')
        vign(a,0,1123,1080,797,color='#060909',level=.96,kind='B')
        a=fade(a,{'K5':.85,'K7':.51,'K9':.73}[k])
    if k in ('D2','K5','D4'):
        z={'K5':VNOTES[1],'D2':VNOTES[2],'D4':VNOTES[4]}[k]
        g=edge(t,z[0],z[1],.13,.16)
        title(a,526,1497 if k!='D2'else 419,z[2],69 if k!='D4'else 95,'t',WHITE,7,'m',g,.92)
    if k=='D3':return fade(a,edge(u,0,3.75,.06,.18))
    if k=='D2':return fade(a,edge(u,0,2.5,.04,.15))
    return a
def tmix():
    m=Trackmix(30,'short')
    m.add('S02',0,0,0,0,30,.07,.54)
    m.gain([(0,-2),(1.92,-2),(3,-6),(6,-1),(8.37,-1),(8.8,-10),(10.52,-9.6),(11.2,0),(13.54,-2.38),(14.6,-13),(15.86,-10),(16.5,-1),(21,-6),(24.38,-5),(24.95,-10),(25.14,-1)])
    for f in [(20,.17,-9,-.2,2.19),(1,0,-10,.43,3,.1,.35,.47),(6,2.275,-3,-.18,3.97),(21,8.41,-8,.04),(11,8.75,-8,.37,2.5,0,.15,.11),(24,11.14,-10,-.19,2.67), (10,14.15,-6,.03,1.91),(8,16.1,-7,-.41,2.49),(31,20.94,-6,-.47,3.83),(25,24.955,-6,.38),(11,25.29,-9,-.42,3.99,4,.22,.93)]:m.effect(*f)
    for n,d,k in [(2,6.25,55),(4,13.75,108),(1,18.75,118),(3,21.25,78)]:
        m.actual(n,d,3.75 if n==3 else 2.5,k/24,-4,.25 if n==1 else-.15,.08,.11)
    return m.write(-18.88)
def teaser():
    from vertical import FRAMING,calc
    for (j,k),(z,_)in zip(VPLAN,VPLAN[1:]):
        if k in FRAMING:assert FRAMING[k][1]==z-j
    write_subs(SHORT,VNOTES)
    c=Cut('trailer',SHORT,30,'十二号站 · 先导片','无结局剧透。七组纵向摄影镜头。配乐《一格》。',[(0,'咸海东岸'),(8.75,'谁在打电话'),(25,'十二号站')],tmix(),w=1080,h=1920,crf=15.25)
    for i in range(720):c.frame(tail(i))
    c.close()
    csvfile(D['09']/'竖屏机位.csv',['号','片内首帧 0','基于工程','源始 1','源止 1','总帧','焦距倍率 起','焦距倍率 止','偏轴X 起','偏轴Y 起','偏轴X 止','偏轴Y 止'],[[k,j,'压光预演'if k[0]=='D'else'空场摄影',calc(k,0)[0],calc(k,FRAMING[k][1]-1)[0],FRAMING[k][1],*FRAMING[k][2],*FRAMING[k][3],*FRAMING[k][4]]for j,k in VPLAN if k in FRAMING])
def sampletest():
    notes_export()
    for rows in [NOTES,VNOTES]:
        for x,y,s in rows:
            assert tw(s,42,'b',1)<1695
    board('trailertest',[24,87,124,184,251,298,369,430,489,586,655,702],6,166,True,fun=lambda i:tail(i,True))
    tmix()
    for (x,y,n,k,u)in CUTLIST:
        for f in [round(x*24),round((x+y)*12),round(y*24)-1]:
            a=master(f,True)
            assert a.shape==(1080,1920,3)
    print('PASS',len(CUTLIST),'scenes')
if __name__=='__main__':
    for e in sys.argv[1:]:
        {'short':teaser,'film':conform,'test':sampletest,'audio':soundtrack}[e]()
