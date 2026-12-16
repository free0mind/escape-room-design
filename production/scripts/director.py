"""Editorial director's book, two forms from a single manuscript. Pages in millimetres."""
from sheets import *
from reportlab.lib.utils import ImageReader
import re
W,H=240,320
night='#112729';paper='#f5f2e8';sand='#e8e1ce';green='#135e60';red='#bd4023';faint='#c7d1c9';mute='#54716c';label='#add0c1'
links='https://zwgk.mct.gov.cn/zfxxgkml/zcfg/gfxwj/202304/t20230419_943203.html'
pages=[]
for line in (BASE/'production/design/director.txt').read_text().splitlines():
    if line.startswith('#') or not line:continue
    if line.startswith('@'):
        c,title,img,note=line[1:].split('|');q=dict(c=c,title=title,img=img,note=note,lines=[]);pages.append(q)
    else:q['lines'].append(line.split('|'))
root=DEPT['01']
pictures=DEPT['04']/'场景图'
def reflow(st,face,sz,width):
    # group identifiers, western numbers and punctuation that belongs to previous glyph
    out=[];current=''
    for word in re.findall(r'[a-zA-Z0-9]+(?:[.:/—+–-][a-zA-Z0-9]+)*|.',st):
        trial=current+word
        if fontwidth(trial,face,sz)>width and current and word not in '，。？“”》、！：…）〉』】」':
            if current[-1:] in '“《（〈「【':
                current,a=current[:-1],current[-1:]
            else:a=''
            out.append(current.rstrip());current=a+word.lstrip()
        else:current=trial
    if current:out.append(current.rstrip())
    if len(out)>1 and len(out[-1])<=3:
        n=max([i+1 for i,ch in enumerate(out[-2]) if ch in '，。！》、：' and len(out[-2])-13<i<len(out[-2])-3]or [len(out[-2])-5])
        if n>0:
            out[-1]=out[-2][n:]+out[-1];out[-2]=out[-2][:n]
    return out
def addphoto(p,path,x,y,w,h):
    p.c.drawImage(str(path),x,y,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
def mark(c,n,title):
    c.bookmarkPage(n);c.addOutlineEntry(title,n)
def subline(a,no,word,accent):
    a.box(0,0,W,H,paper,paper)
    a.box(0,H-2.6,W,2.6,accent,accent)
    a.txt(14,H-14,'СТАНЦИЯ 12',3.66,accent,'MB')
    a.txt(55,H-14,'/     导演手册',3.59,night,'CB')
    a.txt(W-14,H-14,word,3.62,accent,'CB','r')
    a.line(14,H-19,W-14,H-19,night,.30)
    a.txt(14,8.3,'ST12   /   12.1',3.1,mute,'M')
    a.txt(W-14,8.3,no,3.65,night,'MB','r')
def cover(a):
    mark(a.c,'cover','十二号站')
    a.box(0,0,W,H,night,night)
    a.box(0,H-2,W,2,red,red)
    a.txt(14,299,'СТАНЦИЯ 12     /     18.04.2000',4.35,label,'MB')
    a.txt(W-14,299,'咸海东岸     •     剧透版',4.05,label,'CB','r')
    a.txt(12.75,254,'十二号站',27.8,paper,'CB')
    a.txt(13.5,232,'导演手册',9.8,paper,'CB');a.txt(W-14,233,'DIRECTION     /     12.1',4.4,label,'M','r')
    addphoto(a,pictures/'POV03_暗场.jpg',0,84,W,135)
    a.box(0,82,W,2,red,red)
    a.txt(14,58,'沙暴里，有人听见了雨。',8.45,paper,'CB')
    a.line(14,33,W-14,33,mute,.3)
    for x,l,sub in [(14,'70:00','现场时间'),(66,'4 – 7','实习学生'),(114,'5','现场演员'),(158,'A + B','同步分线'),(202,'150','平米')]:
        a.txt(x,21,l,6.63,label,'MB');a.txt(x,10.6,sub,3.84,paper)
def index(a):
    mark(a.c,'idx','索引')
    subline(a,'00','查阅方式',green)
    a.txt(13,279,'从玩家站的地方看',10.24,night,'CB')
    a.para(14,264,'先走完全程，再选一名演员重走。点下面的片名直接跳页。精确到秒的走位、台词、声光与机关许可，使用同目录的《全程台本》。',207,4.0,6.43,mute)
    for i,q in enumerate(pages):
        y=239-i*9.42;col=red if 8<=i<=10 else green
        a.line(14,y+6.5,W-14,y+6.5,faint,.21)
        a.txt(14,y,'%02d'%(i+1),4.14,col,'MB')
        a.txt(29,y,q['c'],3.83,mute,'CN')
        a.txt(119,y,q['title'],4.28,night,'CB')
        a.c.linkRect(q['title'],'p'+str(i+1),(13,y-2,226,y+6),relative=1,thickness=0)
    assert y>30,y
    a.line(14,25,226,25,night,.26)
    a.txt(14,17,'主创与合排用本   /   不在玩家面前播放明场图、拆解动画和字幕参考。',3.82,green,'CB')
def insets(a,i,y):
    if i==2:
        a.box(14,31,212,26,night,night)
        a.line(22,44.5,217,44.5,mute,.37)
        slots=[(0,'1980','收养'),(40,'16.04.90','病床 · 六步'),(84,'1990','坍塌 · 封井'),(124,'17.04.00','深夜试线'),(168,'18.04.00','沙暴 · 今天')]
        for t,(x,j,k) in enumerate(slots):
            a.txt(22+x,48,j,3.52,label,'MB')
            a.circle(22+x,44.5,1.16,red if t==4 else paper,red if t==4 else paper)
            a.txt(22+x,36,k,3.56,paper,'CB')
    if i==11:
        a.box(14,31,212,54,night,night)
        a.txt(19,76,'K   /   两次过廊，中间让出 V3 和 V4。每段都先实报清场',3.93,paper,'CB')
        u=lambda sec:33+(sec-1320)/810*185
        for at,lab in [(1320,'22:00'),(1500,'25:00'),(1680,'28:00'),(1850,'30:50'),(2030,'33:50'),(2130,'35:30')]:
            a.line(u(at),43,u(at),68,'#3e5956',.21)
            a.txt(u(at),36.2,lab,2.96,label,'M','c')
        for lab,z in [('A',63),('B',51)]:
            a.txt(19,z,lab,4.05,paper,'MB')
        for z,at,bt,clr,cap in [(52,1380,1420,red,'K'),(64,1510,1650,green,'M1'),(52,1680,1840,red,'L'),(64,2010,2078,green,'K'),(52,2079,2130,red,'D45')]:
            a.box(u(at),z-3.73,u(bt)-u(at),7.46,clr,clr)
            a.txt((u(at)+u(bt))*.5,z-1.09,cap,3.22,paper,'MB','c')
        a.txt(u(1890),62,'31:30',3.18,paper,'MB','c');a.txt(u(1890),50,'同按',3.43,paper,'CB','c')
    if i==18:
        for j,(k,name) in enumerate([('H3','外套'),('H4','两条腕带'),('H7','软袖'),('H9','制服手套'),('H10','空袖与托架'),('H12','复位杆')]):
            xx=14+35.9*j
            addphoto(a,DEPT['04']/'预览'/(k+'.jpg'),xx,41,32.6,32.6)
            a.txt(xx,34,k,3.31,red,'MB');a.txt(xx+8.8,34,name,3.57,night,'CB')
    if i==19:
        for j,(k,title) in enumerate([('POV06_暗场','R5  /  剧情照明示意'),('R5_回升舱','R5  /  审图照明示意')]):
            addphoto(a,pictures/(k+'.jpg'),14+j*107,38.4,105,43.5)
            a.txt(66.5+j*107,31.6,title,3.56,night,'CB','c')
    if i==20:
        vals=[('44:15','47:15',[38,0,32,22,53,35]),('50:20','53:30',[12,70,16,25,48,19])]
        cols=['#244451','#415e66','#5e7775','#477977','#137167','#b94124']
        a.txt(14,80,'M    /    换装窗口拆分     ·     单位为秒，按计划值分配',3.93,night,'CB')
        for j,(u,v,counts) in enumerate(vals):
            yy=64-15*j;xx=38
            a.txt(14,yy+2.5,u,4,night,'MB');a.txt(226,yy+2.5,v,4,night,'MB','r')
            for k,n in enumerate(counts):
                if not n:continue
                ww=n/sum(counts)*163
                a.box(xx,yy,ww-.42,9.7,cols[k],cols[k]);a.txt(xx+ww/2,yy+3.49,str(n),3.45,paper,'MB','c')
                xx+=ww
        for j,t in enumerate(['卸件','外圈','穿装','核验','休息','机动']):
            a.box(14+j*36,34,7,4.4,cols[j],cols[j]);a.txt(24+j*36,34.49,t,3.5,night)
    if i==21:
        from verify_space import marks,marks5
        for j,(sub,people) in enumerate([('就座  /  R5',marks['R5']),('离席  /  R5bis',marks5)]):
            x=14+108*j;r0=12.25
            a.box(x,29,104,64,night,night)
            a.txt(x+5,85,sub,3.8,paper,'CB')
            a.txt(x+97,85,'N ↑',3.6,label,'CB','r')
            px=lambda z:x+20+(z-4.8)*r0
            py=lambda z:31+(z-5.8)*r0
            a.box(px(4.8),py(5.8),5.4*r0,4.1*r0,'#92aaaa',lw=.26)
            for q in ['T2A','T2B','T2F']:
                it=props[q]
                a.box(px(it['x']-it['dx']/2),py(it['y']-it['dy']/2),it['dx']*r0,it['dy']*r0,'#638f8c','#284941')
            a.line(px(6.54),py(5.9),px(9.78),py(5.9),'#f5c18b',1.04)
            a.txt(x+4,py(7.31),'D56',3.12,label,'M');a.txt(x+91,py(7.31),'D45',3.12,label,'M')
            a.txt(x+4,py(6.1),'S5',3.12,label,'M')
            for n,tx,ty,r in people:
                if ty<5.8:continue
                fill=paper if n.startswith('U') else red
                a.circle(px(tx),py(ty),2.57,fill,fill)
                a.txt(px(tx),py(ty)-.95,n[-1],2.79,night if fill==paper else paper,'MB','c')
            if j:a.txt(px(7.4),py(6.13),'P   窗外',3.06,label,'CB','c')
    if i==22:
        a.box(14,29,212,63,night,lw=.28)
        a.box(14,81,212,11,night,night)
        for xx,cap in [(18,'实排自查项'),(93,'执行人'),(127,'复核人'),(161,'问题与修正后复查时间')]:a.txt(xx,84.8,cap,3.64,paper,'CB')
        for xx in (89,123,157):a.line(xx,29,xx,81,mute,.26)
        for j,lab in enumerate(['前厅演示、退出路线与通信','清场、人数、过门及装备快拆','固定席、停演与异常接管','每局防火巡查及设备复位']):
            a.line(14,81-13*j,226,81-13*j,mute,.21)
            a.txt(18,72.9-13*j,lab,3.8,night)
    if i in [2,11,18,19,20,21,22]:
        assert y>reserve[i],(i,y)
reserve={2:58,11:86,18:76,19:83,20:84,21:96,22:94}


def spread(a,i,q):
    n='%02d'%i
    mark(a.c,'p'+str(i),n+'   '+q['title'])
    accent=red if i in (5,6,9,10,14,16,20,22) else green
    subline(a,n,q['c'],accent)
    a.c.linkRect('回到目录','idx',(10,H-19,99,H-6),relative=1,thickness=0)
    a.txt(13.35,282,q['title'],10.83,night,'CB');a.txt(226,282,n,9.3,accent,'MB','r')
    assert fontwidth(q['title'],'CB',10.83)<194
    y=265
    if q['img']!='-':
        path=DEPT['04']/'角色对照.jpg' if q['img']=='CAST' else pictures/(q['img']+'.jpg')
        ww,hh=ImageReader(str(path)).getSize();h=min(119.26,212*hh/ww)
        addphoto(a,path,14,272-h,212,h)
        y=272-h-10.3
    # Fit inside the text region with body type held near 11.8 pt.
    for point in range(434,351,-3):
        sz=point*.01;head=sz*1.126;lh=1.516*sz
        paragraphs=[(t,reflow(p,'CN',sz,210)) for t,p in q['lines']]
        numlines=sum(len(l) for t,l in paragraphs)
        gap=min(8,(y-reserve.get(i,24)-2-lh*numlines-len(paragraphs)*head*1.54)/max(1,len(paragraphs)-1))
        if gap>1.12:break
    assert gap>1.1,(i,gap,y,point)
    for k,(title,lines) in enumerate(paragraphs):
        a.txt(14,y,title,head,accent,'CB')
        y-=head*1.54
        for line in lines:
            a.txt(14,y,line,sz,night,'CN')
            assert fontwidth(line,'CN',sz)<216,(line,i)
            y-=lh
        if k!=len(paragraphs)-1:y-=gap
    assert y>24,(y,i)
    insets(a,i,y)
    nt=q['note'];a.line(14,23.4,226,23.4,accent,.3)
    size=min(3.46,3.46*210/fontwidth(nt,'CN',3.46))
    assert size>3.15,(i,size)
    a.txt(14,16.4,nt,size,mute)
    if i==len(pages):a.c.linkURL(links,(14,14,225,22),relative=1,thickness=0)
    print(n,q['img'],round(sz,2),round(y,1))
def make():
    cv=document(root/'ST12_导演手册.pdf',W,H,'十二号站 · 导演手册')
    a=Paper(cv);cover(a);a.next();index(a)
    md=['# 十二号站 · 导演手册','**咸海东岸，2000 年 4 月 18 日。** 70 分钟，4–7 名实习学生，5 位演员。下文含全部剧情。','[全程台本](ST12_全程台本.pdf)　[并轨排练本](../02_时间轴/并轨排练本.html)　[时间轴](../02_时间轴/show.json)']
    for i,q in enumerate(pages):
        a.next();spread(a,i+1,q)
        md+=['## %02d  %s'%(i+1,q['title']),'*'+q['c']+'*']
        for title,p in q['lines']:
            if title.startswith('适用边界'):p=p.replace('《剧本娱乐经营场所消防安全指南（试行）》','[《剧本娱乐经营场所消防安全指南（试行）》]('+links+')')
            md.append('**'+title+'**　'+p)
        md+=['> '+q['note']]
    (root/'导演手册.md').write_text('\n\n'.join(md)+'\n')
    cv.showPage();cv.save()
if __name__=='__main__':make()
