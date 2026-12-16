"""A4 rehearsal sides. Pull every actor's lines, handoffs, deck positions and cue-in words from the master score."""
from pathlib import Path
import re,csv,json,math
from collections import defaultdict
from sheets import document,Paper,white,ink,petrol,sea,rust,muted,faint,wrap,fontwidth,bg
from score import rows, R, S, BASE, BUILD, mm
from PIL import Image
from functools import lru_cache
sides={}
for t in (BASE/'production/design/players.txt').read_text().splitlines():
    k,title,h,b,n,p=t.split('|')
    sides[k]=dict(title=title,head=h,body=b,note=n,pics=p.split(','))
def read(n):return list(csv.reader((S/(n+'.csv')).open(encoding='utf-8-sig')))[1:]
marks=read('取放与触点')
gifts=read('近身与递物')
relief=read('演员走位与减负')
costume=read('换装时间预算')
graphite='#223c3d'
edge={'P':'#2f566a','F':'#9d3a29','V':'#845123','L':'#12685d','M':'#524459'}
page_name={'P':'带队警察','F':'姐姐','V':'养父','L':'妹妹','M':'铝罐与伏行体'}
label={'P':'马拉特','F':'阿妮娅','L':'莉达','V':'维克托','M':'异变者'}
hues={'P':'#e9f2f8','F':'#fcf0e9','V':'#f9f2e5','L':'#e4f3f0','M':'#f1eef6'}
tips={
'P':['先让光照出能停的地方。最后一人有地方落脚，才说下一句。','让自己的倒数末音带着姐姐落手。耳返漏了一个数，先续听，等舞监手势再接。','看清西退的空位。台内真人先撤，留下的警帽与袖子才接戏。'],
'F':['从上衣口袋到窗玻璃，哪一次手先停，哪一次声音先停？','把旧衣交给父亲时，再听一次另一端的动静。不要让自己的动作遮住妹妹拦人的方向。','H10 在托架上。放开时先松掌心，再把衣角带走。没有借力走也能接住这一下吗？'],
'V':['通风口前两个小动作必须连上。把衣服放稳，为自己的回撤空出一只手。','听见旧带中的自己，别马上说话。先把手伸到床沿，等画面离开。','朝救援人员说女儿的名字。等到最后一个人走出去，脚才离开原地。'],
'L':['用一个肩转让人看到长手把什么隔在外面。动作落在空处也要传清方向。','慢半拍，和姐姐录两遍。让一个没听过故事的人说出哪一次在等、哪一次在催。','哪一个露手点最累？把短臂、肩架和支撑逐一卸下复核。绝不以硬撑换时长。'],
'M':['请一个站在最边上的人看高、低两次影子，能不能把它们当成两种东西？','43:10 先撤再让长臂跨进视线。49:10 只掩住退路的画面，不能真的站进退路。','实测两次绕场。用 G6F 替影就取消这两趟，50:20 至 60:30 留在东端。']}
def clock(t):return mm(float(t))
def has(k,s):
    keys=['M1','M2','M'] if k=='M' else [k]
    return bool(re.search(r'(?<![A-Za-z0-9])(?:'+'|'.join(keys)+r')(?![A-Za-z0-9])',s))
def cueword(s):
    return s if len(s)<=21 else '…'+s[-20:]
def crosscue(k,r,b):
    # Only quote a partner actually heard in this room or over its explicit bus.
    allbeats=[m for m in r['beats'] if m['at_s']<b['at_s'] and (m['line'] or 'recording' in m)]
    options=[]
    if allbeats:
        m=allbeats[-1];src=m['speaker'] or m['recording']['voice']
        if src!=k:options.append((m['at_s'],src,m['line'] or m['recording']['text']))
    if r['track']!='ALL':
        for rr in rows:
            for e in rr['buses']:
                if e['bus'].endswith('→'+r['track']) and e['speaker']!='-' and e['at_s']<b['at_s'] and e['at_s']!=1779 and e['at_s']>=r['from_s']:
                    options.append((e['at_s'],e['speaker']+' 对讲',e['text']))
    if not options:return None
    t,src,line=max(options)
    if b['at_s']-t>19:return None
    return str(src)+'「'+cueword(line)+'」'
def entry(r,k):
    a=r['actors'][k];note=a['blocking']
    entries=[]
    def add(t,kind,caption,rank=1):
        assert caption
        entries.append((float(t),rank,kind,caption))
    for b in r['beats']:
        t=b['at_s']
        if b['speaker']==k:
            start=crosscue(k,r,b)
            if start:add(t,'接词',start,0)
            add(t,'开口',b['line'],2)
            add(t,'动作',b['action'],1)
            for z in r['buses']:
                if z['at_s']==t and z['speaker']==k:
                    add(t,'传声',z['dest']+'　·　'+z['note'],3)
        elif has(k,b['action']) and b['action']!=note:
            add(t,'同拍',((b['speaker']+' 开口，') if b['speaker'] else '')+b['action'])
    for rr in rows:
        for z in rr['buses']:
            receive=((z['bus']=='A→B' and k in 'FV') or (z['bus']=='B→A' and k=='P') or
                     ('单耳' in z['dest'] and k=='P') or ('耳返 V' in z['dest'] and k=='V'))
            if not receive or z['speaker']=='-' or not r['from_s']<=z['at_s']<r['to_s']:continue
            heard='只听到 F 半口笑，听不清字' if z['at_s']==1779 else z['speaker']+'「'+z['text']+'」'
            if not any(e[2]=='接词' and cueword(z['text']) in e[3] for e in entries):
                add(z['at_s'],'收听',heard,0)
    for z in marks:
        t=float(z[2])
        if z[3]==k and r['from_s']<=t<r['to_s']:
            add(t,'触点',z[4]+'　'+z[13]+'。'+z[14],4)
    for z in gifts:
        t=float(z[1])
        if k in z[3:5] and r['from_s']<=t<r['to_s']:
            add(t,'近身',z[3]+' / '+z[4]+'　'+z[2],5)
    for z in r['doubles']:
        h={'H7':'LV','H11':'P','G5A':'PV','H6':'PM','H9':'PFV','H10':'F'}[z['prop']]
        if k in h:add(z['at_s'],'替件',z['prop']+'　'+z['action'],6)
    if a['then']:add(r['to_s']-.001,'收势',a['then'],7)
    cells=[]
    def cell(tag,s,f=3.72,col=graphite,face='CN',lh=5.5,lft=50,w=145):
        for j,line in enumerate(wrap(s,w,face,f)):
            cells.append((tag if j==0 else '',line,f,col,face,lh,lft))
    for line in wrap(note,146,'CB',4.02):cells.append(('',line,4.02,ink,'CB',6.2,50))
    for t,rank,kind,s in sorted(entries):
        if kind=='开口':cell(clock(t),'「'+s+'」',4.95,rust,'CB',7.5)
        elif kind=='接词':cell('接',s,3.35,muted,'CN',5.15)
        elif kind=='收势':cell('收',s,3.6,edge[k],'CB',5.6)
        else:
            pri=kind in ('近身','触点','替件','传声','收听')
            c=petrol if pri else graphite
            pre='随' if kind=='动作' else str(kind)
            cell((next((v['clock'] for v in r['doubles'] if v['at_s']==t),clock(t)) if kind!='动作' else ''),pre+'　'+s,3.57,c,'CN',5.35)
    height=12.2+sum(c[5] for c in cells)+2.4
    return dict(r=r,cells=cells,height=height,events=entries)
def paginate(blocks):
    heights=[x['height'] for x in blocks]
    @lru_cache(maxsize=None)
    def find(n):
        if n==len(heights):return 0,[]
        span=0;sol=None
        for j in range(n,len(heights)):
            span+=heights[j]
            if span>242:break
            cur,rest=find(j+1)
            q=(242-span)**2+5500+cur
            if j+1<len(blocks) and blocks[j]['r']['zone']!=blocks[j+1]['r']['zone']:q-=940
            if not sol or sol[0]>q:sol=q,[(n,j+1,span)]+rest
        assert sol is not None,n
        return sol
    return [[blocks[a:b],h] for a,b,h in find(0)[1]]
def script(k):
    blocks=[entry(r,k) for r in rows if k in r['actors']]
    pages=paginate(blocks)
    count=lambda label:sum(e[2]==label for b in blocks for e in b['events'])
    info=dict(roles=len(blocks),take=count('开口'),reach=count('触点'),meet=count('近身'))
    print(k,info,len(pages),'pages | min height',round(min(p[1] for p in pages)))
    return pages,info
from plan import DEPT
def bookmark(c,n,t,level=0):
    c.bookmarkPage(n);c.addOutlineEntry(t,n,level=level,closed=False)
def fit(p,x,y,w,t,f=3.8,col=ink,face='CN',align='l'):
    s=min(f,f*w/max(.1,fontwidth(t,face,f)))
    assert s>=min(f,3.05),(s,t)
    p.txt(x,y,t,s,col,face,align)
def picture(p,src,x,top,w):
    with Image.open(src) as im:h=w*im.height/im.width
    p.c.drawImage(str(src),x,top-h,w,h)
    return h
def foot(p,k,page,detail,last=False):
    color=edge.get(k,petrol)
    p.line(13,16,197,16,faint,.35);p.txt(13,9,'ST12 / '+(k or 'ALL'),3.2,color,'MB')
    p.txt(41,9,detail,3.2,muted)
    p.txt(197,8.8,'%02d'%page,4.2,color,'MB','r')
    if last:p.c.showPage()
    else:p.next()
def cuehead(p,k,sub,q):
    p.box(0,286.5,210,10.5,edge.get(k,ink),edge.get(k,ink))
    p.txt(13,290,'STATION 12    /    SIDES     ·     '+(k or 'ALL'),3.5,white,'MB')
    p.txt(197,290,q,3.5,white,'MB','r')
    p.txt(13,274.2,sub,6.1,edge.get(k,ink),'CB')
def index(p,plan,total):
    bookmark(p.c,'start','十二号站 · 现场演员分本')
    p.box(0,247,210,50,ink,ink)
    p.txt(13,281,'STATION 12   /   REHEARSAL SIDES',3.85,'#8bd0c2','MB')
    p.txt(197,281,'12.1    +    A4',3.8,white,'M','r')
    p.txt(13,257,'十二号站',13.8,white,'CB')
    p.txt(197,258,'现场演员分本',6.4,white,'CB','r')
    f=DEPT['04']/'角色对照.jpg'
    h=picture(p,f,0,247,210)
    y=247-h-11
    p.txt(13,y,'按角色分印',5.5,ink,'CB')
    p.txt(197,y,'双面长边翻页    /    每份从奇数页开始，含个人排练记录',3.45,muted,'CN','r')
    for k,a in plan.items():
        y-=16.8
        p.box(13,y-4.0,11.2,11.2,edge[k],edge[k]);p.txt(18.6,y-.35,k,5.2,white,'MB','c')
        p.txt(29,y,label[k],4.45,edge[k],'CB')
        p.txt(55,y,sides[k]['title'],4,ink,'CB')
        ct=a['info']
        p.txt(145,y,'%d 个段落　%s'%(ct['roles'],str(ct['take'])+' 句' if ct['take'] else '无台词'),3.62,muted,'CN','r')
        p.txt(197,y,'%02d — %02d'%(a['start'],a['end']),4.73,edge[k],'MB','r')
        p.c.linkRect('',k,(13,y-5,197,y+8),relative=1,thickness=0)
        p.line(13,y-6.5,197,y-6.5,faint,.21)
    foot(p,'',1,'七种造型　/　五名现场演员　/　合计 %d 页　/　演员另配带尾、舞监、操盘与监护岗位'%total)
    cuehead(p,'','排第一遍前','70:00    /    04-07')
    y=260
    for title,body in [
        ('这一场谁在走','公元 2000 年。几名大学生躲避沙暴，误进一座明天就要封死的旧站。台上没人知道完整的事。学生跟队走、坐下、看和听，无须答话、辨字或帮忙操作。开场前另做安全说明。'),
        ('认钟，不赶钟','左栏是这一段的全场起止，Q 是事件索引。中间的小钟是动作和原话实际发生的分钟、秒。接词只抄对手刚才一句的尾部。听漏时看同拍动作与舞监，不催学生，也不补一段解释。'),
        ('23:00 分开，35:30 汇合','A 留调度室跟马拉特，B 去病房跟阿妮娅。两边看到的事不同。29:35 是同一声雷，31:40 跟 P 的最后一个数压手，33:57「病区齐」只到警察耳边。真实清点另报。走慢则在本侧续动作。'),
        ('看得到的手与看不到的人','触点是演员手势的参考位置，近身是两人配合。替件在隔景里或托架上工作，人员自己撤出。传声写明戏内送达处。排练用声场已带拟音，录音对白另录。不同声音不能在同一端放两次。'),
        ('没有灯、没有回音或来不及','先等舞监，不自行接通或补发。遇人身不适、失联、错位、通路异常或设备状态不明，立即中止并接应。台词、站位和演出手势不构成安全许可。始终留出退路。'),
        ('五本一起排','先通读个人路线与三个练习，再按时码排交接。灰字是对手，橙色大字是本人原话，绿色是传声、道具或近身配合。疑义对照同号全程台本。录音请取画外音录制本，动作时点以最新全轨表核对。')]:
        p.txt(13,y,title,4.95,petrol,'CB');y-=8.2
        y=p.para(13,y,body,181,3.93,6.45,ink)-10
    assert y>13,y
    foot(p,'',2,'K 为后台检修廊，W0 西口，E0 东口，E6 为北闸站外接应口。所有走位均待现场核定。')
def cover(p,k,a):
    S0=sides[k];cl=edge[k];ct=a['info'];pics=S0['pics']
    bookmark(p.c,k,label[k]+'　'+S0['title'])
    p.box(0,212,210,85,cl,cl)
    p.txt(13,283,'STATION 12   /   CASE '+k,3.9,white,'MB')
    p.txt(13,260,label[k],12.6,white,'CB')
    p.txt(13,247,page_name[k],5.05,white,'CB')
    p.txt(13,225,S0['title'],6.0,white,'CB')
    pw=62 if len(pics)==1 else 42
    for i,pic in enumerate(pics):
        x=197-(len(pics)-i)*(pw+2.2)+2.2
        h=picture(p,BUILD/'studio'/(pic+'hero.jpg'),x,291 if len(pics)==1 else 280,pw)
        if len(pics)>1:p.txt(x,224,{'M1':'M1   铝罐','M2':'M2   伏行体','L':'L   现场','L0':'L0   旧带'}[pic],3.45,white,'CB')
    p.txt(13,201,'本人 %d 段　 /　 %s　 /　 参考触点 %d 处　 /　 近身配合 %d 次'%(ct['roles'],str(ct['take'])+' 句现场原话' if ct['take'] else '全程无台词',ct['reach'],ct['meet']),3.78,cl,'CB')
    p.txt(197,201,'PP. %02d - %02d'%(a['start'],a['end']),3.8,cl,'MB','r')
    y=188
    for h,t in [('起念',S0['head']),('做法',S0['body']),('退路',S0['note'])]:
        p.txt(13,y,h,4.6,cl,'CB');y=p.para(37,y,t,159,4.08,6.9,ink)-6.5
    y=min(y-4,125)
    p.line(13,y+7,197,y+7,cl,.53)
    p.txt(13,y,'这一路在哪儿歇气',4.6,cl,'CB')
    p.txt(197,y,'起止含候位和离光，分本内的地点跟随观众所在房间',3.42,muted,'CN','r')
    y-=11
    who=[r for r in relief if r[0]==k]
    step=min(16,(y-13.5)/len(who))
    for r in who:
        p.txt(13,y,r[1]+'–'+r[2],3.44,cl,'MB')
        fit(p,40,y,34,r[4],3.5,muted,'CB')
        end=p.para(76,y,r[5],121,3.55,5.1,ink)
        assert y-end<step,(r,y-end,step)
        p.line(13,y-step+4.5,197,y-step+4.5,faint,.22);y-=step
    assert y+step>18
    foot(p,k,a['start'],page_name[k]+'　 /　 这份分本带进排练场。末页记下换装、呼吸与退路的实测。')
def perform(p,k,pg,a):
    cl=edge[k]
    for i,(records,h) in enumerate(a['pages']):
        title=records[0]['r']['start']+' — '+records[-1]['r']['end']
        bookmark(p.c,k+str(i),title+'　'+records[0]['r']['beat'],1)
        cuehead(p,k,label[k]+'　/　'+page_name[k],title)
        p.txt(197,274.5,'个人段落　%02d / %02d'%(i+1,len(a['pages'])),3.8,cl,'CB','r')
        y=267.5
        extra=min(6,(242-h)/len(records))
        for b in records:
            r=b['r'];p.box(13,y-8.1,184,8.1,hues[k],hues[k]);p.box(13,y-8.1,2,8.1,cl,cl)
            p.txt(17,y-5.65,r['start'],3.9,cl,'MB');p.txt(30.5,y-5.65,r['end'],3.35,muted,'M')
            p.txt(50,y-5.65,r['beat'],4.14,cl,'CB')
            fit(p,160,y-5.65,58,r['zone']+('   /   '+r['track']+' 线' if r['track']!='ALL' else ''),3.44,muted,'CB','r')
            p.txt(195,y-5.65,r['id'],3.44,cl,'MB','r')
            yt=y-13.8
            for m,txt,f,col,face,lh,x in b['cells']:
                if m:
                    typ='MB' if m[0].isdigit() else 'CB'
                    p.txt(45,yt,m,min(3.75,f),col,typ,'r')
                p.txt(x,yt,txt,f,col,face)
                yt-=lh
            y-=b['height']+extra
            assert yt>14,(k,r['id'],yt)
        assert y>19,(k,y)
        foot(p,k,pg,'接　对手话尾　　随　说话时的动作　　同拍　现场提示　　触点与近身按彩排调整')
        pg+=1
    return pg
def essay(p,k,pg):
    cuehead(p,k,'出光与退光　/　'+page_name[k],'BODY AND SHADOW')
    frames={
        'P':[(2,'13:10　让人先看见不动的参照','站在固定侧。手掌靠着扶手，眼睛先跟标带走。听到动静时先看第一排，再看最后一排。没有运动许可也能接这一段。'),(7,'49:15.5　半句之后','把后半句话留在隔景后，向西退。手臂停在自己一侧，放开那一瞬的垂手是替件。你不需要坠落。')],
        'V':[(1,'06:03　从观众眼前走开','先提左肩，再自己侧步进遮光翼。袖子留在隔景里。长臂先向东，你再朝同一侧跟过去。'),(8,'63:53　先接盆','她在一盆远处停住。先接稳，转向台面。等她从右臂上取下红衣再走。放下盆，目光跟住脚步。')],
        'F':[(4,'29:39　这句话只留在房里','贴近。掌根落下后的笑放一点进耳机，话说给身边人听。警察的问题传来，隔一口气再凑回话筒。'),(8,'64:40　不要叫玩家过来','手心去找那条腕带，旧衣遮住根部。往回带的时候先松掌再牵住袖口，给下垂的手指留一点时间。')],
        'L':[(4,'29:35　掌根落下','等她贴近，动作比第一声呼吸晚。手碰固定软点，另一侧同一声雷。回手时掌背转向她，把人往后赶。'),(8,'63:34　这一次是朝她靠近','先放开指尖再向前，单手给她补拍。64:13 离光后经 W0 撤。衣袖与腕带接下来的动作交给姐姐。')],
        'M':[(3,'26:20　先转肩，再转筒','脚停在东侧实标。上端轮廓先被百叶切成细银线，展叶后才转。全装不钻侧门，不实击任何窗面。'),(6,'43:10　左先退，右后进','你在画面左边。先撤半拍，把空间留给莉达的长手。让影子短暂交叠，两人身体保持分离。')]}
    bookmark(p.c,k+'ref','出光与退光',1)
    y=266
    for n,ttl,body in frames[k]:
        for m,x in [('明场',13),('压光',106.5)]:
            f=DEPT['04']/'场景图'/('POV%02d_%s.jpg'%(n,m))
            picture(p,f,x,y,90.5)
            p.txt(x,y-58,('看落点　/　' if m=='明场' else '看轮廓　/　')+m,3.55,edge[k],'CB')
        y-=70;p.txt(13,y,ttl,5.05,edge[k],'CB')
        y=p.para(13,y-8.5,body,183,4,6.9)-15
    p.line(13,y+6,197,y+6,faint)
    p.para(13,y-2,'只在明场检查行进和回撤。压光时只排出手与接应。照度、装具重心、快拆、散热与可视范围由现场单独验证。模特图只给出外轮廓。',182,3.65,6.25,muted)
    assert y>41,y
    foot(p,k,pg,'同眼位渲染示意　/　影片压缩了部分时段。出场以台本、实际净场与舞监指令为准。')
def record(p,k,pg):
    bookmark(p.c,k+'rec','个人排练记录',1)
    cuehead(p,k,label[k]+'　/　个人排练记录','TAKE   ____   /   ____')
    cl=edge[k];p.txt(13,260,'日期　　　　　　　　　　演员　　　　　　　　　　场次　　　　　　　　　　人数　　　',3.95,cl,'CB')
    p.line(13,257,197,257,cl,.42)
    y=244
    cc=[r for r in costume if r[0]==k]
    if cc:
        p.txt(13,y,'两次入廊之间的分配',4.75,cl,'CB')
        p.txt(197,y,'目标秒数　/　实际逐项测。时间不够就取消露出',3.45,muted,'CN','r')
        y-=11
        cols=[13,45,60,77,94,111,128,145,167]
        for x,t in zip(cols,['出廊至再入','可用','卸装','外圈','穿装','核验','休息','机动','实际总秒']):
            p.txt(x,y,t,3.25,muted,'CB')
        y-=9
        for z in cc:
            for x,t in zip(cols,[z[1]+'–'+z[2],*z[3:10],'_________']):
                p.txt(x,y,t,3.34,cl if x in (13,145) else ink,'MB' if x in (13,145) else 'M')
            y-=5.6;fit(p,13,y,184,z[10],3.32,muted);p.line(13,y-2.6,197,y-2.6,faint,.25);y-=8.3
        y-=5
    else:
        p.txt(13,y,'今天先放下词，单排三处',4.8,cl,'CB');y-=13
    for i,t in enumerate(tips[k]):
        p.txt(13,y,'%02d'%(i+1),4.1,cl,'MB')
        y=p.para(25,y,t,171,3.97,6.95,ink,'CB')-4
        for _ in range(1 if cc else 3):
            p.line(25,y-3,197,y-3,faint,.26);y-=10
        y-=5
    assert y>30,(k,y)
    p.line(13,y,197,y,cl,.53)
    p.txt(13,y-8.2,'实排耗时、漏拍位置、视线与疲劳。需要取消的动作单独圈出。',3.87,cl,'CB')
    y-=21
    while y>21:
        p.line(13,y,197,y,faint,.27);y-=10
    foot(p,k,pg,'未测不能填「通过」。如实记录疲劳和漏拍，交舞监复核。场间恢复和换班单列。',last=k==list(sides)[-1])
if __name__=='__main__':
    plan={};n=3;acc=defaultdict(int)
    for k in sides:
        pages,info=script(k);sz=2+len(pages)
        for z in info:acc[z]+=info[z]
        if sz%2:sz+=1
        plan[k]=dict(start=n,end=n+sz-1,pages=pages,info=info)
        n+=sz
    assert acc['take']==135 and acc['reach']==len(marks) and acc['meet']==2*len(gifts)
    obj=document(S/'ST12_演员分本.pdf',210,297,'十二号站　/　现场演员分本')
    p=Paper(obj);index(p,plan,n-1)
    for k,a in plan.items():
        cover(p,k,a)
        pg=perform(p,k,a['start']+1,a)
        if pg<a['end']:
            essay(p,k,pg);pg+=1
        assert pg==a['end']
        record(p,k,pg)
    obj.save()
    (BUILD/'sides.json').write_text(json.dumps({k:{j:r[j] for j in ('start','end','info')} for k,r in plan.items()},ensure_ascii=False))
    print('Sides',n-1,'pages',dict(acc))
