"""Document inserts. Source PDFs are reproduced directly. CSV fields are projected for 16:9."""
from graphics import *
import itertools,collections
def subpart(a,box):
    h,w=a.shape[:2]
    l,t,r,b=[round(n*(w if j%2==0 else h))for j,n in enumerate(box)]
    return a[t:b,l:r]
def stroke(im,x1,y,x2,c,v=1,w=3):
    if v>0:bar(im,x1,y,max(1,round((x2-x1)*v)),w,c)
def framepage(im,img,x,y):
    h,w=img.shape[:2]
    bar(im,x+13,y+14,w,h,NOIR)
    patch(im,img,x,y)
    rect(im,x,y,w-1,h-1,FAINT,1)
@lru_cache(3)
def pdfpanel(kind):
    actor=kind=='actor'
    page=still(proof('actor14' if actor else 'director11'))
    im=field(mode=1).copy()
    side=scaled(page,646,872)
    x=88+(650-side.shape[1])//2;y=51
    framepage(im,side,x,y)
    box=(.05,.296,.955,.446) if actor else (.049,.619,.950,.721)
    ex=subpart(page,box)
    top=y+round(box[1]*side.shape[0]);bottom=y+round(box[3]*side.shape[0])
    rect(im,x+17,top,side.shape[1]-34,bottom-top,AMBER,4)
    # A dog-ear points from the quoted row to its blown up reproduction.
    mid=round((top+bottom)*.5)
    bar(im,x+side.shape[1]-16,mid,807-x-side.shape[1]+16,2,AMBER)
    dot(im,806,mid,4.4,AMBER)
    at=841
    chrome(im,at,99,'个人排练' if actor else '导演手册','P   /   14' if actor else 'DIRECTION   /   11',983)
    word(im,at,216,'马拉特   带队警察' if actor else '警察叫了它一声同志',58,LIGHT, trk=2)
    word(im,at,299,'Q3430A     /     K → R5' if actor else 'Q2620A     /     R3',28,MINT,'bold',trk=1)
    piece=scaled(ex,986,284)
    bg=empty(986,284,tuple(int(a)for a in page[-8,-8]))
    # Sample the page itself to keep the magnified line on the same stock.
    bg[:]=list(map(int,ex[-2,-2]))
    patch(bg,piece,(986-piece.shape[1])//2,(284-piece.shape[0])//2)
    patch(im,bg,at,374)
    word(im,at,742,'34:30' if actor else '26:20',47,AMBER,'bold')
    word(im,at+202,742,'核人数，指向 D45 接应另一队' if actor else '先看见鞋，最后才到铝筒。',41,LIGHT)
    word(im,at,854,'ST12_演员分本.pdf' if actor else 'ST12_导演手册.pdf',25,MUTED)
    word(im,1824,854,'14 / 74' if actor else '11 / 24',24,MUTED,'code','r')
    return im
def headline(im,title,src,code):
    chrome(im,89,73,src,code,1742)
    word(im,91,196,title,61,LIGHT,trk=1)
def paper_table(im,rows,widths,chosen,x=727,y=539,h=79,fontsize=27):
    y0=y
    coords=np.cumsum([x]+widths);w=sum(widths)
    for i,row in enumerate(rows):
        high=i==chosen
        hh=59 if i==0 else h
        bg=rgb('275250') if i==0 else rgb('ffe0c4') if high else PAPER if i%2 else rgb('edece1')
        fg=LIGHT if i==0 else rgb('95320f') if high else DARK
        bar(im,x,y,w,hh,bg)
        if high:bar(im,x,y,6,hh,rgb('ed5a2a'))
        for j,(col,ww) in enumerate(zip(row,widths)):
            s=str(col)
            style='cn' if i==0 or not s.isascii() else ('bold' if high else 'code')
            sz=fit(s,ww-35,23 if i==0 else fontsize,style)
            word(im,coords[j]+19,y+hh/2,s,sz,fg,style)
        y+=hh
    for xx in coords[1:-1]:bar(im,xx,y0+59,1,y-y0-59,rgb('c4caba'))
def cvpic(im,p,x=91,y=296,w=578,h=578,corner=''):
    a=still(p)
    patch(im,crop(a,w,h),x,y)
    if corner:
        lab=32+size(corner,22,'bold')
        bar(im,x+19,y+18,lab,43,NOIR)
        word(im,x+35,y+39,corner,22,LIGHT,'bold')
    rect(im,x,y,w-1,h-1,FAINT,1)
def stills_card(which):
    im=field(mode=1).copy()
    if which=='signal':
        g=next(v for v in data('回执与替代')if v['请求']=='G6')
        sig={v['信号名']:v for v in data('电气信号功能表')}
        headline(im,'北闸的电气信号','电气信号功能表.csv    /    回执与替代.csv','G6   /   SHOW CONTROL')
        scale=scaled(still(proof('mecha04')),828,612)
        framepage(im,scale,91,297)
        word(im,92,915,'M04    北闸双侧伸缩景片',25,MUTED)
        rows=[['信号名','来自','送往']]
        for k in ['REQ_ID','ACK / NAK','DONE']:
            rows.append([sig[k][a]for a in ['信号名','来自','送往']])
        paper_table(im,rows,[222,357,258],2,987,297,82,26)
        word(im,988,673,'未接受请求，设备已确认安全静止',31,MINT)
        word(im,988,769,g['已知处于安全静止时的戏内替代']+'。',55,LIGHT)
        word(im,988,885,'控制原理示意    /    现场方案须经专项复核',25,MUTED)
    elif which=='voice':
        r=data('画外音录制本')
        chosen=[v for v in r if v['录音号'] in ['VO14','VO15','VO16']]
        t=chosen[1]
        headline(im,'画外音录制本','画外音录制本.csv','VO15   /   R4')
        cvpic(im,scene('R4_'),corner='R4')
        word(im,727,314,t['开口']+'     /     '+t['音源'],33,MINT)
        word(im,727,406,'“'+t['原词或人声动作']+'”',49,LIGHT)
        word(im,727,485,t['录音要求'],30,ASK)
        rows=[['录音号','开口','线别','音源','目标秒数']]
        for rr in chosen:
            rows.append([rr[a]for a in ['录音号','开口','线','音源','目标秒']])
        paper_table(im,rows,[204,182,144,331,242],2,y=578)
    elif which=='changes':
        chosen=data('换装时间预算')[:3]
        t=chosen[1]
        headline(im,'换装时间预算','换装时间预算.csv','M   /   COSTUME')
        cvpic(im,PREV/'M1.jpg',corner='M1')
        word(im,727,315,t['出廊']+'  —  '+t['再入廊'],34,MINT,'bold')
        word(im,727,404,'卸盔补水，计划休息 '+str(int(t['计划休息秒'])//60)+' 分钟。',51,LIGHT)
        word(im,727,488,'时间按秒计，换装和行走时长留待现场试排核定。',27,ASK)
        rows=[['出廊','再入廊','卸装','步行','穿装','核验','休息','机动']]
        for rr in chosen:
            rows.append([rr[a]for a in ['出廊','再入廊','卸装秒','外圈步行秒','穿装秒','核验秒','计划休息秒','机动秒']])
        paper_table(im,rows,[164,164,126,126,126,126,139,132],2,y=578)
    elif which=='touch':
        r=data('取放与触点')
        j=next(i for i,v in enumerate(r)if v['起']=='26:16')
        chosen=r[j-1:j+2];t=chosen[1]
        headline(im,'取放与触点','取放与触点.csv','P18   /   R4')
        cvpic(im,PREV/'P18.jpg',corner='P18')
        word(im,727,315,t['起']+'     /     阿妮娅    ·    隔离病房',33,MINT)
        word(im,727,404,t['动作'],47,LIGHT)
        word(im,727,488,t['排练备注'],30,ASK)
        rows=[['起点','角色','目标','X  /  mm','Y  /  mm','标高  /  mm']]
        for rr in chosen:rows.append([rr[a] for a in ['起','角色','目标','触点 X mm','Y mm','标高 mm']])
        paper_table(im,rows,[153,126,124,232,219,249],2,y=578)
    else:raise KeyError(which)
    return im
@lru_cache(6)
def insert(k):
    return pdfpanel(k) if k in ['actor','director'] else stills_card(k)
def sheet(k,j,n):
    m=insert(k).copy()
    h=soft((j+1)/12)
    if k in ('actor','director'):
        stroke(m,842,794,990,AMBER,h)
    else:
        stroke(m,91,257,91+(451 if k=='signal' else 358 if k=='touch' else 395),AMBER,h)
    band(m,n)
    return m


TOP,BOT=145,965
@lru_cache(1)
def parts():
    fs=site()['files']
    assert len(fs)==len({k for k,s in fs})==397
    groups=collections.OrderedDict()
    for k,b in fs:
        assert (SITE/k).stat().st_size==b
        groups.setdefault(str(Path(k).parent),[]).append(k)
    assert len({g.split('/')[0]for g in groups})==9
    return groups
@lru_cache(1)
def longsheet():
    groups=parts();nrow=sum(math.ceil(len(v)/4) for v in groups.values())
    h=40*nrow+68*len(groups)+8
    page=empty(W,h,COAL)
    marker=[];y=0;count=0
    for name,items in groups.items():
        isminor='/' in name
        y+=8
        bar(page,55,y,1808,47,rgb('122527') if isminor else rgb('1b3838'))
        bar(page,55,y,6,47,TEA if isminor else AMBER)
        word(page,78,y+23,name.replace('/','   /   '),25,LIME if isminor else LIGHT,trk=1)
        word(page,1841,y+23,f'{len(items):02} 项',23,MUTED,'cn','r')
        y+=54
        for j in range(0,len(items),4):
            x=58
            for i,k in enumerate(items[j:j+4]):
                count+=1;basename=Path(k).name
                if i:bar(page,x-12,y+6,1,26,rgb('243637'))
                word(page,x+2,y+20,'%03d'%count,18,HUSH,'code')
                # The entire basename and suffix are shown. The folder is the group heading.
                s=fit(basename,383,23,'cn')
                assert s>=17,(basename,s)
                word(page,x+54,y+20,basename,s,BLEND_FILE if basename.endswith('.blend') else FILE)
                marker.append((y+20,k,s))
                x+=455
            y+=40
        y+=6
    assert count==397 and y+8==h
    return page,marker
FILE=rgb('e5e9df')
BLEND_FILE=rgb('b2d5cf')
@lru_cache(1)
def shell():
    im=empty(c=NOIR)
    word(im,61,75,'完整文件目录',49,LIGHT,trk=3)
    word(im,451,76,'首页收录的全部文件',28,MUTED,trk=1)
    word(im,1610,76,'9 个目录',28,LIME,'cn','r')
    bar(im,1646,56,1,39,FAINT)
    word(im,1856,76,'397 项',36,AMBER,'cn','r',trk=2)
    bar(im,54,131,1810,1,FAINT)
    return im
def scrolly(j,h):
    f=1.0
    d=N['inventory']/FPS-2*f
    u=min(d,max(0,j/FPS-f))
    acc=.5
    p=u*u/(2*acc) if u<acc else d-acc-(d-u)**2/(2*acc) if d-u<acc else u-acc/2
    return round((h-(BOT-TOP))*p/(d-acc))
@lru_cache(9)
def tab(active):
    a=empty(1920,81,NOIR)
    for i,name in enumerate(('剧本','时间轴','CAD','Blender','机电','素材','海报','预演','介绍片')):
        on=i+1==active
        x=57+205*i
        word(a,x,35,'%02d'%(i+1),23,AMBER if on else HUSH,'bold')
        word(a,x+45,35,name,26,LIGHT if on else MUTED,trk=1)
    return a
def roll(j):
    page,marker=longsheet()
    m=shell().copy()
    y=scrolly(j,len(page))
    m[TOP:BOT]=page[y:y+BOT-TOP]
    p=y/(len(page)-(BOT-TOP))
    center=min(marker,key=lambda r:abs(r[0]-y-(BOT-TOP)*(.11+.83*p)))
    active=int(center[1][:2])
    m[999:]=tab(active)
    bar(m,56,986,1808,3,FAINT)
    bar(m,56,986,round(1808*(y+BOT-TOP)/len(page)),3,AMBER)
    return m
def inventory_check():
    page,marker=longsheet()
    assert len({k for a,k,b in marker})==len(site()['files'])
    assert {k for a,k,b in marker}=={k for k,s in site()['files']}
    ys=[scrolly(j,len(page)) for j in range(N['inventory'])]
    assert min(np.diff(ys))>=0 and ys[0]==0 and ys[-1]+BOT-TOP==len(page)
    log=[]
    for y,k,px in marker:
        frames=[i for i,s in enumerate(ys) if s+17<=y<=s+BOT-TOP-17]
        assert len(frames)>=24,(k,y,len(frames))
        log.append([k,px,frames[0]+F['inventory'],frames[-1]+F['inventory'],len(frames)])
    (WORK/'review/filelist.json').write_text(json.dumps(log,ensure_ascii=False))
    print('List',page.shape,'| minimum font',min(q[1]for q in log),'px | minimum fully legible',min(q[-1]for q in log),'frames')
if __name__=='__main__':
    for k in ('actor','director','signal','voice','changes','touch'):view(sheet(k,23,F[k]+23),k)
    inventory_check()
    for j in (0,103,252,410,503):view(roll(j),'roll'+str(j))
