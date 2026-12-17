"""Observed foreground masks and thumbnails for the 49 sightlines.
Run audience.cjs 0 -100 100 hem hold against the current portal first.
"""
from book import csvfile,sl
from paper import *
from PIL import Image
import csv,collections
A=TEMP/'audience'
def data(k):
    z=json.loads((A/f'pixels-{k}.json').read_text())
    assert (z['w'],z['h'])==(1280,720)
    return z['list']
series=[row for d in [-100,0,100] for row in data(d)]
flare=data('hem')
hold=data('hold')
assert len(series)==147 and len(flare)==168 and len(hold)==525
assert min(v['all']['b'] for v in hold)>0
base=[v for v in series if v['delta']==0]
for v in series+flare+hold:
    for mask in ['a','b']:
        assert v['only'][mask]>=v['alone'][mask]>=v['all'][mask]>=0,v
    for role in ['all','alone','only']:
        assert v[role]['a']>=v[role]['b']
    assert v['m']==7 and not v.get('step') and v['offset']==[0,0]
with (D['02']/'走位'/'窗口视线.csv').open(encoding='utf-8-sig') as f:coords=list(csv.DictReader(f))
assert len(coords)==len(base)==49
keys={(int(z['片段']),z['位置']):z for z in coords}
for v in series:
    assert keys[(v['n'],v['p'])]['时间']==sl(v['t'])
def source(v):return A/((v.get('task')or '')+str(v['n'])+v['p']+'.jpg')
def rate(v,mask='a'):
    d=v['alone'][mask]
    return v['all'][mask]/d if d else None
def val(v,m='a'):
    r=rate(v,m)
    return '—' if r is None else f'{r*100:.1f}%'
items={
1:('挂衣架里有只手','衣架两只手','道具手 J1-Palm1'),
2:('砌死的门在上升','整枚星徽','红色面材'),
3:('洗印室的铝罐','铝罐头部','同主项'),
4:('病房里有人扶枕头','莉达右手','五指'),
5:('有人把教授拉了过去','莉达左手与挂巾','莉达左手'),
6:('背抵着门','莉达脊、胸、头','胸廓所带网格'),
7:('两根手指','莉达右手','食指与中指'),
8:('隔着玻璃','姐妹相对的两只手','莉达左手'),
9:('另一截灰巾','手持灰巾 Y02','浅色纱线')}
def export():
    rows=[]
    for kind,group in [('八段定格',series),('展巾过程',flare),('展巾逐帧',hold)]:
        for z in group:
            n=z['n'];c=z['all'];a=z['alone'];i=z['only']
            f=round((z['t']-2076)*24+1) if kind=='展巾逐帧' else ''
            pos=[round(v*1000)for v in z['eye']]
            time='%02d:%06.3f'%(int(z['t'])//60,z['t']%60)
            rows.append([kind,n,time,round(z['t'],6),f,z['p'],z['delta'],*pos,*items[n],c['a'],a['a'],i['a'],val(z),c['b'],a['b'],i['b'],val(z,'b'),c['a']-c['b'],a['a']-a['b'],c['x'],c['y'],'/'.join(map(str,c['box']))])
    csvfile(D['03']/'表格/10_七人眼位复排.csv',
       ['抽样','组号','场内时刻','场内秒','灰巾工程帧','位置','眼高增量mm','Xmm','Ymm','Zmm','镜头','主项','其中','在场px','无同伴px','孤立px','主项保留','其中在场px','其中无同伴px','其中孤立px','其中保留','主项扣除其中px','无同伴主项扣除其中px','重心Xpx','重心Ypx','左上及右下px'],rows)
    print('records',len(rows))
def twotone(p):
    p.box(0,0,420,297,PAPER)
    p.box(0,0,6,297,INK)
    p.box(0,297-29*p.n,6,23,CLAY)
def head(p,sm,label,meta,side=''):
    p.mark(sm+' · '+label);twotone(p)
    p.label(17,282,'СТАНЦИЯ  12    /    II',3.2,STEEL,'n')
    p.label(17,270,sm,7.15,INK,'n')
    p.label(94,275,label,8.2,INK,'s',maxw=211)
    p.label(94,267.8,meta,3.45,MUTED,maxw=240)
    p.label(404,282,'七人眼位复排    /    A21 附页',3.52,STEEL,'b','r')
    p.label(404,270,side,4.3,CLAY,'b','r',maxw=67)
    p.line(17,263,404,263,INK,.38)
    p.line(17,13,404,13,ASH)
    p.label(17,6.8,'十二号站  02     /     工作光用于辨认遮挡。实际戏光、个子、人群偏移与转头时间均须现场复排。',3.19,MUTED)
    p.label(329,6.8,'1280 × 720     /     7 P',3.22,MUTED,'m','r')
    p.label(404,6.5,f'S  {p.n:02d}   /  10',3.68,INK,'n','r')
def inset(p,v,x,y,w,h,cut=2.85,ref=False):
    c=v['all']
    cx,cy=v['ref']if ref else(c['x'],c['y'])
    a=1280/cut;b=a*h/w
    left=max(0,min(cx-a/2,1280-a));top=max(0,min(cy-b/2,720-b))
    if cut==1:p.image(source(v),x,y,w,h)
    if cut!=1:
        p.c.saveState();r=p.c.beginPath();r.rect(x,y,w,h);p.c.clipPath(r,stroke=0)
        p.image(source(v),x-left*w/a,y-(720-b-top)*w/a,w*cut,720*w/a)
        p.c.restoreState()
def brief(p,x,y,title,lines,w=112):
    p.label(x,y,title,5.2,INK,'b',maxw=w)
    for j,t in enumerate(lines):p.label(x,y-9-j*6.15,t,3.8,INK,'c',maxw=w)
def totals(p):
    head(p,'A21  /  R','最后一排看见了什么','七人满场　·　八个演出瞬间　·　分线同秒看两间屋　·　回风窗加看六秒','七人场    49 个位置')
    p.image(A/'5P4.jpg',17,141.5,197,110.8125)
    p.image(A/'lift300_0_9P4.jpg',217,141.5,187,110.8125)
    for x,t,col in [(17,'34:30   /   P4  看得见抓领口的手，网边的灰巾藏在前排身后。',RUST),(217,'34:39   /   P4  阿妮亚抬起手，自己的半截灰巾越过了肩线。',STEEL)]:
        p.box(x,131.4,2.4,6,col);p.label(x+5,132.8,t,4,col,'b')
    p.line(17,122.6,404,122.6,ASH)
    brief(p,17,110,'01    先看原来的位置',[
        '在走位图上能连到主焦点，不能说明一块布',
        '或两根手指也露在外面。每个小图从各人的',
        '眼位出发，保留队友和演出实体。画面使用',
        '工作光，不模拟暗适应、薄雾或玻璃反射。',
        '03、04 同时发生，P1–3 在西，P4–7 在东。'])
    brief(p,151,110,'02    再去掉同伴',[
        '用同一镜头拍三次。先保留现场所有人，',
        '再隐藏同伴，最后单看目标。对比目标实际',
        '占据的像素数。保留率是前两次相除，回答',
        '“多了身边的人以后，还剩多少？” 即使',
        '数值为 100%，道具也可能太小或背着光。'])
    brief(p,285,110,'03    最后换一个人去试',[
        '基准眼高为站姿 1540、坐姿 1195 毫米。',
        '只把当前观察点上下各移 100 毫米，其余',
        '同伴保持原样。小图下标基准图的主项像素',
        '与保留率。每页右下给出现场试演的动作。',
        '第十页专看两次露出的灰巾。'])
    p.box(17,21.7,387,34.5,INK)
    p.label(23,45.1,'复排顺序',4.3,GOLD,'b')
    p.label(23,35.9,'02  手掌      03  星徽      04  洗印室与病房      05  回风窗      06  展巾      07  背脊      08  兔耳朵      09  掌印      10  灰巾复核',4,WHITE,'b')
    p.label(23,26.5,'在 04_Blender 的「逐人跟场」换座复查。原始像素与眼高在 03_CAD / 表格 / 10_七人眼位复排.csv。全部数值均来自虚拟预排。',3.52,PALE)
    p.next()

chapters=[
 ((1,),'第四只袖子','挂衣架后面伸出来的手　／　V7　／　站姿',1,3,'袖口先空着',[
    '看队尾能否先辨出空袖，再看到两只手落下。',
    '把一只手缩回去，试演者还能指出哪件衣服',
    '不对劲吗？掌心与衣料的分离比整体提亮有用。',
    '检查第一排有没有随声向前，挡住后排。']),
 ((2,),'砌死的门在上升','星徽从两扇门中间掠过　／　V0　／　坐姿',2,7,'看错方向也要能跟回来',[
    '坐在最边缘，从教授脸上移开视线，再去看星徽。',
    '它应该已经经过他刚刚够到的高度。',
    '单张图能看星徽是否被挡。下沉的错觉需要连看',
    '09:12 起的十秒，核对袖口、星徽和声响的先后。']),
 ((3,4),'一个人走近，一只手把枕头扶正','西侧 V1　／　东侧 V3　／　坐姿　／　同一时刻，互相看不见',4,5,'两组都要看懂一个动作',[
    'A 看盔缘和细长的影子，B 看手停在枕上的位置。',
    '低处的手和床单容易连成一片。换到最边一席，',
    '只看枕套陷下与弹回能否辨出动作。两个房间',
    '各自试一遍，不能靠另一组后来转述才看懂。']),
 ((5,),'从网里伸出来的手','假领与手的接点在 V2　／　站姿　／　布与手分开测',5,4,'抓住与掉落是两件事',[
    'P2、P4 三档眼高都看得见一部分手，却看不见',
    '留在网上的布。不要让后排绕到前面找布。',
    '让这个动作先完成，接下来由阿妮亚手中那截',
    '灰巾补一次。两截布同时留在各自的位置。']),
 ((9,),'手里的第二截灰巾','回风窗旁　／　站姿　／　34:36 至 34:42 的补排　／　F-3436',9,2,'让灰边停在肩膀上方',[
    '阿妮亚左手松开，两道浅线向外。先看破口，',
    '在脸旁停一下再转向 S2。她没有向观众解释。',
    '第 73 帧是这张图。P5、P7 离演员近，排演时',
    '先查手肘和松开的布角，再从 P1 补看。']),
 ((6,),'她背对着我们','背影挡在两道威胁之间　／　V2　／　站姿',6,6,'优先保留背的轮廓',[
    '如果只能留一个明暗关系，试背与两侧前臂的',
    '间隙。P6 容易把两处动作看成一整块。',
    '连续看两次收肘，确认能区分挡住与扑来。',
    '表里量的是上身轮廓，不能代替判断背缝细节。']),
 ((7,),'照片里的两根耳朵','莉达分开食指和中指　／　V4　／　坐姿',7,6,'两个指尖之间要留出背景',[
    '最不利的一席先试。还记得相片动作的人，',
    '在姐姐抬手前能不能认出那两根歪耳朵？',
    '表中单列两根手指的合计。两指在这个方向',
    '能否分开、遮在发梢上多久，仍要看动态。']),
 ((8,),'两只手隔着一层玻璃','阿妮亚右手与莉达左手　／　V4　／　坐姿',8,7,'别让两只手完全重叠',[
    '左右边座的视差相反。抓两只手靠近之前的',
    '轮廓和分开后的停留，不能只看正中一席。',
    '遮挡读数不包括透明玻璃。加面光以后复查',
    '观众反光和掌印，试一次没有音乐的离手。'])]
def plate(p,seq,title,desc,focus,seat,tag,words):
    rows=[row for row in (base if focus!=9 else flare)if row['n']in seq and not row['delta']and(focus!=9 or row['t']==2079)]
    assert len(rows)==7
    names=['%02d'%z for z in seq];s=' + '.join(names)
    head(p,sl(rows[0]['t']),title,desc,'镜头 '+s if focus<9 else '补排    Y02')
    hi=126.0;h=hi*9/16
    for i,v in enumerate(rows):
        x=17+130.5*(i%3);y=186-i//3*80.1
        p.image(source(v),x,y,hi,h)
        px=v['all']['a'];warn=rate(v)<.97;col=RUST if warn else STEEL
        n=v['n'];dual=len(seq)==2
        t=v['p']+('  '+('A' if n==3 else 'B')if dual else '')
        p.box(x,y-7.15,16.3,7.15,col)
        p.label(x+8.15,y-4.99,t,3.72,WHITE,'n','c')
        k={5:'网边布',7:'双指',9:'浅线',8:'莉达',2:'红面',1:'单掌',4:'手指',6:'胸廓',3:'头部'}[n]
        c=v['all']['b'] if n!=5 else v['all']['a']-v['all']['b']
        p.label(x+19.5,y-5,f'{px:,} px',3.63,INK,'n')
        p.label(x+58,y-5,f'{k}   {c:,} px',3.57,MUTED,'c')
        p.label(x+126,y-5,val(v),3.6,col,'n','r')
    v=next(v for v in rows if v['p']==f'P{seat}')
    x=147.5;y=25.8
    inset(p,v,x,y+11.0,126,59.8,2.75)
    p.label(x,y+4.6,f"P{seat}    /    同帧局部    × 2.75",3.77,INK,'b')
    p.label(x+126,y+4.6,items[focus][1],3.6,MUTED,'c','r')
    brief(p,283,87,tag,words,119)
    p.line(283,53,404,53,ASH)
    p.label(283,45.5,'图下注明主项像素    /    局部像素    /    主项保留率',3.29,STEEL,'b')
    group=series if focus!=9 else hold
    relevant=[v for v in group if v['n']in seq]
    low=min(rate(u) for u in relevant)
    p.label(283,37.2,'三档眼高的最低保留率',3.6,MUTED)
    p.label(404,36.3,f'{100*low:.1f}%',5.2,CLAY if low<.97 else INK,'n','r')
    remark=('在展巾的 25 帧内取最低值。' if focus==9 else '每席取三个眼高，保留率只反映同伴遮挡。')
    p.label(283,28,remark,3.55,INK)
    p.next()
def recap(p):
    head(p,'F-3436','把两道浅线举过肩膀','34:38.625–34:39.625　／　每秒 24 帧，含两端　／　7 个位置 × 3 档眼高 × 25 帧','Y02    /    P067')
    for col,i in enumerate((2,4)):
        x=17+197*col
        t=next(v for v in base if v['n']==5 and v['p']==f'P{i}')
        z=next(v for v in flare if v['p']==t['p'] and not v['delta'] and v['t']==2079)
        inset(p,t,x,189,94,61,2.65)
        inset(p,z,x+96,189,94,61,2.65)
        p.label(x,181.1,f'P{i}     34:30    /    网边布   0 px',3.8,RUST,'b')
        p.label(x+96,181.1,f"P{i}     34:39    /    手持布   {z['all']['a']:,} px",3.8,STEEL,'b')
    p.line(17,173,404,173,ASH)
    p.label(17,162,'逐座比较',5.8,INK,'s')
    p.label(264,162,'第一列与第二列为不同道具，均取基准眼高。',3.45,MUTED,'c','r')
    xs=[23,50,89,130,169,207,246];y=150
    p.box(17,y-3.6,247,11,INK)
    for x,w in zip(xs,['座','网边布','手持布','浅线','浅线（最低）','主项最低','同伴损失']):
        p.label(x,y,w,3.46,WHITE,'b','c')
    for i in range(1,8):
        y-=11.7
        if i%2:p.box(17,y-4.5,247,11.7,WOOL)
        a=next(v for v in base if v['n']==5 and v['p']==f'P{i}')
        c=next(v for v in hold if v['p']==a['p']and v['delta']==0 and v['t']==2079)
        b=[v for v in hold if v['p']==a['p']]
        t=a['all']['a']-a['all']['b']
        if i in [2,4]:assert t==0
        row=[a['p'],f'{t:,}',f"{c['all']['a']:,}",c['all']['b'],min(v['all']['b']for v in b),f"{min(v['all']['a']for v in b):,}",f"{100*(1-min(rate(v)for v in b)):.1f}%"]
        for j,(x,w) in enumerate(zip(xs,row)):p.label(x,y,str(w),3.9,RUST if j==1 and t==0 else INK,'n' if j in(0,4)else'm','c')
    p.line(17,y-5,264,y-5,STEEL)
    p.label(17,53,'前五项数值是可见像素。浅线只计 Y02 的浅色纱线。最低列按每座 75 次取样分别求得。',3.6,MUTED)
    p.label(17,46,'同伴损失取 1 减去手持布的最低保留率。表中用基准视线计数，放大图不参与运算。',3.6,MUTED)
    brief(p,278,162,'先做动作，再试一次暗场',[
          '34:36  阿妮亚松开左手。她先看网，再去看',
          '手里的半截。站位按原脚点走，布角向下。',
          '34:39  抬手，转腕，在她脸旁悬一秒。浅线',
          '朝后排经过一次。不要迎向观众挥布。',
          '34:42  手收回身侧，朝 S2 走。让她到门边',
          '再递出去。34:53 才由莉达在帘后接手。'])
    brief(p,278,103,'在 P1、P5、P7 复排',[
          'P1 最容易只看见一条灰边。先试布背后的',
          '墙色和腕角，再看是否需要调整局部亮度。',
          'P5、P7 靠演员近。先在工作光下检查衣摆、',
          '肘部和观众伸手范围。现场一旦偏位，收低',
          '手臂，让演员在自己身前完成动作。',
          '图里看得见像素，不能推出玩家认出了布。'])
    p.box(17,20.5,387,16.5,INK)
    p.label(23,26.9,'04_Blender    /    回风窗_第二截灰巾.blend    帧 64–88   ·   第 73 帧对照「逐人跟场」34:39   ·   01_剧本    /    取放与触点    P067',3.85,WHITE,'b')
    p.next()
if __name__=='__main__':
    export()
    p=Page(D['03']/'七人眼位复排_A3.pdf','七人眼位复排',420,297)
    totals(p)
    for group in chapters:plate(p,*group)
    recap(p);p.done()
