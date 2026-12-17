"""Printable A3 check sheets and a single file register from the native objects.
All counts are read from the saved mesh inventories, not from CAD proxies.
"""
from paper import *
from book import csvfile
import json,math,sys,hashlib,collections,csv
from pypdf import PdfReader
P=D['04']
film=TEMP/'setphotos'
T=TEMP/'folio' if 'test' in sys.argv else P
proof=T/'美术点件册_A3.pdf'
data={}
for name,n in [('inventory',180),('手持与替件',28),('片场道具',24)]:
    s=json.loads((P/(name+'.json')).read_text())
    assert len(s)==n and not data.keys()&s.keys()
    data.update(s)
def size(k):return [round(1000*(b-a))for a,b in zip(*data[k]['bbox'])]
def isprop(k):return data[k]['file'].startswith('道具/')
def group(c):return sorted(k for k,z in data.items()if z['category'].startswith(c))
def inrooms(rooms):
    return [k for room in rooms for k in sorted(data)if isprop(k)and data[k]['zone']==room and data[k]['category'][:2] in ('06','03') and not k.startswith('ST-')]
def ids(a,x,y):return [a+f'{i:02d}' for i in range(x,y+1)]
sheets=[
 ('候车室与衣架后','H   L','进站先看门缝和衣钩。交班的主机关 J1 在第 10 页。',inrooms('HL')),
 ('风斗、井舱与暗室','F   X   P','XL-1 和 XL1 分列两侧。升降两趟共用井舱与窗外卷景。',inrooms('FXP')),
 ('值班厅','E','先对听筒、录音机、记录纸的摆位。音源和露出的实物要在同一侧。',inrooms('E')),
 ('两段折廊','W   R','沿走向核对左右。转角后的物件等观众转身才能进入视野。',inrooms('WR')),
 ('洗印室','A','薄片、洗印盆和片盒按伸手次序排。隔窗的百叶在第 10 页。',inrooms('A')),
 ('隔离病房','B','病房内景在本页。床、枕头与隔墙后的景物按 K 区核对。',inrooms('B')),
 ('病房背后与窄窗','K','B 字头的物件也可能安装在 K。以所在分区和图纸为准。',inrooms('K')),
 ('放映厅与幕内台','C   T','三脚架上是 C03。可拿走的 Y28 单列在第 13 页。',inrooms('CT')),
 ('动景、体感与固定席','J   T   DR','三联席有左右两组。固定席另点。总装形象与机电详模按各自编号交接。',group('04')+['ST-X7','ST-C7']+group('05')),
 ('分线座椅与实景灯具','ST   LP','A、B 各四张椅。可见灯壳与演出光位分别核对。',['ST-'+z+str(i)for z in 'AB'for i in range(1,5)]+group('96')),
 ('随身与替件 · 上','Y01 - Y14','对角色、去向和拿取点。P 号见取放与触点，手上只放这一拍需要的版本。',ids('Y',1,14)),
 ('随身与替件 · 下','Y15 - Y28','换件台为排布坐标。包络记录展示姿态下的外形。',ids('Y',15,28)),
 ('旧卷片场 · 上','Z01 - Z12','摄影专景另记。模型编号下列出相应底片，镜头和剪接顺序见场内放映表。',ids('Z',1,12)),
 ('旧卷片场 · 下','Z13 - Z24','旧屋、试验记录与双窗末段均用画内摄影景。这些拍摄景物不计入站内面积。',ids('Z',13,24)),
 ('五个表演形象','V  N  L  M  U','按角色交接。全身框为初始造型，身高、可伸及范围和服装另试。','VNLMU')]
by=[k for _,_,_,a in sheets for k in a]
assert len(set(by))==len(by)==len(data)==232,(set(by)-set(data),set(data)-set(by),len(by))
assert all(0<len(a)<=20 for _,_,_,a in sheets)
cast=dict(zip('VNLMU',[
 '方戒总在右手。眼镜、围巾、外搭可分开点。','红外套先于脸进入视野。衣领留出转头和贴听筒的位置。','认人看指尖。床头用替腕，最后一场在窗的另一侧贴掌。','半米长的铝筒稍稍前倾，橡胶管顺着脊背落下。高度由肩背外形补足。','低肩、短腿错觉和延长的前臂。演员借靠位完成轮廓，假臂可单独放下。']))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pages():
    out=[];touch=collections.defaultdict(list)
    for a in csv.DictReader((D['01']/'取放与触点.csv').open(encoding='utf-8-sig')):
        touch[a['持物或开口']].append(a['号'])
    for pg,(title,code,desc,ids_)in enumerate(sheets,2):
        for i,k in enumerate(ids_,1):
            d=data[k];p=P/d['file'];pr=P/'预览'/(k+'.jpg')
            assert p.stat().st_size==d['bytes']and pr.is_file()
            out.append([pg,i,title,k,d['title'],d['file'].split('/')[0],d['category'],d['zone'],*size(k),
                *d['anchor'],d['yaw'],d['verts'],d['faces'],d['tris'],d.get('bones',0),','.join(d.get('calls',touch[k])),','.join(d.get('shots',[])),
                d['notes'],d['file'],str(pr.relative_to(P)),p.stat().st_size,digest(p)])
    csvfile(T/'单体总索引.csv',['册页','页内序','组','号','名','所属','类','区','框X_mm','框Y_mm','框Z_mm','锚X_m','锚Y_m','锚Z_m','朝向_deg','顶点','面','三角面','骨骼','触点_贯通','底片','备注','工程相对路径','图相对路径','字节','SHA256'],out)
    return out
paper='#fbf9f3';rule='#a7afa6';orange='#ac432d';blue='#205f5a';slate='#202c36';chalk='#e7ebe6';accent='#ff926d'
W,H=297,420
p=Page(proof,'十二号站　/　美术点件册',W,H)
def link(place,x,y,w,h):
    p.c.linkRect('',f'p{place-1:03}',(x,y,x+w,y+h),relative=1,thickness=0)
def skin(title,code):
    p.mark('%02d  '%p.n+title);p.box(0,0,W,H,paper)
    p.box(15,H-17,5,5,orange)
    p.label(24,H-15.9,'十二号站　 /　 第二版',3.85,INK,'b')
    p.label(81,H-15.7,'ART DEPARTMENT      /      02',3.15,MUTED,'m')
    p.label(282,H-15.7,code,3.65,orange,'n','r')
    p.line(15,H-21,282,H-21,INK,.37)
    p.line(15,22,282,22,rule)
    p.label(15,13.2,'美术点件册　 /　 目录' if p.n>1 else '按页查找　 /　 点组名跳页',3.65,blue,'b')
    if p.n>1:link(1,13,9,47,11)
    p.label(74,13.2,'目测图不同尺。框取模型初始朝向的 XYZ 外包尺寸，供对号参考。',3.25,MUTED)
    p.label(282,13.2,'%02d / 16'%p.n,3.7,INK,'n','r')
def title():
    skin('美术点件册','INVENTORY')
    p.label(15,371,'美术点件册',16.5,INK,'s')
    p.label(15,353.4,'232 个可独立打开的 Blender 文件',5.4,orange,'b')
    p.label(15,341.4,'175 件站内景物与装置　 /　 5 个角色',4.4,INK)
    p.label(15,332.6,'28 组随身与替件　 /　 24 组旧卷拍摄景物',4.4,INK)
    p.image(next((P/'场景图').glob('19_*_检视.jpg')),153,319.5,129,71)
    p.line(15,309,282,309,INK,.35)
    for x,key in [(16,'页'),(38,'组别'),(125,'区或编号'),(191,'件数'),(218,'核对'),(248,'记录人')]:p.label(x,301,key,3.6,MUTED,'b')
    for i,(s,k,desc,a)in enumerate(sheets):
        y=287.6-i*14.25
        p.label(16,y,f'{i+2:02d}',4.24,orange,'n');p.label(38,y,s,4.82,INK,'b')
        p.label(125,y,k,3.9,blue,'m');p.label(195,y,len(a),4.2,INK,'n','r')
        p.box(220,y-.4,4.4,4.4,None,rule)
        p.line(15,y-4.8,282,y-4.8,rule,.16);link(i+2,15,y-4,188,14)
    p.label(15,66,'看图、找件、签收',6.1,INK,'s')
    for i,line in enumerate([
       '在单体总索引中按编号查相对路径、所属工程、锚点与三角面。图片显示造型，毫米数取各轴最大跨度。',
       '此册按独立文件计数。墙体、地坪、通道和折顶并入各区总装。学生标样与两套机构详模另列。',
       '空格留给现场样件核对。打印请用 A3 纵向。尺寸、承载、材质、固定方式与人体接触条件须另行复核。']):
        p.label(15,53.8-i*10.1,line,4.1,MUTED)
    p.next()
def pagehead(s,k,desc,a):
    skin(s,k)
    p.label(15,379,s,9.65,INK,'s')
    p.label(15,367.5,desc,3.86,MUTED,'c',maxw=219)
    p.label(282,377,'%02d'%len(a),10.5,orange,'n','r')
    p.label(282,368.5,'MODELS',3.25,MUTED,'m','r')
def numbers(k):return ' x '.join(map(str,size(k)))
def prooftext(k):
    d=data[k]
    if k.startswith('Y'):return '  '.join(d['calls'][:4])+('  +'if len(d['calls'])>4 else'')
    if k.startswith('Z'):return '  '.join(d['shots'])
    x,y,z=d['anchor']
    return '  '.join(f'{a:.2f}' for a in (x,y,z))
def board(s,k,desc,a):
    pagehead(s,k,desc,a)
    iskit=k.startswith(('Z','Y'))
    head='底片号'if k.startswith('Z')else'取放号，+ 表示另有触点'if k.startswith('Y')else '锚点 X Y Z（米）'
    p.label(15,357.2,'编号　/　分区　　　框 X × Y × Z（毫米）　　　'+head,3.32,blue,'b')
    p.label(282,357.2,'经手人                                日期                        ',3.27,MUTED,'b','r')
    p.line(232,356.9,254,356.9,rule);p.line(265,356.9,282,356.9,rule)
    for i,ident in enumerate(a):
        d=data[ident];x=15+(i%4)*67.83;y=353.4-(i//4)*65.7
        w=63.43;z=40.1;right=x+w
        p.box(x,y-z,w,z,slate)
        p.image(P/'预览'/(ident+'.jpg'),x+(w-z)/2,y-z,z,z,fit='contain')
        p.label(x+2.45,y-5.9,ident,3.88,accent,'n',maxw=15.6)
        p.label(right-2.45,y-5.9,d['zone'] if not iskit else f'{i+1:02d}',3.34,chalk,'m','r')
        p.label(x+.1,y-46.5,d['title'],3.87,INK,'b',maxw=w-7.6)
        p.box(right-4.76,y-46.9,4.35,4.35,None,MUTED,.23)
        p.label(x+.1,y-53.1,numbers(ident),3.20,MUTED,'m',maxw=w-1)
        p.label(x+.1,y-59.3,prooftext(ident),3.10,blue,'m',maxw=w-.2)
        p.line(x,y-61.7,right,y-61.7,rule,.19)
    if len(a)<=16:
        top=353.4-((len(a)+3)//4)*65.7
        p.label(15,top-4,'缺件、替件与交还记录',4.45,INK,'b')
        for x,tag in [(118,'编号'),(153,'问题'),(219,'交还'),(260,'复看')]:p.label(x,top-4,tag,3.33,MUTED)
        y=top-9
        while y>=27:p.line(15,y,282,y,rule,.18);y-=13
    p.next()
def cleanphoto(ident,mode):
    from jobmeta import jpg
    f=film/(ident+'-'+mode+'.jpg')
    target=TEMP/'folio'/'portrait-clean'/f.name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(jpg(f.read_bytes()))
    return target
def portrait(s,k,desc,a):
    pagehead(s,k,desc,a)
    for i,ident in enumerate(a):
        d=data[ident];y=356.7-i*66.5
        p.image(cleanphoto(ident,'front'),15,y-61,49,61,fit='contain')
        p.image(cleanphoto(ident,'portrait'),66,y-61,75,61)
        p.label(151,y-8,ident,7.9,orange,'n')
        p.label(164,y-8,d['title'],7.65,INK,'s')
        p.box(276,y-8.1,5.2,5.2,None,MUTED,.25)
        p.label(151,y-18.9,f"{d['bones']} BONES    /    {d['tris']:,} TRI",3.8,blue,'n')
        p.label(151,y-27.1,numbers(ident)+'  mm',3.6,MUTED,'m')
        p.para(151,y-38,cast[ident],w=126,h=4.14,line=6.45,col=INK)
        p.line(151,y-57.9,282,y-57.9,rule,.19)
    p.next()
def run():
    rows=pages()
    title()
    for args in sheets[:-1]:board(*args)
    portrait(*sheets[-1]);p.done()
    doc=PdfReader(proof)
    assert len(doc.pages)==16 and len(doc.outline)==16
    assert sum(len(page.get('/Annots',[]))for page in doc.pages)==30
    for i,z in enumerate(doc.pages[1:]):
        t=z.extract_text()
        for k in sheets[i][3]:assert k in t,(k,i)
    print('ART',len(rows),sum(n[17]for n in rows),len(doc.pages),'sheets',proof.stat().st_size)
if __name__=='__main__':run()
