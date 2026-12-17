"""Handheld PDF. All highlights come from model or action renders, no painted
substitutions. Bones are projected from the same .blend during that exposure."""
from paper import *
import csv,sys,json,io,math
from PIL import Image
from pypdf import PdfReader
import hashlib
P=D['04'];SC=P/'场景图';kit=TEMP/'folio'
kit.mkdir(exist_ok=True)
art=TEMP/'setphotos'
W,H=150,216
gap=10;xx=130
bg='#101b1c';text='#f8f3e5';brick='#eb7957';lake='#9ed5c8';fg='#273f41'
gray='#96aba7';pap='#eaeae0';ochre='#ae452a'
test='test'in sys.argv
proof=kit/'modelbook.pdf'if test else P/'十二号站_模型摄影集.pdf'
p=Page(proof,'十二号站　/　造型、场景与演出',W,H)
provenance={}
def load(f):return json.loads((P/f).read_text())
inv=load('inventory.json')|load('手持与替件.json')|load('片场道具.json')
def sc(i,k='检视'):return next(SC.glob(f'{i:02}_*_{k}.jpg'))
def still(i):return next((P/'片场照').glob(f'{i:02}_*.jpg'))
def snap(id,view='desk',suffix='jpg'):
    f=art/f'{id}-{view}.{suffix}'
    if test and not f.exists():f=TEMP/'testphotos'/f.name
    return f
def native(t,i):
    f=TEMP/'render'/t/('%04d.jpg'%i)
    if test and not f.is_file():
        if t.startswith('T'):return D['05']/'分解'/(t+'_%03d.jpg'%i)
        if t.startswith('D'):return TEMP/'render'/('B'+t[1:])/f.name
    assert f.stat().st_size>800,f
    return f
def pic(path,x,y,w,h,pin=(.5,.5),fit='cover',wide=None):
    q=Path(path)
    assert q.exists(),q
    provenance.setdefault(p.n,[]).append((str(q.relative_to(OUT)if q.is_relative_to(OUT)else q.relative_to(TEMP))))
    # Retain gamma and composition. Control PDF filesize by re-encoding
    # large exposures close to their actual size on the page.
    sx=wide or max(580,round(max(w,h)*(5.3 if test else 10.7)))
    key=hashlib.sha224((str(q)+str(q.stat().st_mtime_ns)+str(sx)).encode()).hexdigest()[:22]
    file=kit/(key+'.jpg')
    if not file.exists():
        with Image.open(q)as a:
            a.thumbnail((sx,sx),Image.Resampling.LANCZOS);a.convert('RGB').save(file,quality=90 if test else 93,subsampling=0,optimize=True)
    p.image(file,x,y,w,h,fit=fit,pin=pin)
def L(x,y,s,size=4.15,c=text,f='c',al='l',mx=0):
    v=p.label(x,y,s,size,c,f,al,maxw=mx)
    assert v<=(W-x+.12 if al=='l'else x+.12 if al=='r'else 2*min(x,W-x)+.12),(p.n,s,v)
def para(x,y,s,w,size=4.14,dy=6.71,c=text,low=15.5):
    t=y
    rows=split(s,w,size,'c')
    for a in rows:L(x,t,a,size,c,mx=w);t-=dy
    assert t+dy>=low,(p.n,s,t+dy)
    return t
def folio(section,cn,rev=False):
    p.mark('%02d  '%p.n+cn)
    paper=pap if rev else bg
    pen=bg if rev else text
    note=fg if rev else gray
    hot=ochre if rev else brick
    p.box(0,0,W,H,paper);p.box(10,202.6,3.8,3.8,hot)
    L(16.15,203,'十二号站',3.72,pen,'b')
    L(140,203,section,3.32,note,'m','r')
    p.line(10,13,140,13,ASH if rev else '#48615c',.195)
    L(10,6.5,'STATION    12    /    02',3.04,note,'m')
    L(140,6.48,'%02d    /    28'%p.n,3.23,hot,'n','r')
def title(t,sub='',reverse=False):
    L(9.65,187.5,t,9.45,bg if reverse else text,'s',mx=128 if not sub else 98)
    if sub:L(140,188,sub,3.6,ochre if reverse else lake,'n','r',37)
def tag(x,y,t,w=14):
    p.box(x,y,w,6.6,bg);L(x+2.3,y+1.75,t,3.16,lake,'n',mx=w-4.2)
def model(key):return str(inv[key]['title']).strip()
def openbook():
    p.mark('01  十二号站')
    p.box(0,0,W,H,bg)
    pic(snap('M','portrait'),0,68,150,148,wide=1700)
    p.box(0,68,150,1.09,brick);L(10.5,201,'S T A T I O N   1 2',3.6,text,'n')
    L(140,201,'02',3.9,text,'n','r')
    L(9,42.4,'十二号站',17.4,text,'s')
    L(139,46,'MODEL',4.0,brick,'n','r');L(139,40,'STUDIES',4.0,brick,'n','r')
    L(10.8,28,'模型摄影集',5.63,text,'b')
    L(10.8,12.4,'布景    /    造型与替件    /    座椅机构    /    玩家眼位',3.69,gray)
    p.next()
    folio('01    /    SPACE','一座站，两次进井')
    title('一座站，两次进井','15 × 10 m')
    pic(SC/'00_掀顶总装.jpg',0,94,150,86,fit='contain',wide=1780)
    L(10,87.1,'01',4.7,brick,'n');L(22,87.2,'曲折的观众路线',5.17,text,'b')
    para(10,77,'躲沙暴的候车室通向井舱。下井时窗外是向上掠过的门，回程时方向倒过来。两次用同一间小屋，把位置省给窗后的演员。',129.8,4.08,6.48,low=57)
    L(10,50,'02',4.7,brick,'n');L(22,50.1,'演出要借用多大的后台？',5.17,text,'b')
    para(10,40,'图中 150 平方米只算主题区。有外廊时可从北侧和东侧绕行。没有外廊可看内循环版。出口、候场、库房、机房和建筑条件仍需按实址复核。',129.4,4.05,6.48,low=18)
    p.next()
def space():
    for idx,(ttl,a,b,label0,label1,k1,k2,desc)in enumerate([
        ('背后的那双手',1,3,'交班的棉衣','有星记的门','H','X','让第一只手从空衣领里伸出来。进井后，教授侧身挡住带星记的门。一个动作比一块标牌更早说明这里有人来过。'),
        ('转弯以后看哪里',13,14,'只给一截墙角','把声音留在岔口','W','E','进路只露一截暖气管，往前走才看见更远的灯。队尾拐过来以后，第二个方向再响。一次只让一个地方值得回头。'),
        ('同一分钟，两间屋',6,9,'西边留给实验记录','东边留给家里的话','A','B','从 19:30 到 31:30，两路同时走。A 路的百叶能从银幕变回真窗，B 路的帘子遮住床头。留出同一段静候，给两个完全不同的发现。'),
        ('最后一张照片',11,19,'他们站上合影的位置','镜头空等了一会儿','C','C','摄影机和家里的相机对准同一个方向。先让玩家记住红衣姐姐站在哪一侧，再把注意力交给她头顶的两根手指。')
    ]):
        folio('01    /    SPACE',ttl,True);title(ttl,'LIGHT STUDY',True)
        for y,id,sub,code in [(119.2,a,label0,k1),(51.5,b,label1,k2)]:
            pic(sc(id),10,y,130,61,wide=1440);tag(10,y,('%02d'%id),10)
            L(10,y-5.65,sub,3.74,fg,'b')
            L(140,y-5.65,'04   /   场景图     %02d'%id,3.14,ochre,'c','r')
        para(10,35,desc,129.7,4.02,6.49,fg,17)
        p.next()
def line():
    folio('02    /    CAST','五个轮廓')
    title('先看轮廓','5 × 37')
    pic(TEMP/'render/gallery/T-0315.jpg',0,97.1,150,84.375,wide=1630)
    L(10,89,'同一排灯下的五个人',5.54,text,'b')
    para(10,79.6,'左起为伏行体、维克托、阿妮亚、莉达和铝罐。表中的高度取本册站姿或伏姿模型的几何包围盒。造型高度包括帽饰和外装。',129,4.17,6.67,gray,61)
    for j,k in enumerate('UVNLM'):
        x=10+j*26.62
        m=json.loads(snap(k,'front','json').read_text());u,v=m['dimensions']
        h=v[2]-u[2]
        p.box(x,44,23.25,h*5.75,brick if k in 'LM'else lake)
        L(x,37.1,model(k),3.89,text,'b');L(x,29.2,'%.2f m'%h,3.92,lake,'n')
    L(10,18.6,'衣服与肢体轮廓用于排演。演员身高和动作幅度在试装后确定。',3.4,gray)
    p.next()
def anatomy(file,x,y,w,h):
    bones=json.loads(file.read_text())['bones'];assert len(bones)==37
    p.c.saveState();p.c.setFillColor(HexColor(bg));p.c.setFillAlpha(.58)
    p.c.rect(x,y,w,h,fill=1,stroke=0);p.c.restoreState()
    points=[]
    for k,(a,b)in bones.items():
        ra=(x+w*a[0],y+h*a[1]);rb=(x+w*b[0],y+h*b[1])
        if min(*a,*b)<-.005 or max(*a,*b)>1.005:continue
        points.append((k,ra,rb))
    for k,a,b in points:
        fine=k.startswith(('f0','f1','f2','f3','f4','tip'))
        p.line(*a,*b,bg,.64 if fine else .93)
        p.line(*a,*b,lake if not fine else '#f7cc99',.25 if fine else .47)
        p.circle(*a,.34 if fine else .73,brick if k in ('hips','head','hand.R','hand.L')else text,bg,.126)
def cast():
    cases=[
        ('V','动作从手里开始','镜片、灰巾和旧外套','用缺角的方戒把井下这个老人和旧卷中扶正受试者下巴的人连起来。对准手和袖口。脸可以留在阴影里。','E02    Y04    Y05'),
        ('N','一件很难认错的红外套','短发、厚领和折起的衣襟','井下第一次见她，先看见的是钥匙上那截红穗。到放映厅，她没有回头，一只手慢慢伸到身后。','Y02    Y03    Y28'),
        ('L','把背留给玩家','布腕、破肩和一只长手','昏暗里先让玩家看见那双手会做什么。她把枕头扶回去，把父亲往里拖，最后再比一次兔耳朵。','Y19    Y22'),
        ('M','想进门就得先低头','窄长铝筒、软管和铅灰色衣身','他原来是人。实验后全身溃烂，衣服收住渗液。半米长的铝筒接在肩架上。用隔窗、遮挡和延长件做出两米半的轮廓。','Y21    A07'),
        ('U','一只从低处探出的手','弯背、折肘和深色面罩','先让一截前臂在低窗里收回，再让声音绕到侧面。利用假肢和窗台高差，演员能在两次亮相之间直起腰。','Y18')
    ]
    for k,sub,rim,txt,refs in cases:
        t=inv[k]
        folio('02    /    CAST     '+k,t['title'])
        title(t['title'],f"{t['tris']:,} TRI")
        x=10;y=75.5;w=62.8;h=w*1616/976
        pic(snap(k,'front'),x,y,w,h)
        pic(snap(k,'portrait'),75,y+h-51.6,65,51.6)
        a=30.4;zz=a*1616/976
        pic(snap(k,'side'),75,y,a,zz)
        pic(snap(k,'side'),107.2,y,a,zz)
        anatomy(snap(k,'side','json'),107.2,y,a,zz)
        L(10,69,rim,3.75,lake,'b',mx=99)
        L(140,69,'37 BONES',3.55,gray,'m','r')
        L(10,55,sub,6.22,text,'s')
        para(10,44.5,txt,129.5,4.24,6.64,low=24.5)
        L(10,18.6,'关联物件',3.49,gray);L(31.4,18.6,refs,3.49,brick,'n')
        L(140,18.6,k+'    /    '+t['file'],3.3,gray,'c','r')
        p.next()
def props():
    tables=[
        ('让声音带路','一声电话，两次快门','第一响带我们走向井下。第二次响起的快门，把一次人体实验和一张家庭照接在了一起。',[
            ('E02','转盘电话'),('A02','洗印室的放映机'),('C03','放映厅的相机'),('Y25','合影与卡套')]),
        ('足够认出来就好','很多物件只亮几秒','先拿掉那些要求玩家读懂的字。剩下的线头、裂口、形状和颜色，都能在第二次出现时被认出来。',[
            ('Y04','缺口方戒'),('Y03','拴红穗的钥匙'),('Y05','旧眼镜与替镜'),('Y07','挡风小方巾'),('Y19','布腕与红线'),('Y21','铝筒与肩架')]),
        ('一件道具，两种拿法','把危险的部分留在窗后','替袖、替领和前臂都能单独拆出来。相机也另做了一台给演员拿。大幅运动只发生在被隔开的景窗里。',[
            ('Y18','低位假前臂'),('Y22','破肩和靠垫'),('Y23','围巾替领'),('Y20','相机滑座'),('Y14','家用母带'),('Y28','随身照相机')])]
    for no,(title0,t2,body,ids)in enumerate(tables):
        folio('03    /    OBJECTS',title0,True);title(title0,'P / %02d'%(no+1),True)
        z=len(ids)==6
        dy=45.45 if z else 62.2
        for j,(k,who)in enumerate(ids):
            x=10+(j%2)*66.32;h=36.9 if z else 49.42;y=180.2-h-j//2*dy
            if z:
                p.box(x,y,63.68,h,'#d6dcd4')
                meta=json.loads(snap(k,'desk','json').read_text())
                lo,hi=meta['dimensions']
                m=max(u-v for u,v in zip(hi,lo))*1000
                pic(snap(k),x,y,h*9/7,h,fit='contain')
                L(x+55.61,y+26.1,k,4.48,ochre,'n','c')
                p.line(x+51.84,y+21.6,x+59.5,y+21.6,ASH,.255)
                L(x+55.61,y+13.85,'%.0f'%m,4.12,bg,'n','c')
                L(x+55.61,y+8.24,'mm',3.19,fg,'m','c')
                L(x,y-5.33,who,3.69,bg,'b',mx=59)
            else:
                pic(snap(k),x,y,63.68,h,fit='contain')
                L(x,y-5.59,k,3.67,ochre,'n')
                L(x+10.3,y-5.49,who,3.63,bg,'b',mx=50)
        if z:L(140,40.08,'尺寸为最长边',3.24,fg,'c','r')
        u=39.8 if z else 48.9
        L(10,u,t2,5.28,ochre,'s')
        para(10,u-8.4,body,129.4,3.94,6.21,fg,16.8)
        p.next()
    folio('03    /    CONTINUITY','两截灰围巾')
    title('两截灰围巾','34:26')
    pic(native('B5',86),10,111,130,69)
    L(10,104.7,'回风窗    /    窗外只看得到衣领被一把抄住。',3.73,gray)
    for n,(k,note)in enumerate([('Y01','留在铁网上'),('Y02','垫到他脑后')]):
        x=10+66.24*n
        pic(snap(k),x,55,63.76,41.4)
        L(x,48.72,k,3.78,brick,'n');L(x+11,48.74,note,3.7,lake,'b')
    para(10,36.9,'分路前，阿妮亚撕开围巾，扔给父亲一截。窗后出了事，她把自己那截塞进门。等玩家看见两截还在不同的地方，才明白那只手为什么要抢人。',129,4.15,6.52,low=16.2)
    p.next()
def machinery():
    rows=list(csv.DictReader((D['05']/'十秒刚体取样.csv').read_text(encoding='utf-8-sig').splitlines()))
    for i,(what,at,lead,about,ids)in enumerate([
            ('井舱升沉','09:12','井壁往上，坐的人往下','沿四处导向升沉。同步传动带动丝杠，承架只做竖直移动。窗外星记和座面变化稍稍错开，给身体留下一次迟到的反应。','21 组     /     M01–03     /     E03'),
            ('放映席俯仰','51:12','椅背跟着画面偏过去','由小齿轮驱动输出轮，再把力矩送到两端支承的通轴。三张椅子在同一架子上一起倾斜，回到原位后留出一段完全静止的时间。','19 组     /     M04–06     /     E04')],1):
        t='T'+str(i)
        folio('04    /    RIDE     '+t,what)
        title(what,at)
        pic(D['05']/'分解'/(t+'_090.jpg'),10,107.2,130,73.12,wide=1516)
        tag(10,107.2,'F090',14)
        L(10,100.2,'虚拟分解',3.94,lake,'b');L(140,100.2,ids,3.36,gray,'c','r')
        L(10,88.2,lead,5.62,text,'s')
        para(10,79.35,about,129.82,4.01,6.46,low=57)
        stamps=[float(r['视觉目标'])for r in rows if r['机型']==t];assert len(stamps)==241
        p.box(10,29.9,130,26,'#223233')
        mid=43.18 if i==1 else 52.35
        p.line(14,mid,136,mid,STEEL,.21)
        for x in range(0,11):p.line(14+12.2*x,32,14+12.2*x,53,'#415752',.15,dash=(.44,1.14))
        p.pathline([(14+122*n/240,mid+y*(.527 if i==1 else 14.8))for n,y in enumerate(stamps)],brick,.59)
        L(10,24.5,'升沉    −19 至 +19 mm'if i==1 else'俯仰    −1.3° 至 0°',3.67,lake)
        L(140,24.64,'0    /    5    /    10 s',3.36,gray,'m','r')
        L(10,17.54,'图中是一组三联席。曲线仅为预演目标。现场须另行校核，保留固定席。',3.29,gray)
        p.next()
TIPS=[
 (166,'袖子还垂着，手从哪里来？','看衣架先停，再看领口。亮上一瞬就够了。玩家还没有进井，也不需要知道哪一只手是真的。'),
 (109,'星记经过，却没有停','带星的门本该是停靠的地方。教授比任何人都早一步把手举起来。他知道下一层有什么。'),
 (160,'百叶遮住半张旧片','投影中的人低下头。画面灭了，窗后还有一个得弯腰才能进来的人。铁筒最先接住那一道光。'),
 (156,'谁扶了枕头？','被面慢慢往下凹。一只长手在帘子下面伸出来，扶住快要掉下去的枕头。床边的姐姐刚好错过。'),
 (101,'围巾还在，人没了','灯照到抓衣领的那只手。玩家刚看清是谁站在窗后，人已经退到台面以下。挂在网上的灰巾还在摆。'),
 (121,'她把背留给我们','一边的铝筒压过来，另一边有只手贴住窗根。她张开双臂。脚下的白灯终于越过了转角。'),
 (157,'记住那两根手指','还是老照片里那一边。姐姐像小时候一样坐好，头顶慢慢长出两只兔耳朵。她不用回头。'),
 (81,'手隔着一层玻璃','两只手很近，始终碰不到。父亲在里面，姐姐在外面。接下来的那道闸，会把他们分开。')]
def live():
    info=list(csv.DictReader((D['08']/'镜头表.csv').read_text(encoding='utf-8-sig').splitlines()))
    for i,((n,mark,body),row)in enumerate(zip(TIPS,info),1):
        folio('05    /    PLAYER     %02d'%i,row['题'])
        title(row['题'],row['场时'])
        for mode,y,s in [('B',116.25,'工作光'),('D',49.65,'体验光')]:
            pic(native(mode+str(i),n),10,y,130,62.7,wide=1510)
            tag(10,y,s,18)
        L(10,39.5,mark,5.29,text,'s',mx=99)
        L(140,39.93,'F%04d'%(int(row['首帧'])+n),3.66,brick,'n','r')
        para(10,30.93,body,129.36,3.98,6.28,gray,16)
        p.next()
def end():
    folio('06    /    NEGATIVE','快门响完以后',True);title('快门响完以后','65:30',True)
    pic(still(19),10,87,130,94.2,wide=1522)
    L(10,80.5,'旧卷摄影    /    SHT',3.64,ochre,'b');L(140,80.6,'19    /    19',3.42,fg,'m','r')
    para(10,70.2,'这一刻已经离开玩家的眼睛。那张合影拍完了，镜头却没有停。原本只在姐姐头顶比兔耳朵的孩子，把手伸到了父亲头上。',129,4.28,6.91,fg,49)
    pic(still(10),10,17.7,44,25.5);pic(still(11),56,17.7,40,25.5);pic(still(14),98,17.7,42,25.5)
    p.next()
    folio('07    /    INDEX','从图回到模型')
    title('从图回到模型','BLENDER')
    pic(TEMP/'render/gallery/T-0583.jpg',10,109.0,130,70.12)
    for n,(num,title0,aside,side)in enumerate([
        ('01','看场地与摄影机','制作总工程　 /　场景 01、02、10 和 11','02'),
        ('02','查角色与手持替件','三维图鉴　 /　输入物号或演员姓名','07'),
        ('03','拆开两种座椅','制作总工程　 /　场景 05、06','17'),
        ('04','复看八个时刻','两版对照　 /　同一眼位下同步检查明暗','19'),
        ('05','追踪旧照片','制作总工程　 /　场景 04「旧卷摄影」','27')
    ]):
        y=98.8-16.1*n
        L(10,y,num,3.98,brick,'n');L(21.3,y,title0,4.55,text,'b');L(140,y,'P. '+side,3.5,lake,'n','r')
        L(21.3,y-6.4,aside,3.61,gray)
        p.c.linkRect('',f'p{int(side)-1:03d}',(10,y-8.6,140,y+5.5),relative=1,thickness=0)
    L(10,18.2,'模型画面均为数字预演。现场光量、距离、体感和视线需实地复排。',3.44,gray)
    p.next()
if __name__=='__main__':
    openbook();space();line();cast();props();machinery();live();end()
    assert p.n==29
    p.done()
    pdf=PdfReader(p.path)
    assert len(pdf.pages)==28
    assert len(pdf.outline)==28
    for j,page in enumerate(pdf.pages):
        assert len(page.extract_text())>26
        assert page.images and len(provenance[j+1])>0
        assert not any(q in page.extract_text()for q in ('\x00','\ufffd'))
    if not test:
        with (P/'模型摄影取景.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow(['图录页码','图版','取景来源','模型与关键帧'])
            for n,items in provenance.items():
                for j,v in enumerate(items,1):
                    src=v;p=Path(v)
                    if v.startswith('setphotos/'):
                        id=p.stem.split('-')[0];src=inv[id]['file']+'  /  F0'
                    elif v.startswith('render/gallery/'):src='展示摄影_02.blend  /  F'+p.stem[2:]
                    elif v.startswith('render/'):
                        mode=p.parts[1][0];i=int(p.parts[1][1:])
                        src=('十二号站_02_总装'if mode=='B'else'十二号站_02_压光预演')+'.blend  /  F%d'%((i-1)*240+int(p.stem)+1)
                    w.writerow([n,j,p.stem if v.startswith(('render/','setphotos/'))else v,src])
    print('plates',sum(len(v)for v in provenance.values()))
