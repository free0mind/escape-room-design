"""Editorial assembly for the 180-second film. All picture comes from the original scene.
Read the two untouched commercial PNGs as poster inputs at the final ffmpeg mux.
Run with: boards | draft | cut | verify. Boards use stills to preflight titles and timing.
"""
from pathlib import Path
import math,subprocess as sp,sys,os,functools,shutil,json,csv
from math import sin,cos,pi,hypot,radians
import cv2 as cv,numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from plan import BUILD,BASE,DEPT,rooms,doors,windows,props,X,walls
from video import subs,encode,check,stamp
from shots import items
from motion import profile
W,H=1920,1080
cv.setNumThreads(2)
OUT=DEPT['09'];tmp=BUILD/'edit';tmp.mkdir(exist_ok=True,parents=True)
film=OUT/'十二号站_主题介绍.mp4';srt=film.with_suffix('.srt')
portraits=DEPT['04']/'场景图'
data=BASE/'production/design'
cutnames=items()
language=[]
def readtitles():
    for row in (data/'film.txt').read_text().splitlines():
        if not row or row.startswith('#'):continue
        a,z,t=row.split('|')
        language.append((float(a),float(z),t))
    subs(srt,language)
readtitles()
chapters=[(0,'咸海东岸'),(7,'两张主视觉'),(15,'两盘录像'),(23,'Blender 总装'),(33,'六室明场'),(57,'同一时刻的两条路'),(64,'五位演员与七个形象'),(71,'遗留物'),(77,'两套体感'),(84,'并行调度')]+[(90+i*10,'玩家视角 '+m['tag']+'　'+m['title']) for i,m in enumerate(cutnames)]+[(170,'沙暴里，有人听见了雨')]
def chapterfile():
    info=';FFMETADATA1\n'
    for (a,title),z in zip(chapters,[c[0] for c in chapters[1:]]+[180]):
        info+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={a*1000}\nEND={z*1000}\ntitle={title}\n'
    f=tmp/'chapters.ffmeta';f.write_text(info);return f
def rgb(k):return tuple(bytes.fromhex(k)[::-1])
INK=rgb('071010');CHAR=rgb('102021');DIM=rgb('324343');RED=rgb('eb5838');TEA=rgb('83c1b4');ASK=rgb('b5c4ba');SALT=rgb('eee7d7');FOG=rgb('8b9e98');GRAY=rgb('536a67')
def ramp(x):return min(1,max(0,x))
def soft(x):
    f=ramp(x);return f*f*(3-2*f)
def lerp(a,b,t):return a+(b-a)*t
def pulse(t,a,b,fade=.19):return min(soft((t-a)/fade),soft((b-t)/fade))
def point(x,y):return (int(round(x)),int(round(y)))
@functools.lru_cache(64)
def font(sz,style='cn'):
    opts={'cn':('STHeiti Medium',1),'thin':('STHeiti Light',1),'code':('Menlo',0),'bold':('Menlo',1),'fl':('HelveticaNeue',4),'head':('HelveticaNeue',9),'sans':('HelveticaNeue',1)}
    nm,sub=opts[style]
    return ImageFont.truetype('/System/Library/Fonts/'+nm+'.ttc',sz,index=sub)
def colorblend(im,c,mask):
    if mask.ndim==2:mask=mask[:,:,None]
    im[:]=np.clip((np.array(c,dtype=np.float32)-im)*mask+im,0,255).astype(np.uint8)
def patch(im,layer,x,y,k=1):
    x,y=int(x),int(y);h,w=layer.shape[:2]
    x0=max(0,x);x1=min(im.shape[1],x+w)
    y0=max(0,y);y1=min(im.shape[0],y+h)
    if x1<=x0 or y1<=y0:return
    part=im[y0:y1,x0:x1];sub=layer[y0-y:y1-y,x0-x:x1-x]
    if sub.shape[2]==4:
        alpha=sub[:,:,3:4].astype(np.float32)*(k/255)
        part[:]=part+(sub[:,:,:3].astype(np.float32)-part)*alpha
    elif k>=.999:part[:]=sub
    else:cv.addWeighted(part,1-k,sub,k,0,dst=part)
def bar(a,x,y,w,h,c=TEA):cv.rectangle(a,point(x,y),point(x+w-1,y+h-1),c,-1)
def inkline(a,x,y,x2,y2,c=TEA,w=2):cv.line(a,point(x,y),point(x2,y2),c,w,cv.LINE_AA)
def dot(a,x,y,r,c,w=-1):cv.circle(a,point(x,y),max(1,int(round(r))),c,w,cv.LINE_AA)
def rect(a,x,y,w,h,col,wt=2):cv.rectangle(a,point(x,y),point(x+w,y+h),col,wt,cv.LINE_AA)
def poly(a,pts,c,w=2,loop=False):cv.polylines(a,[np.rint(np.asarray(pts)).astype(np.int32)],loop,c,w,cv.LINE_AA)
@functools.lru_cache(768)
def lettering(content,sz,col,style,trk):
    ft=font(sz,style);dim=ft.getbbox(content)
    w=round(ft.getlength(content)+(len(content)-1)*trk+12);h=round(max(sz*1.6,dim[3]-dim[1]+16))
    z=Image.new('L',(w,h));d=ImageDraw.Draw(z)
    if trk==0:d.text((5,5),content,fill=255,font=ft,anchor='lt')
    else:
        u=4
        for a in content:
            d.text((u,sz*1.12),a,fill=255,font=ft,anchor='ls')
            u+=ft.getlength(a)+trk
    box=z.getbbox()
    if box:z=z.crop(box)
    arr=np.empty((*np.array(z).shape,4),np.uint8);arr[:,:,:3]=col;arr[:,:,3]=np.array(z)
    return arr
def word(im,x,y,s,sz=34,c=SALT,style='cn',align='l',k=1,trk=0):
    if k<=0:return 0
    tile=lettering(str(s),sz,c,style,trk);h,w=tile.shape[:2]
    if align=='r':x-=w
    if align=='c':x-=w/2
    patch(im,tile,round(x),round(y-h/2),k);return w
def tag(im,x,y,s,w=29,c=TEA,k=1,align='l'):word(im,x,y,s,w,c,'bold',align,k,2)
def load(f):
    m=cv.imread(str(f))
    if m is None:raise RuntimeError(f)
    return m
@functools.lru_cache(36)
def pic(f,w=1920,h=1080):
    m=load(f);return cv.resize(m,(w,h),interpolation=cv.INTER_AREA if m.shape[1]>w else cv.INTER_CUBIC)
def crop(im,w,h,v=1.,u=.5,z=.5):
    hh,ww=im.shape[:2];scale=max(w/ww,h/hh)*v
    m=np.float32([[scale,0,w/2-u*ww*scale],[0,scale,h/2-z*hh*scale]])
    return cv.warpAffine(im,m,(w,h),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def darken(im,y,h,power,inv=False):
    pos=np.linspace(0,1,h,dtype=np.float32)
    if inv:pos=pos[::-1]
    weights=1-(pos**1.6)*power
    im[y:y+h]=np.clip(im[y:y+h]*weights[:,None,None],0,255).astype('uint8')
@functools.lru_cache(2)
def graphic():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);z=(1-((x-W*.33)/1450)**2-((y-H*.39)/960)**2)
    field=np.clip(z*.97,0,1)[:,:,None]*np.array([21,21,13])+np.array([10,12,6])
    noise=np.random.default_rng(120518).normal(0,1.3,(H,W,1))
    m=np.clip(field+noise,0,255).astype(np.uint8)
    for u in range(95,W-50,72):
        for v in range(43,H,72):m[v:v+2,u:u+2]=rgb('283633')
    return m
def header(im,t,code,title,info):
    bar(im,94,68,11,45,RED);word(im,128,91,title,45,SALT,'cn')
    tag(im,1821,90,code,27,TEA,align='r')
    word(im,1820,134,info,24,FOG,'thin','r')
    inkline(im,94,158,1825,158,GRAY,1)
def badge(im,x,y,n,content,c=TEA,k=1):
    if k<.001:return
    word(im,x,y,n,27,c,'bold',k=k,trk=2)
    word(im,x,y+54,content,43,SALT,'cn',k=k)
def legend(im,credit,text,dim=False):
    darken(im,0,247,.957,True)
    bar(im,90,68,46,4,RED if not dim else rgb('99402c'))
    word(im,156,72,credit,27,TEA if not dim else FOG,'bold',trk=2)
    word(im,1823,72,text,32,SALT if not dim else ASK,'cn','r')
@functools.lru_cache(64)
def subtitle(content,sz,col):
    letters=lettering(content,sz,col,'cn',1)
    h,w=letters.shape[:2]
    out=np.zeros((h+60,w+60,4),np.uint8)
    out[30:h+30,30:w+30,3]=letters[:,:,3]
    a=cv.dilate(out[:,:,3],cv.getStructuringElement(cv.MORPH_ELLIPSE,(9,9)))
    core=cv.GaussianBlur(a,(5,5),1.42)
    wrap=cv.GaussianBlur(cv.dilate(a,np.ones((9,9),'uint8')),(41,41),9.)
    out[:,:,3]=np.maximum(core*.87,wrap*.71).astype('uint8')
    return out
def foot(im,t):
    dark=t>=90 and t<170
    # The caption occupies the bottom safe area, leaving the aperture clear.
    active=next(((a,z,text) for a,z,text in language if a<=t<=z),None)
    if active:
        a,z,text=active;k=pulse(t,a,z,.115)
        col=rgb('d0caba') if dark else SALT
        sz=46 if dark else 48
        tile=lettering(text,sz,col,'cn',1)
        if tile.shape[1]>1650:raise ValueError(text)
        if not (7<=t<23 or 57<=t<64 or 77<=t<90):darken(im,864,216,k*(.67 if dark else .86))
        shade=subtitle(text,sz,col);h,w=shade.shape[:2]
        patch(im,shade,round(960-w/2),round(982-h/2),k*.96)
        word(im,960,981,text,sz,col,'cn','c',k,1)
@functools.lru_cache(4)
def logo(w):
    # Custom dry-transfer lettering in Chinese with registration cuts.
    ft=font(282,'cn')
    x=Image.new('L',(1290,371));d=ImageDraw.Draw(x)
    for i,char in enumerate('十二号站'):
        d.text((42+308*i,32),char,font=ft,fill=255,stroke_width=9,anchor='lt')
    x=x.crop(x.getbbox());v=np.array(x)
    hh,ww=v.shape
    for j in range(4):
        center=round(ww*(j+.5)/4)
        v[round(hh*.64):round(hh*.64)+5,center-140:center+140]=0
    for x in [ww*.209,ww*.304,ww*.652,ww*.829]:
        cv.line(v,point(x,0),point(x-hh*.093,hh),(0,),4)
    rough=np.random.default_rng(317)
    dry=rough.normal(0,.071,(hh,ww)).astype(np.float32)
    pat=cv.resize(rough.normal(0,.062,(25,79)).astype(np.float32),(ww,hh),interpolation=cv.INTER_CUBIC)
    dry+=pat
    dry[dry<-.23]*=2.8
    raw=np.empty((hh,ww,4),np.uint8)
    raw[:,:,:3]=SALT;raw[:,:,3]=np.clip(v*(1+dry),0,255).astype('uint8')
    return cv.resize(raw,(w,round(w*hh/ww)),interpolation=cv.INTER_AREA)
def logotype(im,t,x,y,w,tail=False):
    z=logo(w)
    a=soft((t-(176.14 if tail else 3.08))/.52)
    if a<=0:return
    offset=round((1-a)*19);patch(im,z,x,y+offset,a)
    cue=round(154*a*(w/766));liney=y+z.shape[0]+round(58*w/766)
    inkline(im,x,liney,x+cue,liney,RED,3)
    inkline(im,x+w-cue,liney,x+w,liney,RED,3)
    word(im,x+w*.5,liney,'СТАНЦИЯ 12',round(37*w/766),SALT,'sans','c',a,round(12*w/766))
def insert(i,strict):
    f=BUILD/'inserts'/('%04d.jpg'%i)
    if strict or f.exists():return load(f)
    q=[103,168] if i<169 else [169,269,312] if i<313 else [313,390,406,463,533,549]
    j=min(q,key=lambda x:abs(i-x))
    d='ins3' if j in (103,168) else 'ins2' if j<313 or j==549 else 'inscheck'
    if j==103:j=139
    return pic(BUILD/d/('%04d.jpg'%j)).copy()
def master(i,strict):
    f=BUILD/'film'/('%04d.jpg'%i)
    if strict or f.exists():return load(f)
    if i<=1920:name='POV%02d_暗场'%((i-1)//240+1)
    elif i<=2160:name=['00_西南轴测','00_鸟瞰','00_东南轴测'][(i-1921)//80]
    else:name=['R1_接风站','R2_下行罐笼','R3_调度室','R4_隔离病房','R5_回升舱','R6_北闸站'][(i-2161)//96]
    return pic(portraits/(name+'.jpg')).copy()
def poster(t):
    # The native artwork is composited at export by ffmpeg. This frame is the surrounding editorial slate.
    m=graphic().copy()
    for i,x in enumerate([368,1000]):
        for z in (0,552):
            for r in (0,828):
                dx=-1 if z==0 else 1;dy=-1 if r==0 else 1
                inkline(m,x+z+8*dx,88+r,x+z+24*dx,88+r,GRAY,2)
                inkline(m,x+z,88+r+8*dy,x+z,88+r+24*dy,GRAY,2)
    for j,area in enumerate([95,1635]):
        a=soft((t-7.03-j*.18)/.49)
        word(m,area,275,'AB'[j],151,RED,'head',k=a)
        word(m,area,427,['铝罐','换天气'][j],52,SALT,k=a)
        tag(m,area,486,['M1 / 12-08','L / 02'][j],22,TEA,k=a)
        inkline(m,area,554,area+round(178*a),554,GRAY,2)
        word(m,area,618,['异变者','姐妹'][j],33,ASK,'thin',k=a)
        word(m,area,674,['防护服','搪瓷盆'][j],33,ASK,'thin',k=a)
        word(m,area,730,['铝制头盔','两慢三快'][j],33,ASK,'thin',k=a)
    word(m,95,95,'主视觉',30,FOG)
    tag(m,1822,95,'ST   /   12',24,FOG,align='r')
    return m
sources={}
def tapeview(name,i):
    if name not in sources:
        file=next((DEPT['06']/'放映带').glob(name+'*.mp4'))
        cap=cv.VideoCapture(str(file),cv.CAP_FFMPEG)
        if not cap.isOpened():raise RuntimeError(file)
        sources[name]=(cap,-1)
    cap,idx=sources[name]
    if i!=idx+1:cap.set(cv.CAP_PROP_POS_FRAMES,i)
    ok,raw=cap.read()
    if not ok:raise ValueError((name,i))
    sources[name]=(cap,i)
    return cv.resize(raw,(808,606),interpolation=cv.INTER_CUBIC)
def archive(t):
    m=graphic().copy();header(m,t,'02   /   REC','两段影像，相隔十年','实景放映素材选段    ·    4∶3')
    for i,(code,origin,x,place,date) in enumerate([('P22',90,104,'病区旧带','16·04·1990'),('P14',39,1008,'昨夜试线','17·04·2000')]):
        img=tapeview(code,round((origin+t-15)*24));v=soft((t-(15+4*i))/.28)
        patch(m,img,x,227,.51+.49*(v if i else 1-soft((t-19)/.34)))
        tag(m,x,868,code,27,TEA)
        word(m,x+105,868,place,33,SALT)
        tag(m,x+807,867,date,27,ASK,align='r')
        u=ramp((t-15-4*i)/4)
        bar(m,x,209,808,5,GRAY)
        if u:bar(m,x,209,round(808*u),5,RED)
    return m
def routeplot(t):
    m=graphic().copy();header(m,t,'04   /   PLAN','两队，同时走','23′00″   —   35′30″')
    x0=95;y0=895;k=69.6
    def xy(x,y):return x0+x*k,y0-y*k
    def seg(x,y,u,v,col,wt):inkline(m,*xy(x,y),*xy(u,v),col,wt)
    for k0,(nm,x,y,u,v) in rooms.items():
        tx,ty=xy(x,v)
        bar(m,tx,ty,(u-x)*k,(v-y)*k,rgb('162d30') if k0!='K' else rgb('172426'))
        if k0!='K':
            word(m,tx+24,ty+47,k0,26,TEA,'bold')
            word(m,tx+86,ty+47,nm,32,SALT,'cn')
    for wall,x,y,u,v,h in walls:seg(x,y,u,v,ASK,int(h*k))
    for ky,(x,y,w,_) in windows.items():seg(x-w/2,y,x+w/2,y,GRAY,5)
    for name,d in props.items():
        if d['z']>.15:continue
        x,y=xy(d['x'],d['y']);w=d['dx']*k;h=d['dy']*k
        if d['kind'] in ('roll','lift','fixed'):
            rect(m,x-w/2,y-h/2,w,h,GRAY)
            if d['kind']!='fixed':
                for k1 in (-1,1):inkline(m,x+w*k1/6,y-h/2,x+w*k1/6,y+h/2,GRAY,2)
        elif name.startswith('G'):bar(m,x-w/2,y-h/2,w,h,GRAY)
    both=[(.81,0),(1,1.73),(2,2.08),(4.75,2.65),(9.3,2.65),(12.21,2.13)]
    A=[both[-1],(11.62,1.88),(13.49,1.88),(14.06,2.46),(14.06,5),(5.64,5),(5.64,6.46),(7.23,7.38)]
    B=[both[-1],(13.99,2.52),(14.06,6.87),(13.5,7.49),(12.07,7.39),(10.21,7.39),(7.23,7.38)]
    out=[A[-1],(4.80,7.39),(1.77,7.39),(.84,8.52),(0,8.52)]
    def stroke(path,hue,u,dash=False):
        if u<=0:return
        lens=[math.dist(q,p) for q,p in zip(path,path[1:])];remain=sum(lens)*min(1,u)
        X,Y=xy(*path[0])
        for l,q,p in zip(lens,path,path[1:]):
            if remain<=.001:break
            ratio=min(1,remain/l)
            ux,uy=xy(lerp(q[0],p[0],ratio),lerp(q[1],p[1],ratio))
            inkline(m,X,Y,ux,uy,INK,11);inkline(m,X,Y,ux,uy,hue,6)
            X,Y=ux,uy;remain-=l
        if u<1:
            dot(m,X,Y,14,hue);dot(m,X,Y,6,INK)
    u=t-57
    stroke(both,SALT,u/1.41)
    # Sharing the same threshold at different times is part of the actual blocking.
    stroke(B,RED,(u-1.42)/1.74*.38 if u<3.16 else .38+.62*(u-3.16)/2.27)
    stroke(A,TEA,(u-2.45)/3.09)
    stroke(out,SALT,(u-5.55)/1.14)
    for x,y in [A[0],A[-1]]:
        dot(m,*xy(x,y),15,SALT,3);dot(m,*xy(x,y),4,SALT)
    for j,(letter,leader,desc,c) in enumerate([('A','警察 · 调度室','看到铝罐，找到监控。',TEA),('B','姐姐 · 隔离病房','看见旧带，听到回声。',RED)]):
        y=264+j*238
        word(m,1227,y,letter,110,c,'head')
        word(m,1333,y-7,leader,39,SALT)
        word(m,1333,y+62,desc,31,ASK,'thin')
        inkline(m,1231,y+126,1822,y+126,GRAY,1)
    tag(m,1231,730,'35:30     R5',32,SALT)
    word(m,1231,824,'两边知道的事，由演员接上。',35,ASK)
    return m
def actors(t):
    m=graphic().copy()
    header(m,t,'05   /   CAST','五人到场，七个形象','基础骨骼与形体比例')
    p=pic(BUILD/'studio/cast.jpg',1920,1080)
    z=p[159:842,38:1882].copy()
    darken(z,0,103,1,True);darken(z,z.shape[0]-42,42,.81)
    patch(m,z,38,163,1)
    v=soft((t-67.2)/.59)
    for i,(x,nm) in enumerate(zip((-.00-3.35,-2.38,-1.34,-.407,.81,2.13,3.38),['警察','维克托','阿妮娅','莉达 · 旧带','莉达','伏行体','铝罐'])):
        u=960+x*1920/8.40
        word(m,u,879,nm,34,RED if i>=5 and v>.4 else SALT,'cn','c')
        if i==5 and v>0:
            x1=960+3.38*1920/8.4
            inkline(m,u,919,u+(x1-u)*v,919,RED,3)
            dot(m,u,919,5,RED);dot(m,u+(x1-u)*v,919,5,RED)
    return m
def studytime(t):
    m=graphic().copy();header(m,t,'06   /   MOTION','同样七席，两种井道','每组三联席独立审核    ·    概念位移')
    r=t-77
    # Both strips run ten local seconds, compressed only on this explanation plate.
    vals=profile((t-77)*10/7)
    for i,(k,n,c,desc) in enumerate([('T1','纵轴慢摆',TEA,'座组绕纵向中轴摆动'),('T2','垂直升沉',RED,'顶柱带动整座托架')]):
        cx=511+i*902
        tag(m,cx-402,232,k,36,c)
        word(m,cx-318,232,n,42,SALT)
        word(m,cx+402,232,desc,29,ASK,'thin','r')
        # Clean original orthographic seating symbols drawn at constant scale.
        xp=cx;zp=762;sc=.319
        def cp(x,z,mobile=True):
            if mobile and i==0:
                theta=radians(vals[1])
                x,z=cos(theta)*x+sin(theta)*(z-237),237-sin(theta)*x+cos(theta)*(z-237)
            if mobile and i==1:z+=vals[5]
            return (xp+sc*x,zp-z*sc)
        def frame(cx,cz,w,h,fg,border,move=True):
            a=[cp(cx+(j-.5)*w,cz+(k-.5)*h,move) for j,k in [(0,0),(1,0),(1,1),(0,1)]]
            cv.fillConvexPoly(m,np.int32(np.rint(a)),fg,cv.LINE_AA)
            poly(m,a,border,2,True)
        for idx in (-1,0,1):
            px=idx*523
            frame(px,822,442,859,rgb('142c2e'),ASK)
            frame(px,1081,297,181,rgb('23393a'),GRAY)
            for j in range(3):inkline(m,*cp(px-160,739+j*72),*cp(px+160,739+j*72),GRAY,2)
            frame(px,432,453,148,CHAR,ASK)
            for j in (-1,1):frame(px+j*227,573,42,254,GRAY,ASK)
            word(m,*cp(px,1081),str(idx+2),22,ASK,'bold','c')
        frame(0,313,1578,66,c,c)
        frame(0,52,1568,104,CHAR,GRAY,False)
        if not i:
            for j in (-1,1):
                x,z=cp(j*490,104,False);qx,qz=cp(j*490,277)
                inkline(m,x,z,qx,qz,FOG,12);dot(m,qx,qz,6,c)
            dot(m,*cp(0,237,False),18,INK)
            dot(m,*cp(0,237,False),17,c,3);dot(m,*cp(0,237,False),5,c)
        else:
            for j in (-1,0,1):
                x,z=cp(j*590,104,False);u,v=cp(j*590,276)
                inkline(m,x,z,u,v,c if j==0 else FOG,28 if j==0 else 12)
                frame(j*590,142,145 if j else 194,96,CHAR,ASK,False)
        inkline(m,cx-348,zp,cx+348,zp,GRAY,2)
        para=['±1.6°','+54 mm'][i]
        word(m,cx-401,434,para,41,c,'fl')
        word(m,cx-401,485,['摆角','升程'][i],26,ASK,'cn')
        points=[]
        for f in range(201):
            y=profile(f/20)
            points.append((cx-383+766*f/200,856-y[1]*26 if i==0 else 888-y[5]*1.34))
        poly(m,points,GRAY,3)
        seg=points[:max(1,int(200*vals[0]/10)+1)]
        poly(m,seg,c,4);dot(m,*seg[-1],8,c)
    inkline(m,960,212,960,888,GRAY,1)
    return m
def cueslate(t):
    m=graphic().copy();header(m,t,'07   /   CALL','同一声雷，两间屋子','29′30″ 起    ·    对讲片段加速示意')
    elapsed=min(23.999,max(0,(t-84)*4.42))
    for i,(room,nm,col,events) in enumerate([
        ('R3','调度室',TEA,[(0,'接入病房声'),(6,'雷压进话筒'),(14,'敲的是你们吗？'),(21,'听见回应')]),
        ('R4','隔离病房',RED,[(0,'贴近玻璃'),(5,'莉达补雷'),(9,'她每次都等我凑近。'),(21,'那一下不是我。')])]):
        y=387+i*240
        word(m,94,y-5,chr(65+i),102,col,'head')
        tag(m,199,y-29,room,26,col)
        word(m,199,y+30,nm,35,SALT)
        inkline(m,420,y,1811,y,GRAY,2)
        for j,(tm,p) in enumerate(events):
            x=420+tm*56.55
            tm1=events[j+1][0] if j<3 else 24.6
            done=tm<=elapsed
            v=1 if done else .41
            dot(m,x,y,10,INK);dot(m,x,y,8,col if done else GRAY,2)
            word(m,x,y-56,('29:%02d'%(30+tm)),26,col,'bold','c',v)
            word(m,x+(36 if i and tm==9 else 0),y+57,p,32,SALT,'cn','c',v)
            if tm<=elapsed<tm1:
                dot(m,x,y,6,col);dot(m,x,y,20,col,2)
        inkline(m,420,y,420+56.55*elapsed,y,col,3)
    tick=round(elapsed*56.55+420)
    inkline(m,tick,274,tick,724,SALT,2)
    bar(m,tick-5,269,11,14,SALT)
    for j,n in enumerate(['动作','台词','拟音','音乐','灯光','机关请求','现场许可']):
        x=100+j*248;bar(m,x,807,7,35,RED if j>4 else TEA)
        word(m,x+32,825,n,32,ASK)
    return m
def picture(f,strict):
    t=f/24
    if f<7*24:
        m=insert(1+f,strict)
        v=pulse(t,0,7,.43)
        if v<1:m=cv.convertScaleAbs(m,alpha=v)
        if t<3.49:
            k=pulse(t,.22,3.43,.32)
            tag(m,105,365,'18 · 04 · 2000',30,TEA,k)
            word(m,104,457,'咸海东岸',79,SALT,'cn',k=k,trk=9)
            word(m,105,564,'АРАЛЬСКОЕ МОРЕ',31,FOG,'sans',k=k,trk=9)
        if t>=3.08:
            logotype(m,t,92,380,778)
            word(m,96,301,'沉浸式电影密室',32,TEA,'cn',k=soft((t-3.14)/.64),trk=12)
    elif t<15:m=poster(t)
    elif t<23:m=archive(t)
    elif t<33:
        m=master(1921+f-23*24,strict)
        legend(m,'03   /   BLENDER     +     15 × 10 m','总装剖视     ·     150 m²')
        if t>27.70:
            word(m,96,130,'K   /   检修廊     1 460 mm',29,SALT,'thin',k=pulse(t,27.72,32.68))
    elif t<57:
        j=(f-33*24)//96
        m=master(2161+f-33*24,strict)
        legend(m,'R'+str(j+1)+'   /   SURVEY     +     0'+str(j+1)+'   OF   06',rooms['R'+str(j+1)][0]+'     ·     明场审图')
    elif t<64:m=routeplot(t)
    elif t<71:m=actors(t)
    elif t<77:
        m=insert(169+f-71*24,strict)
        legend(m,'H2   /   H4   /   P21   /   P24','物证     ·     独立道具')
    elif t<84:m=studytime(t)
    elif t<90:
        m=cueslate(t)
        v=1-soft((t-89.29)/.67)
        if v<1:m=cv.convertScaleAbs(m,alpha=v)
    elif t<170:
        i=(f-90*24)//240
        note=cutnames[i]
        m=master(f-90*24+1,strict)
        txt='玩家视角    /    '+note['title']
        met=note['time']+('  +  65:20' if i==7 else '')
        if i==7:txt+='    ·    时间压缩'
        legend(m,'POV   '+note['tag']+'    /    '+note['room']+'    +    '+met,txt,True)
    else:
        m=insert(313+f-170*24,strict)
        if t>176:
            logotype(m,t,106,380,644,True)
            k=soft((t-176.33)/.58)
            word(m,108,292,'70 MIN    /    4–7 人    /    五名现场演员',31,TEA,'cn',k=k,trk=2)
            word(m,109,751,'原创概念预演   ·   场地与设备待现场验证',27,ASK,'thin',k=k,trk=1)
    foot(m,t)
    if t>=179.34:m=cv.convertScaleAbs(m,alpha=1-soft((t-179.34)/.617))
    if m.shape!=(1080,1920,3):raise ValueError((f,m.shape))
    return m
A=DEPT['07']/'A_铝罐.png';B=DEPT['07']/'B_换天气.png'
def posters(i0,en,shrink=False):
    return (f'[{i0}:v]scale=552:828:flags=lanczos,setsar=1[a];[{i0+1}:v]scale=552:828:flags=lanczos,setsar=1[b];'
      +f"[0:v][a]overlay=x=368:y=88:eof_action=repeat:enable='{en}'[p];"
      +f"[p][b]overlay=x=1000:y=88:eof_action=repeat:enable='{en}'"
      +(',scale=960:540:flags=lanczos' if shrink else '')+'[v]')
def saveboard(x):
    f=round(x*24);p=tmp/('%05d.jpg'%f)
    cv.imwrite(str(p),picture(f,False),[cv.IMWRITE_JPEG_QUALITY,94])
    if 7<=x<15:
        q=tmp/'poster-mat.jpg';p.replace(q)
        sp.run(['ffmpeg','-v','error','-y','-i',q,'-i',A,'-i',B,'-filter_complex',posters(1,'1'),'-map','[v]','-frames:v','1','-q:v','1',p],check=True)
def cut(draft=False):
    # Draft uses a sampling of real still frames for editorial sign-off in .build only.
    s=tmp/'draft.mp4' if draft else film
    if not draft:
        for r,n in [('film',2736),('inserts',552)]:
            for i in range(n):
                q=BUILD/r/('%04d.jpg'%(i+1))
                if not q.exists() or q.stat().st_size<4500:raise RuntimeError('missing frame '+str(q))
    extra=['-filter_complex',posters(2,'gte(t,7)*lt(t,15)',draft),'-map','[v]','-map','1:a:0','-map_chapters','4','-metadata','comment=原创实景概念预演 · 含剧透']
    hz=8 if draft else 24
    proc=encode(s,180,['-i',BUILD/'audio/film.wav','-i',A,'-i',B,'-f','ffmetadata','-i',chapterfile()],'',hz=hz,crf=22 if draft else 16,maxrate='3600k',extra=extra,title='十二号站  /  Станция 12',input_pipe=True)
    try:
        for f in range(0,4320,24//hz):
            if f%120==0:print('TC',f//24,flush=True)
            proc.stdin.write(np.ascontiguousarray(picture(f,not draft)).data)
    finally:
        proc.stdin.close();code=proc.wait()
    if code:raise RuntimeError('ffmpeg: '+str(code))
    dim=(960,540) if draft else (1920,1080)
    assert check(s,180,hz,*dim)<99_900_000
    if not draft:verify()
def verify():
    size=check(film,180)
    f=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters',film]))
    assert len(f['chapters'])==len(chapters)
    for chapter,(t,name) in zip(f['chapters'],chapters):
        assert abs(float(chapter['start_time'])-t)<.001 and chapter['tags']['title']==name
    sp.run(['ffmpeg','-v','error','-xerror','-i',film,'-f','null','-'],check=True)
    print('Verified whole film.',size,'bytes,',len(chapters),'chapters,',len(language),'captions.')
def edl():
    with (OUT/'剪辑表.csv').open('w',encoding='utf-8-sig',newline='') as q:
        w=csv.writer(q);w.writerow(['入点秒','出点秒不含','正片入帧从1','正片末帧含','章节','来源','叠加'])
        for (a,name),z in zip(chapters,[x[0] for x in chapters[1:]]+[180]):
            origins={0:'ST12_片头与片尾 1–168',7:'A、B 主视觉 PNG 原幅',15:'P22 自 90 秒，P14 自 39 秒，画面并列节选',23:'ST12 1921–2160',33:'ST12 2161–2736，六室各 96 帧',57:'CAD 轴线动画，路径为示意',64:'角色对照七人同尺图',71:'ST12_片头与片尾 169–312',77:'运动计算，独立曲线在本片加速对照',84:'Q2930 A/B 对讲，加速对照',170:'ST12_片头与片尾 313–552'}
            src=origins.get(a,'ST12 %d–%d'%((a-90)*24+1,(a-80)*24))
            w.writerow([a,z,a*24+1,z*24,name,src,'字幕及原创配乐，90–170 秒叠加预演拟音'])
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'boards'
    edl()
    if mode=='boards':
        times=[float(x) for x in sys.argv[2:]] or [1.3,5,9,16.8,21,25,30,34,39,43,47,51,55,60,63,66,69,72,75,79,81,86,88,92,103,114,123,133,144,152,162,171,174,178]
        for t in times:saveboard(t)
    elif mode=='draft':cut(True)
    elif mode=='cut':cut()
    elif mode=='verify':verify()
    else:raise ValueError(mode)
