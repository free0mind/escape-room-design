"""ST12 / Partner screening. The 180 s master is inserted as a stream copy into
the mezzanine. JS acquisition in acquire.cjs and samplehouse.cjs. 24p, 48 kHz.
"""
from featurette import *
from collections import defaultdict
from itertools import groupby
TEAM=BASE/'合作演示';TEAM.mkdir(parents=True,exist_ok=True)
HD=TEAM/'十二号站_合作伙伴介绍.mp4';SEND=TEAM/'十二号站_合作伙伴介绍_分享版.mp4'
ACQ=ED/'demo';PR=ED/'papers';PR.mkdir(exist_ok=True,parents=True)
E1=ED/'lead.mp4';E2=ED/'tail.mp4'
PICKS=[
 (0,'合作概览','从回风窗看 astra6.3 制作流程，再看九组交付内容。'),
 (24,'十二号站','完整三分钟。明亮场景、人物、旧卷、两套座舱与八个玩家眼位。'),
 (204,'离线总览','在电脑上解压，打开首页，查看第二张海报。'),
 (216,'全场联排','只看顶部。原速 5 秒，60 倍速 10 秒并跳转三次，恢复原速并听 A 路 4 秒。'),
 (235,'联排时间轴','从 26:35 接着走，展开演出、灯光、设备与声画各轨。'),
 (240,'玩家眼位','26:40 接到 P1，原速 5 秒，再拖至井舱、值班厅和放映厅等五处。'),
 (252,'一场戏的三份资料','34:30 的走位、同段台本、教授分本各 2 秒。'),
 (258,'01 剧情','回首页，查看双线路线及各岗位手册入口。'),
 (264,'02 场景明暗','07 百叶窗与 10 凹枕。拖动光栅，比较工作光和体验光。'),
 (274,'03 整站总装','在首页旋转三维总装，连续观察 3 秒。'),
 (280,'05 CAST','从角色列表到俯视走位。看开场、分路、回风窗和隔离闸。'),
 (291,'04 体感机构','旋转两种三联席，播放关键动作，切近景看丝杠和齿轮。'),
 (307,'05 素材试听','试听 M03《没挂断》和 M06《回风》。'),
 (320,'导演手册','从回风窗的动作拆解入手。'),
 (324,'电气功能图','E09，回风窗 J4 的请求、到位与静演。'),
 (326,'画外音录制本','提示演员从哪里开始录，哪几句应复用原声。'),
 (328,'换装时间预算','看莉达的卸件、穿戴、行走和休息时间。'),
 (330,'取放与触点','回风窗前后各只手、物件及触点的对应关系。'),
 (332,'完整文件目录','先在首页展开，再分三栏滚动全部文件名。最后回到模型工作台。')]
EYELOG=[(0,'十二号站，一场 70 分钟的苏联科幻密室。'),
 (3,'4 至 7 人，5 个真人角色，两套体感，没有解谜。'),
 (6,'astra6.3 制作流程  ·  34:26，回风窗里的人消失了。'),
 (9,'机械图把动作拆成软网、替袖和一截围巾。'),
 (12,'演员自己屈膝退下，玩家在窗外只看到一瞬。'),
 (15,'台本、时间轴和 CAD 让各部门对齐同一个时点。'),
 (17.5,'模型、机关和声画素材可拆开审看。'),
 (20,'再从玩家眼位预演，附两张海报与成片。'),
 (22.5,'接下来播放完整主题介绍，含剧透。'),
 (204,'项目总览  ·  现在打开交付包里的本地网页。'),
 (208,'首页可以直接看影片、打开海报或进入联排。'),
 (214.1,'回到首页，进入全场联排。'),
 (216,'原速看回风窗，同一张图里能追踪七名玩家和五个角色。'),
 (221,'切到 60 倍速，十秒内跳转三次，检查整场衔接。'),
 (226,'走位、台词和设备提示都随时间切换。'),
 (231,'回到原速。从 26:31 开始，听 A 路的放映声。'),
 (235,'同一场戏继续走。现在看灯光、动作、音效和机械如何对时。'),
 (240,'第一个座位，和刚才的走位接上。百叶后面有什么？'),
 (245,'拖动时间条，在玩家眼位复看井舱、回风窗和放映厅。'),
 (252,'34:30，先看走位。'),(254,'切到同段台本。'),(256,'再看教授的分本。'),
 (258,'回到剧情页。两队各有一段十二分钟的经历。'),
 (264,'左右拖动，比较同一机位的工作光和体验光。'),
 (269.29,'换到同时发生的另一边，看看那只枕头。'),
 (274,'打开三维总装。'),(277,'转动模型，检查转角和背面的窗口。'),
 (280,'角色与身高对照，往下是同一场演出的俯视图。'),
 (283.79,'从候车室转到两路同时观演。'),
 (287.25,'再看回风窗和隔离闸，演员从哪里进入？'),
 (291,'两种体感座舱都能旋转、分解，按帧检查动作。'),
 (295.375,'井舱三席共用一套升沉机构。'),
 (300.17,'换到放映席，转过来看承架。'),
 (304.04,'切到传动。小轮带大轮，整联绕通轴前倾。'),
 (307,'打开素材区，直接试听两段原声。'),
 (309.17,'M03　《没挂断》  /  值班厅的电话'),
 (314.21,'M06　《回风》  /  隔着铁网的撞击'),
 (320,'拍板之前，翻到同一场戏的工作页。'),
 (322,'导演手册第 14 页，回风窗。'),
 (324,'电气功能图 E09，回风窗。'),
 (326,'画外音录本，第 6 页。'),(328,'换装时间预算，莉达。'),
 (330,'取放与触点，33:17 至 41:10。'),
 (332,'首页目录可展开、检索和按格式筛选。'),
 (334+20/24,'本次交付文件，逐项列出。'),
 (355,'十二号站　/　第二版　·　合作评审')]
ROLLS=[(208,'open',8),(216,'desk',19),(235,'rail',5),(240,'eye',12),(252,'log',6),(258,'story',6),(264,'rooms',10),(274,'orbit',6),(280,'cast',11),(291,'machine',16),(307,'library',13),(332,'tree',68/24)]
DOCS=[('flow','02','七十分钟总谱',1),('tech','05','机械原理与分解_A2',12),('power','05','电气控制原理与信号_A3',10),('plan','03','十二号站_空间图册_A2',32),
  ('book','01','全程台本',31),('director','01','导演手册',14),('voice','01','画外音录制本',6),('cost','01','换装时间预算',2),('contact','01','取放与触点',13)]
SHEETS=[('director','导演手册','回风窗','14','一截围巾留在铁网上','演员坐回矮凳，替袖从侧后退走。'),
 ('power','电气信号','回风窗','E09','网只需要动两下','看请求、反馈和静演分支。'),
 ('voice','录音棚','画外音录制本','06','哪一句要重用？','同源的台词，保留同一次呼吸。'),
 ('cost','演员后台','换装时间预算','02','莉达的换装窗口','穿脱、步程、核验和休息分开算。'),
 ('contact','道具组','取放与触点','13','34:26 前后的道具','动手前，先对齐人、物和坐标。')]
def pages():
    for tag,i,key,n in DOCS:
        p=D[i]/(key+'.pdf')
        assert p.exists(),p
        sp.run(['pdftoppm','-f',str(n),'-l',str(n),'-scale-to','2400','-singlefile','-jpeg','-jpegopt','quality=95',str(p),str(PR/tag)],check=True)
@lru_cache(12)
def pagefile(tag):return sample(PR/(tag+'.jpg'))
@lru_cache(1)
def jsindex():
    p=OUT/'界面/目录.js'
    data=json.loads(p.read_text().split('=',1)[-1].strip().rstrip(';'))
    assert data and len(set(s for s,v in data))==len(data)
    return data
def stampstr(x):
    m,n=divmod(round(x*1000),60000)
    return f'{m:02}:{n//1000:02}'+(f'.{n%1000:03}'if n%1000 else'')
def breakdown():
    desc=[]
    for i,(x,t,z)in enumerate(PICKS,1):
        y=PICKS[i][0] if i<len(PICKS)else 360
        desc.append([i,stampstr(x),stampstr(y),y-x,t,z])
    assert len(PICKS)==19
    csvfile(TEAM/'演示索引.csv',['段落','开始','结束','时长秒','内容','观看重点'],desc)
    v=EYELOG+[(t,'')for t in [24,360]]
    v=sorted(v)
    lines=[(a,b,s)for (a,s),(b,_)in zip(v,v[1:])if s]+[(a+24,b+24,s)for a,b,s in NOTES]
    write_subs(HD,lines)
    csvfile(TEAM/'界面操作时间.csv',['页','开始','结束','帧数','注释'],[[s,stampstr(x),stampstr(x+d),round(d*24),'按场内时钟逐帧采集'if s in ['desk','rail','eye']else'离线页面操作']for x,s,d in ROLLS])
    csvfile(TEAM/'交付清单.csv',['顺序','相对 deliverables','字节'],[[j,*a]for j,a in enumerate(jsindex(),1)])
def fitpaper(a,k,x,y,w,h):
    im=pagefile(k);hh,ww=im.shape[:2];r=min(w/ww,h/hh)
    v=cv.resize(im,(round(ww*r),round(hh*r)),interpolation=cv.INTER_AREA);ih,iw=v.shape[:2]
    stamp(a,v,x+(w-iw)*.5,y+(h-ih)*.5)
def person(t):
    return next((s for i,s in EYELOG[::-1]if t>=i),'')
def footer(a,t,i,txt=None):
    box(a,0,965,1920,115,'#121d1e')
    box(a,0,964,1920,2,'#405959')
    title(a,61,1003,'%02d'%i,30,'n',RED,1)
    title(a,127,1002,PICKS[i-1][1],28,'b',DUST,1)
    z=txt or person(t)
    w=tw(z,31,'b',1)
    assert w<1190,(z,w)
    title(a,518,1000,z,31,'b',WHITE,1)
    title(a,1852,1007,stampstr(int(t)),24,'m',CYAN,0,'r')
    box(a,0,1074,round(W*t/360),6,RED)
    return a

def label(a,id,category,caption,tint=RED,x=69,y=64):
    box(a,x,y,55,45,tint)
    title(a,x+27.5,y+22.5,id,26,'n',BLACK,0,'m',val='m')
    title(a,x+83,y+5,category,32,'t',WHITE,3)
    if caption:title(a,x+1,y+85,caption,21,'b',DUST,3)
def splitpaper(a0,t):
    v=flat(color='#111c1b')
    h,w=a0.shape[:2]
    a0=cv.resize(a0,(round(w*845/h),845),interpolation=cv.INTER_AREA)
    stamp(v,a0,round(1273-a0.shape[1]*.5),round(62+(1-easy(t,0,.39))*23))
    return v
def explain(a,x,y,txt,w=445,size=30):
    row=''
    for c in txt:
        if tw(row+c,size,'b',1)>w and row:
            title(a,x,y,row,size,'b',CREAM,1);row='';y+=size+16
        row+=c
    if row:title(a,x,y,row,size,'b',CREAM,1)
def openpiece(t,screen=False):
    a=negative('G',round(t*24)/24)
    # Keep the model inside its own black well.
    a=cv.resize(a,(1536,864),interpolation=cv.INTER_AREA)
    b=flat(color='#111918')
    stamp(b,a,456,41)
    vign(b,455,31,416,884,color='#111918',level=1,kind='L')
    vign(b,456,0,1464,99,color='#111918',level=1,kind='T')
    vign(b,456,825,1464,138,color='#111918',level=1,kind='B')
    badge(b,75,72,1.37)
    title(b,177,93,'合作伙伴预览',32,'b',CYAN,4)
    title(b,78,279,'十二号站',129,'t',PAPER,9)
    title(b,85,467,'STATION     12   /   02',30,'n',RED,4)
    if screen:
        title(b,85,823,'苏联科幻密室    /    70 分钟    /    4 至 7 人',34,'b',WHITE,1)
        title(b,1835,904,'十二号站    /    02    ·    Blender',24,'b',DUST,1,'r')
        return b
    title(b,85,620,'苏联科幻   ·   电影叙事',38,'b',WHITE,3)
    for i,(n,k)in enumerate([('70','分钟'),('4–7','人同行'),('150','m² 主题区')]):
        x=87+i*210;alpha=easy(t,.28+i*.29,.78+i*.29)
        title(b,x,748,n,55,'n',PAPER,0,'l',alpha)
        title(b,x,840,k,28,'b',DUST,1,'l',alpha)
    title(b,1836,862,'掀顶总装    /    Blender',23,'b',DUST,1,'r')
    return b
def workflow(t):
    x=68;step=int((t-6)/3);at=t-6-3*step
    a=flat(color='#101b1c')
    title(a,x,78,'astra6.3',71,'n',WHITE,-2)
    title(a,x,189,'制作流程     /     回风窗',28,'b',CYAN,2)
    name=['从玩家看到的事开始','拆出动作和触点','回到玩家眼位'][step]
    title(a,x,318,name,44,'t',CREAM,3)
    for j,u in enumerate(['演出时点','机关图纸','三维预演']):
        y=530+95*j
        ln(a,x,y-35,x+476,y-35,'#2e4845')
        title(a,x+7,y,'0'+str(j+1),30,'n',RED if j==step else DULL)
        title(a,x+95,y-1,u,31,'b',WHITE if j==step else DUST,3)
        if j==step:box(a,x+390,y+12,85,6,RED)
    title(a,x,862,'34:26    /    E   ·   J4',27,'n',PAPER,1)
    if step==0:
        q=next(q for q in get()['cues']if q['id']=='F-3426')
        x=657;y=64
        box(a,x,y,1194,849,'#202f2f')
        title(a,x+68,135,q['id']+'    /    '+q['clock'],36,'n',RED,2)
        title(a,x+66,236,'回风窗',65,'t',PAPER,6)
        title(a,x+68,382,q['player'],32,'b',WHITE)
        for i,(t1,line)in enumerate([('教授',q['actions']['V']),('灯光',q['light']),('机关',q['devices'][0]['call']+'    /    '+q['devices'][1]['call'])]):
            y=528+123*i
            ln(a,x+66,y-37,x+1120,y-37,'#536764')
            title(a,x+68,y,t1,28,'b',CYAN)
            title(a,x+193,y,line.replace('→','，'),27,'c',CREAM)
        stamp(a,flat(8,58,RED),x+27,507+int(123*min(2,math.floor(at*1.06))))
    elif step==1:
        fitpaper(a,'tech',624,44,1235,882)
    else:
        shot=negative('B5',(round(24*at)+131)/24)
        stamp(a,cv.resize(shot,(1248,702),interpolation=cv.INTER_AREA),611,125)
        title(a,611,865,'05    回风窗   /   工作光',26,'b',DUST,1)
    return a
KIT=[('全程台本','01','53 页贯通台本及两套变体'),('演出总谱','02','186 段，逐点对齐'),('空间图纸','03','32 张图和三维总装'),
     ('三维资产','04','232 份单体工程'),('机械与控制','05','14 张机械图，14 张电气图'),('影像与声音','06','16 卷放映带，两路声场'),
     ('双主视觉','07','两张海报与竖版先导片'),('玩家预演','08','8 个眼位，明暗各一版'),('完整介绍','09','三分钟正片与字幕')]
@lru_cache(9)
def mini(j):
    if j<3:return pagefile(['book','flow','plan'][j])
    if j==3:return negative('G',13.75)
    if j==4:return sample(D['05']/'分解/T2_090.jpg')
    if j==5:return spool('Q1a',24)
    if j==6:
        a=flat(1080,652,'#331412')
        for i,k in enumerate('AB'):stamp(a,poster(k,412),112+i*451,17)
        return a
    if j==7:return negative('B3',6.5)
    if j==8:return mark(2.875)
def grid3(t):
    a=flat(color='#121e1e')
    block=bound(int((t-15)/2.5),0,2)
    u=t-(15+block*2.5)
    label(a,'0'+str(block+1),['现场工作本','搭建与制作','展示与预演'][block],None)
    title(a,1834,73,'九组交付物   /   '+str(block*3+1)+' – '+str(block*3+3),26,'b',CYAN,2,'r')
    for j in range(block*3,block*3+3):
        k=j%3;x=69+k*601;g=easy(u,-.08+.097*k,.26+.058*k)
        b=95-math.floor(95*g);sy=236+b
        im=mini(j)
        stamp(a,inside(im,578,410,color='#172828'),x,sy,g)
        name,ix,details=KIT[j]
        title(a,x+4,sy+461,ix,41,'n',RED,1,'l',g)
        title(a,x+95,sy+454,name,48,'t',CREAM,3,'l',g)
        title(a,x+4,sy+547,details,29,'b',DUST,2,'l',g)
        ln(a,x+2,883,x+571,883,'#496661')
    return a
def bumper(t,code,s,desc,length):
    a=stock_colour(W,H,.37,.56).copy()
    wheel(a,302,526,530,.62-t*.134,'#652b23',.3+.7*t/length)
    title(a,306,532,code,221,'f',RED,4,'m',val='m')
    title(a,937,371,'十二号站   /   合作演示',29,'b',DUST,3)
    title(a,930,462,s,92,'t',PAPER,6)
    title(a,934,648,desc,33,'b',WHITE,2)
    return fade(a,edge(t,0,length,.17,.26))
def lead(i):
    t=i/24
    if t<6:a=openpiece(t)
    elif t<15:a=workflow(t)
    elif t<22.5:a=grid3(t)
    else:return bumper(t-22.5,'02','进入故事','完整介绍   ·   三分钟   ·   含剧透',1.5)
    return fade(footer(a,t,1),edge(t,0,22.5,.32,.18))

@lru_cache(30)
def shotnotes(key,rough):
    base=ACQ/key
    if rough and not (base/'frames.json').is_file():base=ACQ/('proof-'+key)
    meta=json.loads((base/'frames.json').read_text())
    if not rough:
        expected=next(round(d*24)for a,k,d in ROLLS if key==k)
        assert len(meta)==expected,(key,len(meta),expected)
    return base,meta
def cursor(a,pos,dt):
    if not pos:return
    x,y=(round(z)for z in pos)
    if 0<=dt<13:
        g=dt/13;v=a.copy()
        cv.circle(v,(x,y),round(13+g*28),bgr(RED),3,cv.LINE_AA)
        cv.addWeighted(a,g,v,1-g,0,a)
    pts=np.asarray([(1,1),(5,31),(11,24),(17,36),(24,32),(17,21),(30,20)],np.int32)+np.array([x,y],np.int32)
    cv.polylines(a,[pts],True,bgr('#030707'),5,cv.LINE_AA)
    cv.fillPoly(a,[pts],bgr(CREAM if dt<0 or dt>4 else RED),cv.LINE_AA)
def deskframe(t,r=False):
    x,k,d=next((x,k,d)for x,k,d in ROLLS if x<=t<x+d)
    start=round(x*24);offset=round(t*24)-start
    base,rows=shotnotes(k,r);row=min(rows,key=lambda p:abs(p['f']-offset))if r else rows[offset]
    z=sample(base/row['file'])
    assert z.shape==(980,1920,3),(k,z.shape)
    a=flat();a[:965]=z[:965]
    cursor(a,row['xy'],row['pulse'])
    i=max(i for i,(a0,y,n)in enumerate(PICKS,1)if a0<=t)
    return footer(a,t,i)
def receipt(t):
    row=bound(int((t-322)//2),0,4)
    file,small,section,pg,big,ex=SHEETS[row]
    vertical=file in ('director','voice')
    a=flat(color='#111c1e');v=t-(322+row*2)
    label(a,'%02d'%(row+14),small,section)
    x=74;headx=1285 if vertical else 0
    # Portrait pages carry their related object still next to the work note.
    if vertical:
        im=negative('B5',8.5)if row==0 else sample(ED/'papers'/'director.jpg')
        if row:
            im=sample(next((D['04']/'场景图').glob('05_*_检视.jpg')))
        stamp(a,cv.resize(im,(791,445),interpolation=cv.INTER_AREA),x,414)
        xx=991
        fitpaper(a,file,xx,41,823,878)
    else:fitpaper(a,file,633,56,1236,855)
    title(a,x,231,big,49 if vertical else 44,'t',PAPER,3)
    title(a,x,328,ex,27,'b',DUST,2)
    if not vertical:
        title(a,x,531,pg if file=='power'else 'P. '+pg,102,'n',CYAN)
        title(a,x,737,'应用位置',23,'c',DULL,2)
        title(a,x,800,{'power':'05  机电   /   回风窗','cost':'01  剧本   /   贯通走法','contact':'01  剧本   /   道具表'}[file],27,'b',PAPER,1)
    elif file=='director':title(a,x,890,'J4  /  软网与替袖',24,'b',DUST)
    else:title(a,x,890,'R16 – R18   /   复用录音',24,'b',DUST)
    return footer(a,t,14+row)
@lru_cache(1)
def ledgerboard():
    records=jsindex()
    blocks=[];i=1
    for path,group in groupby(records,key=lambda v:Path(v[0]).parent.as_posix()):
        allrows=list(group)
        blocks.append(['dir',path,len(allrows)])
        for j in range(0,len(allrows),3):
            block=allrows[j:j+3]
            blocks.append(['row',i,block]);i+=len(block)
    assert i-1==len(records)
    pack=flat(1812,38*len(blocks),'#0f191a')
    chosen=[]
    for r,(kind,n,vals)in enumerate(blocks):
        y=r*38
        if kind=='dir':
            box(pack,0,y,1812,37,'#253735')
            title(pack,12,y+7,'交付根目录'if n=='.'else n.replace('/','  /  '),23,'b',CYAN,1)
            title(pack,1798,y+8,str(vals)+' 份',21,'b',PAPER,0,'r')
        else:
            for j,(name,size)in enumerate(vals):
                ix=n+j;fn=Path(name).name
                x=j*606+12
                chosen.append((ix,name))
                title(pack,x,y+11,'%04d'%ix,17,'m',DULL)
                h=22
                while tw(fn,h,'c')>531:h-=1
                assert h>=16
                title(pack,x+56,y+8,fn,h,'c',CREAM)
                ln(pack,x,y+36,x+564,y+36,'#253634')
    assert [s for i,s in chosen]==[s for s,_ in records]
    assert [i for i,s in chosen]==list(range(1,len(records)+1))
    return pack,len(blocks)
def scroll_y(rows,f):
    visible=21
    # Leave every filename still for >=10 frames. Include each section head.
    parts=math.ceil(rows/visible)
    interval=(355-332)*24-68
    stops=[round(j*(rows-visible)/(parts-1))for j in range(parts)]
    assert max(b-a for a,b in zip(stops,stops[1:]))<=visible
    t=f/interval*parts;j=bound(int(t),0,parts-1)
    v=easy(t%1,.52,.985)
    y=round(38*tween(stops[j],stops[min(j+1,parts-1)],v))
    return y,j+1,parts
def indexframe(t):
    led,rows=ledgerboard();f=round((t-332)*24)-68
    y,j,n=scroll_y(rows,f)
    a=flat(color='#0f191a')
    badge(a,57,52,1.12)
    title(a,157,57,'交付目录',40,'t',WHITE,6)
    title(a,386,72,'共 '+format(len(jsindex()),',')+' 份文件',25,'b',CYAN,2)
    title(a,1839,66,'%02d   /   %02d'%(j,n),24,'n',DUST,1,'r')
    stamp(a,led[y:y+21*38],54,142)
    return footer(a,t,19,'完整文件名按目录排列。暂停查看，或在首页搜索。')
def endpiece(t):
    a=negative('G',(507+round(24*(t-355)))/24)
    vign(a,0,0,1262,H,level=.96,kind='L')
    vign(a,0,0,W,H,level=.19,kind='F')
    g=easy(t,355,355.51)
    badge(a,92,105,1.34,RED,g)
    title(a,94,372,'十二号站',117,'t',CREAM,12,'l',g)
    title(a,98,546,'第 二 版    /    合 作 评 审',32,'c',RED,2,'l',g)
    title(a,98,767,'打开交付文件夹里的 index.html',32,'b',WHITE,2,'l',g,.9)
    title(a,100,845,'模型与图纸供创意评审，载人前须另行工程验证。',24,'c',PAPER,2,'l',g,.82)
    return fade(a,edge(t,355,360,.25,.78))
def outpart(n,r=False):
    t=204+n/24
    if t<208:return bumper(t-204,'03','打开工作台','本地运行   /   以七人场贯通走法为例',4)
    if 320<=t<322:return bumper(t-320,'14','给排练组的资料','导演、机电、录音、服装与道具',2)
    if 322<=t<332:return receipt(t)
    if t>=355:return endpiece(t)
    if n>=(332-204)*24+68:return indexframe(t)
    return deskframe(t,r)

def partner_mix():
    a=Trackmix(24,'opening')
    a.add('S03',0,-2,0,0,24,.19,.93)
    for s in [(25,.18,-12),(7,2.4,-18,-.45,4.2),(33,5.89,-15,-.46),(17,8.98,-14,.42),(27,12.32,-13,-.3),(3,14.85,-9),(25,17.47,-14),(18,19.87,-16,-.55),(21,22.48,-12)]:
        a.effect(*s)
    a.actual(5,12,3,131/24,-7)
    a.write(-19.8)
    m=Trackmix(156,'operation')
    m.add('S03',0,-3.7,0,0,27,.31,1.16)
    m.add('S03',41,-4,0,30,64,.75,1.37)
    m.add('S03',116,-3,0,54,40,.24,2.3)
    m.gain([(0,0),(18,-.74),(26,-6),(49,-1),(62,0),(86,0),(88,-3),(105,-4.5),(117,0),(148,0),(152,-1.33),(156,-4.4)])
    # Same source samples as the local viewer. 26:31 through 26:45 is one continuous take.
    m.add(ambi('A',1591,14),27,0,0,0,14,.025,.097,'七十分钟 A 路 / 26:31')
    m.add('M03',103+52/24,-4.35,0,0,121/24,.022,.22)
    m.add('M06',103+173/24,-4.1,0,0,139/24,.035,.38)
    for z in [(25,3.98,-16),(3,8.23,-16,.42,.5),(33,11.92,-17,-.28),(17,41.25,-20,.45),(35,45.7,-17,-.43),(17,47.88,-14),(11,50,-19,.32,4.25),(25,53.96,-15),(24,62.8,-20,-.38,3.3),(15,66.3,-23,.61),(13,73,-18,-.28,3.24),(17,76.18,-18,.43),(26,87.22,-20),(22,91.38,-17,-.38),(22,98.31,-17,.34),(17,116,-14),(17,117.91,-17,.17),(17,119.92,-17,-.21),(17,121.94,-17,.11),(17,123.93,-17,-.24),(17,125.9,-17,.15),(25,127.935,-19),(11,131.17,-20,.22,14.5),(3,150.96,-15,.35),(25,153.83,-12,.31)]:
        m.effect(*z)
    m.write(-20.37)
def join_sound():
    # S01 with the show's local event layers was mixed at picture lock.
    wavs=[]
    for key,d in [('opening',24),('feature',180),('operation',156)]:
        p=ED/(key+'.wav')
        s,u=wavfile.read(p,mmap=True)
        assert s==48000 and u.dtype==np.int16 and u.shape==(d*48000,2),(s,u.shape)
        wavs.append(u)
    dst=ED/'agency.wav'
    wavfile.write(dst,SR,np.concatenate(wavs))
    return dst
def recap(proof_only=False):
    lengths=defaultdict(list)
    for st,k,d in ROLLS:
        if proof_only and not(ACQ/k/'frames.json').is_file():continue
        base,rows=shotnotes(k,False)
        frames={row['file']for row in rows};assert frames and all((base/f).is_file()for f in frames)
        for row in rows:
            if row['xy']:assert 0<=row['xy'][0]<1920 and 0<=row['xy'][1]<965,(k,row)
        lengths[k].extend(rows)
        print('RGB',k,len(rows),len(frames),flush=True)
    if lengths['rail']and lengths['desk']:
        a=lengths['desk'];b=lengths['rail'];c=lengths.get('eye')
        assert all(v['mode']=='plan'for v in a+b)
        assert [i['v']for i in a]==[1]*120+[60]*240+[1]*96
        assert [j['f']for j in a[1:]if abs(j['t']-a[j['f']-1]['t'])>3]==[180,240,288]
        assert all(not r['audio']for r in a[:360])and all(r['audio']=='A'for r in a[360:]+b)
        cont=a[360:]+b+(c[:120]if c else[])
        assert max(abs(z['t']-1591-i/24)for i,z in enumerate(cont))<.00001
        if c:
            assert all(z['mode']=='player'for z in c)
            assert all(z['audio']=='A'for z in c[:120])
            assert c[-1]['t']==2070
            assert sum(abs(v['t']-u['t'])>15 for u,v in zip(c[119:],c[120:]))>40
    if lengths['tree']:
        assert lengths['tree'][-1]['total']==len(jsindex()),'Redo tree and open last'
    if lengths['log']:
        assert [x['tab']for x in lengths['log']]==['paths']*48+['scene']*48+['sides']*48
        assert all(x['t']==2070 for x in lengths['log'])
    if lengths['library']:
        assert len([q for q in lengths['library']if q.get('sound')=='M03'])==121
        assert len([q for q in lengths['library']if q.get('sound')=='M06'])==139
    if lengths['machine']:assert {(x['unit'],x['phase'])for x in lengths['machine']if 'unit'in x}=={(a,b)for a in ['T1','T2']for b in ['wide','close']}
    if lengths['orbit']:assert len(set(x.get('yaw')for x in lengths['orbit'][72:]))==72
    if lengths['rooms']:assert {q['scene']for q in lengths['rooms']if 'scene'in q}=={'百叶窗','凹枕'}
    if lengths['cast']:assert {q['slice']for q in lengths['cast']if 'slice'in q}=={0,2,4,6}
    if not proof_only:
        assert len(lengths)==len(ROLLS)
        log=[]
        for st,k,d in ROLLS:
            for q in lengths[k]:
                if k not in ('desk','rail','eye','log'):continue
                log.append([round(st*24)+q['f'],stampstr(st+q['f']/24),k,q['f'],q.get('t'),q.get('mode',q.get('tab','')),q.get('cue',q.get('title','')),q.get('v',''),q.get('audio','')])
        csvfile(TEAM/'联排画面对时.csv',['全片帧 0','片时','区域','局帧 0','场秒','视图','段','倍率','声轨'],log)
def record(k):
    hd=k=='lead'
    if hd:pages()
    else:recap();breakdown()
    if not (ED/'operation.wav').is_file():partner_mix()
    tag='lead'if hd else'tail'
    u=ED/('opening.wav'if hd else'operation.wav')
    w=E1 if hd else E2;n=24 if hd else 156;cb=lead if hd else outpart
    c=Cut(tag,w,n,'十二号站 · 合作介绍','分段导览。',[(0,'演示')],u,crf=15.5)
    for j in range(n*24):c.frame(cb(j))
    c.close(0)
def command(base):
    return ['ffmpeg','-nostdin','-v','error','-threads','2',*base]
def splice():
    assert E1.is_file()and E2.is_file()and FILM.is_file()
    breakdown()
    wave=join_sound()
    manifest=ED/'join.txt'
    manifest.write_text('ffconcat version 1.0\n'+''.join("file '"+p.as_posix()+"'\nduration "+str(d)+"\n"for p,d in [(E1,24),(FILM,180),(E2,156)]))
    meta=infofile('agency','十二号站 · 合作伙伴演示','完整三分钟介绍与离线总览导览。视频包含完整剧情，所有演出均为数字预演。',[(t,s)for t,s,v in PICKS],360)
    tmp=ED/'360.mp4'
    # The discarded source AAC has a 1024-sample priming packet. Concat
    # reports a negative container start time, although video starts at 0.
    # Preserve the native video PTS and align it with the new PCM mix.
    sp.run(command(['-y','-copyts','-f','concat','-safe','0','-i',str(manifest),'-i',str(wave),'-i',str(meta),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-ar','48000','-c:a','aac','-b:a','192k','-movflags','faststart',str(tmp)]),check=True)
    test(tmp,8640)
    check_origin(tmp)
    tmp.replace(HD)
def check_origin(p):
    from fractions import Fraction
    s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
    av={f['codec_type']:f for f in s if f['codec_type']in ('audio','video')}
    assert len(av)==2 and all(int(f['start_pts'])==0 for f in av.values()),p
    base=Fraction(av['video']['time_base'])
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',str(p)])
    pts=sorted(int(line.split(b',')[0])for line in raw.splitlines()if line)
    assert len(pts)==8640 and all(t*base==Fraction(j,24)for j,t in enumerate(pts)),p
def packet_hash(p,at,d):
    # compare decoded pictures, independent of container headers and B-frame order
    lines=sp.check_output(command(['-ss',str(at),'-i',str(p),'-t',str(d),'-an','-pix_fmt','yuv420p','-threads','2','-f','framemd5','-'])).decode().splitlines()
    return [s.split(',')[-1].strip()for s in lines if s and s[0]!='#']
def verify():
    recap()
    a=packet_hash(FILM,0,180);b=packet_hash(HD,24,180)
    assert len(a)==4320 and a==b,(len(a),len(b),sum(x!=y for x,y in zip(a,b)))
    notes=[['项目','实测'],['介绍片 4320 帧在高清版里逐帧相同','是']]
    for p in [HD,SEND]:
        size=test(p,8640)
        check_origin(p)
        st=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(p)]))
        assert [(round(float(x['start_time'])),x['tags']['title'])for x in st['chapters']]==[(t,s)for t,s,v in PICKS]
        q=read_audio(p,231,14)
        ref=ambi('A',1591,14)
        assert q.shape==ref.shape
        corr=np.corrcoef(q.reshape(-1),ref.reshape(-1))[0,1]
        assert corr>.91,corr
        notes+=[[p.name+' · 章节',len(st['chapters'])],[p.name+' · 帧数',8640],[p.name+' · 音画起点与逐帧时标','均从零开始，24 帧/秒'],[p.name+' · A 路相关系数',round(corr,5)],[p.name+' · 字节',size]]
    totalrows=ledgerboard()[1];display=defaultdict(int)
    for i in range(484):
        y,j,n=scroll_y(totalrows,i)
        for h in range((y+37)//38,min(totalrows,y//38+21)):display[h]+=1
    assert len(display)==totalrows and min(display.values())>=9
    notes+=[['目录收录文件数',len(jsindex())],['清单每行完整入画最少帧数',min(display.values())]]
    csvfile(TEAM/'核对记录.csv',notes[0],notes[1:])
if __name__=='__main__':
    for arg in sys.argv[1:]:
        {'test':lambda:recap(True),'pages':pages,'mix':partner_mix,'lead':lambda:record('lead'),'tail':lambda:record('tail'),'join':splice,'share':lambda:reduce(HD,SEND,96400000,8640),'check':verify}[arg]()
