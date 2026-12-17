"""Print editions. A4 narrative and desks, A3 landscape show book.
Millimetres, increasing north. Text kept as real text, bookmarks at every part.
"""
from roles import *
from paper import *
import shutil,functools
from pypdf import PdfReader
ART=D['04']/'场景图';STUDIO=D['04']/'预览'
SCENES={int(x.name[:2]):x for x in ART.glob('*_检视.jpg')}
PEOPLE={'V':('#436457','维克托','眼镜、方戒、灰围巾。先做事，最后才看人。'),
        'N':('#983A2C','阿妮亚','手里一直有东西。听见“姐”再把手摊开。'),
        'L':('#326579','莉达','手早于脸。顶住另一边之前，先扶好自己的肩。'),
        'M':('#424E55','铝罐','铝筒转正以前，垂手先停。只对动静做反应。'),
        'U':('#815F4C','伏行体','低的是影子。把力气留给缩回去的那一下。')}
CO={'ALL':INK,'A':CLAY,'B':STEEL,**{k:v[0]for k,v in PEOPLE.items()}}
def prooffile(p,words=None):
    v=PdfReader(p.path)
    assert len(v.pages)==p.n-1
    if words:
        text=re.sub(r'\s+','',''.join(pg.extract_text()for pg in v.pages))
        def norm(a):return re.sub(r'\s+','',a)
        missing=[i for i in words if norm(i) not in text]
        assert not missing,(p.path.name,len(missing),missing[:2])
def report(t):return str(t).replace('｜','  /  ')
def label(p,x,y,s,font='c',z=3.55,c=INK,**kw):return p.label(x,y,s,z,c,font,**kw)
def folio(p,m,story=False):
    p.line(17,16,p.w-17,16,ASH,.23)
    p.label(17,9.2,'十二号站',3.3,INK,'t')
    p.label(38,9.4,m,2.87,MUTED,'c')
    p.label(p.w-17,9.35,'02   /   %02d'%p.n,3.05,CLAY,'n','r')
def cover(p,cn,en,captions,file,n=12,pin=(.5,.5),tone=INK,tag='S  T  A  T  I  O  N     /     1  2'):
    p.mark(cn)
    p.box(0,0,p.w,p.h,tone)
    yy=p.h*.495
    p.image(SCENES[n] if not file else file,0,yy,p.w,p.h-yy,'cover',pin)
    p.box(0,yy-1.3,p.w,1.3,CLAY)
    p.label(17,yy-16,tag,3.38,'#BED3CF','m')
    p.label(17,yy-33,'十二号站',6.11,'#DDAC7F','t')
    p.label(17,yy-56,cn,13.1,PAPER,'t',maxw=p.w-40)
    p.label(17,yy-68,en.upper(),4.11,'#A5BBB8','m',maxw=p.w-43)
    for j,v in enumerate(captions):
        p.label(17,yy-86-7.81*j,v,4.14 if j==0 else 3.78,WHITE if j==0 else '#C8D3CD','s'if j else 'c',maxw=p.w-35)
    p.line(17,20,p.w-17,20,'#668085',.26)
    p.label(17,10,'ST12     /     EDITION 02',3.25,'#CFDCD6','m')
    p.label(p.w-17,10,'2000 . 04 . 18',3.25,'#CFDCD6','m','r')
    p.next()
def story():
    src=next((BASE/'output').glob('*玩家视角*.md'));shutil.copy2(src,S1/src.name)
    story=src.read_text()
    p=Page(S1/(src.stem+'.pdf'),'十二号站   ·   玩家视角完整剧情')
    shots=[1,3,5,8,9,20,17,19,2,21]
    copy=[]
    cover(p,'玩家视角完整剧情','The story / From the audience',['哈萨克斯坦，咸海东岸。','我们躲进一座气象站。井铃响了，送上来一趟空车。',''],None,1)
    for j,sec0 in enumerate(story.split('\n## ')[1:]):
        head,*pp=sec0.strip().split('\n\n');tim,name=head.split('　')
        tone=CLAY if j in (0,3,9)else STEEL if j==4 else INK
        p.mark(head)
        p.label(17,277,tim.replace(' - ','   /   '),3.66,tone,'n')
        p.line(74,278,192,278,ASH,.27)
        p.label(17,260,name,8.23,tone,'t')
        f='s';sz=4.47
        def measure(sz):
            return sum(len(split(v,175,sz,f))for v in pp)
        while measure(sz)*7.76+3.6*(len(pp)-1)>221:sz-=.035
        dy=min(sz*1.849,(221-3.57*(len(pp)-1))/measure(sz))
        space=218-dy*measure(sz)-3.57*(len(pp)-1);y=244
        if space>34:
            ch=min(97,space-7)
            file=SCENES[shots[j]]
            if j==9:file=D['06']/'照片/1983_合影.png';ch=min(105,space-5.2)
            p.image(file,17,250-ch,176,ch,pin=(.5,1 if j==9 else .72 if j==2 else .51))
            y-=ch+7
        for v in pp:
            copy.append(v)
            y=p.para(17.25,y,v,175,sz,dy,INK,f)-3.57
        assert y+dy>20,(j,y,dy)
        folio(p,'玩家视角    /    '+('西边'if j==3 else '东边' if j==4 else '同行'))
        p.next()
    p.done();prooffile(p,copy)
def rowchunks(items,num):
    return [items[i:i+num]for i in range(0,len(items),num)]
def pagesplit(items,maxn):
    n=math.ceil(len(items)/maxn)
    return [items[round(j*len(items)/n):round((j+1)*len(items)/n)]for j in range(n)]
def marks(p,x,y,w,qs):
    a=qs[0]['start'];b=qs[-1]['end'];c=CO[qs[0]['track']]
    ww=lambda t:w*t/4200
    p.box(x,y,w,1.72,WOOL)
    p.box(x+ww(a),y,ww(b-a),1.72,c)
    for t in (1170,1890,2160,2640,3540,3930):p.line(x+ww(t),y-.62,x+ww(t),y+2.13,ASH,.19)
def flex(p,x,top,w,dh,series,pad=1.4,h=3.57,gap=1.2,ratio=1.45):
    z=h
    while z>2.80:
        lines=[(split(q,w-2*pad,z,f),f,c)for q,f,c in series if q]
        size=sum(len(v)*z*ratio for v,_,_ in lines)+max(0,len(lines)-1)*gap+pad*2
        if size<dh:break
        z-=.06
    assert size<dh+.2,('TEXTOUT',p.path,p.n,lines,size,dh)
    y=top-pad-z-.2
    for v,f,c in lines:
        for j,t in enumerate(v):
            p.label(x+pad,y,t,z,c,f,maxw=w-2*pad)
            y-=z*ratio
        y-=gap
    return top-size
def head(p,title,code,scope,qs,lab,sub='',f='t'):
    p.box(0,p.h-1.48,p.w,1.48,CO[qs[0]['track']])
    p.label(13,p.h-11.7,scope,3.04,STEEL,'n')
    p.label(13,p.h-23.1,title,7.53,INK,f,maxw=p.w-129)
    if sub:p.label(p.w-13,p.h-11.4,sub,3.13,MUTED,'c','r')
    p.label(p.w-13,p.h-22.6,qs[0]['clock']+'  /  '+sl(qs[-1]['end']),5.01,CLAY,'n','r')
    marks(p,p.w-123,p.h-21.8,57,qs)
    p.line(13,14.6,p.w-13,14.6,ASH,.24)
    p.label(13,8.2,'STATION 12    /    02',2.97,INK,'n')
    p.label(63,8.1,lab,2.98,MUTED,'c',maxw=p.w-110)
    p.label(p.w-13,7.65,code+'    '+str(p.n).zfill(3),3.14,CLAY,'n','r')
def bar(p,start,y,cols,headers,fsize=3.28):
    p.box(start,y-9,sum(cols),9,INK)
    for j,(w,v)in enumerate(zip(cols,headers)):
        p.label(start+2.4,y-6,v,fsize,WHITE,'b',maxw=w-4)
        if j:p.line(start,y-8,start,y-1,MUTED,.23)
        start+=w
def chapter(seq):
    return [(m,[c for c in seq if c['chapter']==m])for m in dict.fromkeys(q['chapter']for q in seq)]
def pagecontents(p,contents,name,heads):
    p.mark('检索')
    p.box(0,p.h-1.88,p.w,1.88,CLAY)
    p.label(14,p.h-14,'STATION 12     /    PERFORMING EDITION     /    02',3.7,MUTED,'m')
    p.label(14,p.h-31,name,9.85,INK,'t')
    p.line(14,p.h-37,p.w-14,p.h-37,INK,.44)
    x=14;y=p.h-49
    for t in heads:
        y=p.para(x,y,t,186,3.71,6.24,INK,'c')-2.64
    if p.w<300:y-=9
    else:
        p.image(ART/'演出换件台.jpg',221,20,184,108)
    z=p.h-50 if p.w>=300 else y
    for i,(k,row)in enumerate(contents):
        title,clock,pages=row
        x=221 if p.w>=300 else 14
        p.label(x,z,title,4.15,INK,'t',maxw=90)
        p.label(x+98,z,clock,3.38,STEEL,'m')
        p.label(x+181,z,str(pages).zfill(3),3.75,CLAY,'n','r')
        p.c.linkRect(title,'entry'+str(i),(x,z-2,x+181,z+5),relative=1,thickness=0)
        p.line(x,z-3.22,x+181,z-3.22,ASH,.16);z-=11.14
    if p.w>=300:
        p.image(SCENES[19],14,20,186,128,pin=(.5,.55))
        p.label(14,153,'C03    /    让手先于台词出现',4.71,STEEL,'t')
    folio(p,'目录可点击。分线共用一只钟。');p.next()
def shared(name='贯通'):
    body=editions[name]['cues']
    extra='_'+name if name!='贯通'else ''
    p=Page(S1/('全程台本'+extra+'.pdf'),'全程台本  /  '+name,420,297)
    idx=[];groups=[];n=2;reads=[]
    for j,(ch,sub)in enumerate(chapter(body)):
        step=4
        chunks=pagesplit(sub,step)
        idx.append((j,(ch,sub[0]['clock']+' – '+sl(sub[-1]['end']),n)))
        n+=len(chunks);groups.append((ch,chunks))
    pagecontents(p,idx,'全程台本    /    '+name+'走位',[
        '台本由玩家看到的事往回排。先看左栏，确认队尾能看见主动作。中栏是五位演员各自的起拍，右栏给灯、声、画面、道具和场监。',
        '每段内的分秒均从全场开头算。动作起拍允许在同段内随呼吸调整。P 编号对应《取放与触点》，指定物件交手以 P 点为准。R 为带内声音。演出光位看 A10，声像看 A23，机关窗口看 M 和 E 两册。',
        '19:30 两组分走。西线 A、东线 B 同时开始并于 31:30 重合。双线时各持本的场监听同一只母钟。用握手信号等慢组，停表不补速。',
        '标题写明的走法贯穿全本，不能和另外两套混排。场控只在现场确认后发演出请求。等人、启停、撤离都优先于时间表。'])
    heads=['起拍 / 段号','玩家当下所见','演员动作与起点','台词 / 口气','演出光及音效','设备请求 / 场监']
    cols=[40,62,94,71,65,62]
    assert sum(cols)==394
    for j,(ch,chunks)in enumerate(groups):
        for m,seq in enumerate(chunks):
            if m==0:p.c.bookmarkPage('entry'+str(j));p.mark(ch)
            head(p,ch,'RUN','ST12   /   SHOW BOOK     %02d.%02d   /   %02d'%(j+1,m+1,len(chunks)),seq,
                name+'    /    段首读号。P 号见场务接法，线下执行须核对全组到位和独立许可。','全程台本     '+name+'     /     演出基准  70:00')
            bar(p,13,267,cols,heads,3.64)
            top=258
            for num,q in enumerate(seq):
                hh=60 if len(seq)==4 else 76
                x=13;w=cols[0];c=CO[q['track']]
                p.box(x,top-hh,394,hh,SNOW if num%2==0 else WHITE)
                p.box(x,top-hh,1.21,hh,c if not q['cut']else YELLOW)
                p.label(x+3,top-8,q['clock'],5.13,c,'n')
                p.label(x+3,top-15,str(q['duration'])+' s     '+q['id'],3.19,MUTED,'m')
                p.label(x+3,top-23,('同行' if q['track']=='ALL'else q['track']+' 线')+'   '+q['zone']+'  '+NAMES[q['zone']],3.16,c,'b',maxw=35)
                y=p.para(x+3,top-31,q['title'],34,4.42,5.96,INK,'t')
                if q['cut']:p.label(x+3,y-3,'POV     %02d'%q['cut'],3.42,RUST,'n')
                a=['  '.join(v+' '+ROLES[v]for v in q['near']) or'无同行角色']
                fields=[
                    [(q['player'],'c',INK),('身边   '+a[0],'b',STEEL if not q['near']else MUTED),(' '.join(q['props']),'m',MUTED)],
                    [(e['track']+'   '+sl(e['at'])+'   '+e['desc'],'c',CO[e['track']])for e in q['beats']if e['track']in PEOPLE] or [('画面或声场独立推进','c',MUTED)],
                    list(itertools.chain.from_iterable([[(sl(d['at'])+'  '+(d['id']+' '+d['voice'] if d['role']=='VO'else d['voice']),'b',CLAY),('「'+d['text']+'」','t',INK),(d['how'],'c',MUTED)]for d in q['lines']])) or [('无新台词','c',MUTED)],
                    [(lightset(q),'m',STEEL),(q['light'],'c',INK),(music(q),'b',STEEL)]+[(fxline(d),'c',MUTED)for d in q['sounds']],
                    [(device(d),'b',INK)for d in q['devices']]+[(q['guard'],'c',RUST),(handids(q,name),'n',STEEL)]
                ]
                reads+=[q['title'],q['player'],q['light'],q['guard']]+[d['text']for d in q['lines']]+[e['desc']for e in q['beats']if e['track']in PEOPLE]
                for i,(w,series)in enumerate(zip(cols[1:],fields),1):
                    x+=cols[i-1]
                    p.line(x,top-hh+1.6,x,top-1.6,'#CAD6D1',.166)
                    flex(p,x,top-.9,w,hh-1.51,series,2.1,3.69,.86,1.396)
                top-=hh;p.line(13,top,407,top,ASH,.215)
            p.next()
    assert p.n==n
    p.done();prooffile(p,reads)
def actors(name='贯通'):
    body=byrole[name]
    extra='_'+name if name!='贯通'else''
    p=Page(S1/('演员分本'+extra+'.pdf'),'演员分本  /  '+name)
    idx=[];groups=[];n=2
    for j,(role,sub)in enumerate(body.items()):
        chunks=pagesplit(sub,5)
        hits=sum(1 for q in sub for d in q['lines']if d['role']==role)
        idx.append((j,(role+'     '+ROLES[role],'动作段 %03d   口白 %02d'%(len(sub),hits),n)))
        n+=len(chunks)+1;groups.append((role,chunks))
    pagecontents(p,idx,'演员分本    /    '+name+'走位',[
        '左栏是你要听的动静，中间是你的动作和说话，右边给出玩家看到的事。场上没你的时候，按《换装时间预算》在对应暗位准备。',
        'V、N、L、M、U 各由一名演员承担。R01 至 R18 在录音室单独预录。不要在现场替画面补解释。遇到玩家落后，停在本段动作内等，不追着做下一拍。',
        '全书的分秒来自同一只 70 分钟演出钟。P 后数字查《取放与触点》。印发前先核对版本，本册采用'+name+'走位。'])
    readings=[]
    for j,(role,chunks)in enumerate(groups):
        c,title,note=PEOPLE[role]
        p.c.bookmarkPage('entry'+str(j));p.mark(role+' · '+title)
        seq=body[role];garb=[r for r in dressing(name) if r[0]==role]
        p.box(0,0,210,297,c);p.label(17,276,'STATION 12    /    PERFORMER    /    %02d'%int(j+1),3.47,WHITE,'m')
        p.label(16,246,role,18.7,'#F6D29E','g')
        p.label(44,248,title,10.4,WHITE,'t')
        p.label(17,230,note,4.41,PAPER,'s',maxw=176)
        p.image(STUDIO/(role+'.jpg'),17,119,101,101)
        aux={'V':[4,5],'N':[3,28],'L':[19,22],'M':[21,10],'U':[18,23]}[role]
        for a,i in enumerate(aux):
            if role=='U' and a==1:
                p.image(SCENES[16],120,119,73,49.5)
            else:p.image(STUDIO/('Y%02d.jpg'%i),120,119+(1-a)*51.5,73,49.5)
        p.label(17,107,'准备和卸件窗口',4.68,WHITE,'b')
        p.label(193,107,name+'    /    详见同名时间预算',3.25,SNOW,'c','r')
        y=97
        for k,_,a,b,span,t,rest,z,xy,what,fail in garb:
            p.label(17,y,a+' – '+b,3.42,WHITE,'n')
            p.label(53,y,z,3.31,'#E8DAC7','c',maxw=29)
            p.label(83,y,what,3.1,PAPER,'c',maxw=110)
            y-=8.17
        p.line(17,15,193,15,ASH,.18)
        p.label(17,8.1,'十二号站    /    '+name,3.35,PAPER,'b')
        p.label(193,8.1,f'{role}    {p.n:03d}',3.08,WHITE,'n','r')
        p.next()
        for m,seq in enumerate(chunks):
            head(p,role+'   '+title,'ACT','ST12   /   '+role+'   '+str(m+1).zfill(2)+' OF '+str(len(chunks)).zfill(2),seq,'分本  /  '+name+'    各条起点为全场分秒。','演员分本    /    '+name)
            cols=[42,87,55]
            bar(p,13,267,cols,['站位 / 听声','动作、台词和口气','玩家 / 方向'])
            top=258;hh=min(60,239/len(seq))
            for n1,q in enumerate(seq):
                p.box(13,top-hh,184,hh,SNOW if n1%2==0 else WHITE)
                p.box(13,top-hh,1.29,hh,c)
                p.label(16.65,top-7.8,q['clock'],4.84,c,'n')
                p.label(16.65,top-14.4,q['id']+'  /  '+q['zone'],3.19,MUTED,'m')
                p.label(16.65,top-21.8,q['title'],3.69,INK,'t',maxw=35)
                p.label(16.65,top-28.7,('同行'if role in q['near']else '隔景或后台')+('  '+q['track'] if q['track']!='ALL'else''),3.18,STEEL,'b')
                p.para(16.65,top-35.5,'  '.join(sl(d['at'])+' '+d['name'] for d in q['sounds'][:2]),37,3.03,4.37,MUTED)
                markings=[(e['at'],sl(e['at'])+'   '+e['desc'],'c',INK) for e in q['beats']if e['track']==role]
                for d in q['lines']:
                    if d['role']==role:
                        markings.append((d['at'],sl(d['at'])+'   「'+d['text']+'」','t',CLAY))
                        markings.append((d['at'],d['how'],'c',STEEL))
                        readings.append(d['text'])
                markings.sort(key=lambda t:t[0])
                cues=[(a,b,c0)for _,a,b,c0 in markings]+[(handids(q,name,role),'m',STEEL)]
                if len(cues)==1 and cues[0][0]=='':cues=[('听候','c',INK)]
                flex(p,55,top-.46,87,hh-1.08,cues,2.1,3.71,1.06,1.385)
                flex(p,142,top-.46,55,hh-1.08,[(q['player'],'c',INK),(q['light'],'c',MUTED)],2.11,3.4,1.36,1.4)
                p.line(13,top-hh,197,top-hh,ASH,.17)
                top-=hh
            p.next()
    p.done();prooffile(p,readings)
