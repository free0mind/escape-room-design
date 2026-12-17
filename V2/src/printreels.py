
"""Window projection compositor. 12 fps photographic film, entirely offline.
Static plates cut on shutter and are held as fixed photos. No puppet warps.
Motion sources are genuine camera renders plus analytically drawn projection
shadows, suspended particles, water drops and belt animation.
"""
from reels import *
import numpy as np,cv2 as cv,subprocess as sp,math,json,os
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
cv.setNumThreads(1)
W=960;H=720
PR=D['06']/'凭证/底图';PH=D['06']/'照片'
stills_bycode={'I1':'1978_01','I2':'1978_02','I3':'1978_03','I4':'1978_04','F80':'1980','F83':'1983_合影','F90':'1990','F84':'1983_下一','F85':'1983_摸'}
land={'I2x':(.413,.533,2.79),'I3x':(.523,.317,1.568),'P04x':(.588,.769,1.77),'P05x':(.551,.782,1.67),'F90x':(.338,.317,1.92)}
CHECK='proof'in sys.argv
PROBE=TEMP/'render/proofs';PROBE.mkdir(exist_ok=True,parents=True)
def bound(v,a=0,b=1):return max(a,min(b,v))
def sm(v):x=bound(v);return x*x*(3-2*x)
def low(x,a,b):return sm((x-a)/max(.00001,b-a))
def eu(a,b,t):return a+(b-a)*bound(t)
def void(w=W,h=H,c=(0,0,0)):
    f=np.zeros((h,w,3),np.uint8)
    if c!=(0,0,0):f[:]=c
    return f
def crop(k,x,y,scale):
    h,w=k.shape[:2];wd=min(w,round(w/scale));ht=min(h,round(h/scale))
    left=round(bound(x*w-wd/2,0,w-wd));top=round(bound(y*h-ht/2,0,h-ht))
    return k[top:top+ht,left:left+wd]
def fit(img,w=W,h=H,fill=False,shade=(0,0,0),size=.99):
    a,b=img.shape[:2]
    r=(max if fill else min)(w/b,h/a)*size
    ww,hh=round(b*r),round(a*r)
    mat=cv.resize(img,(ww,hh),interpolation=cv.INTER_AREA if r<.76 else cv.INTER_CUBIC)
    out=void(w,h,shade);cx=(w-ww)//2;cy=(h-hh)//2
    l=max(0,cx);r=max(0,cy);x=max(0,-cx);y=max(0,-cy)
    out[r:r+min(h,hh),l:l+min(w,ww)]=mat[y:y+min(h,hh),x:x+min(w,ww)]
    return out
def blend(a,b,v):return cv.addWeighted(a,1-bound(v),b,bound(v),0.)
def scale(a,g):
    return cv.convertScaleAbs(a,alpha=g)
def mono(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY)
def rgb(a):return cv.cvtColor(a,cv.COLOR_GRAY2BGR)
def blur(a,r):return cv.GaussianBlur(a,(0,0),r)
def add1(a,b):return cv.add(a,rgb(b)if b.ndim==2 else b)
def grey(a,theta=.782):
    return blend(a,rgb(mono(a)),theta)
def shine(a,color,level):
    if a.ndim==3:a=mono(a)
    return cv.merge([scale(a,c*level)for c in color])
def mixpart(a,b,q):
    black=void(a.shape[1],a.shape[0]);return cv.addWeighted(a,1.,b,q,0)
@lru_cache(82)
def still(id,w=W,h=H):
    k=id[:-1]if id in land else id
    if (k.startswith('P') and k[1:].isdigit()):path=PR/(k+'.jpg')
    elif k in stills_bycode:path=next(PH.glob(stills_bycode[k]+'*.png'))
    else:path=next(stills.glob('*_'+k+'_*.jpg'))
    raw=cv.imread(str(path))
    assert raw is not None,path
    if id in land:
        if id.startswith('P'):
            x,y,mag=land[id];raw=crop(raw,x,y,mag)
            return fit(raw,w,h,True,size=1.)
        raw=crop(raw,*land[id])
    return fit(raw,w,h,False,shade=(3,4,5),size=.943 if (k.startswith('P') and k[1:].isdigit())else .985)
@lru_cache(46)
def film(id,frame):
    if CHECK:return still(id)
    path=OUTPUT/id/('%04d.jpg'%frame)
    f=cv.imread(str(path))
    if f is None:raise ValueError(path)
    assert f.shape==(H,W,3),path
    return f
def shot(id,u=None,d=None,progress=None,speed=1):
    n=shots[id]['duration']*fps
    q=bound(progress)if progress is not None else bound(u*speed/d)
    return film(id,round((n-1)*q))
def grab(id,u,t0,t1,p0=0,p1=1):
    return shot(id,progress=eu(p0,p1,low(u,t0,t1)))
@lru_cache(260)
def stamp(text,size,font='Courier New Bold'):
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttf',size)
    x,y,w,h=f.getbbox(text)
    img=Image.new('L',(w-x+10,h-y+10))
    ImageDraw.Draw(img).text((5-x,5-y),text,font=f,fill=255)
    return np.asarray(img)
def tag(a,x,y,text,sz=22,ink=(199,204,203),font='Courier New Bold',outline=False):
    mask=stamp(text,sz,font);h,w=mask.shape
    if x<0:x=a.shape[1]+x-w
    if y<0:y=a.shape[0]+y-h
    assert 0<=x<=a.shape[1]-w and 0<=y<=a.shape[0]-h,(x,y,text,a.shape,mask.shape)
    p=a[y:y+h,x:x+w]
    if outline:
        edge=cv.dilate(mask,np.ones((3,3),np.uint8))
        p[:]=cv.subtract(p,rgb(scale(edge,.66)))
    p[:]=cv.add(cv.multiply(p,rgb(cv.subtract(255,mask)),scale=1/255),cv.merge([scale(mask,i/255)for i in ink]))
    return a
@lru_cache(32)
def fadefield(w,h,center,gain,color):
    y,x=np.indices((h,w),np.float32)
    dist=((x-center[0])/gain[0])**2+((y-center[1])/gain[1])**2
    return shine(np.uint8(np.clip(255*np.exp(-dist),0,255)),color,1)
@lru_cache(48)
def gates(w,h,style):
    y,x=np.indices((h,w),np.float32);x=abs((x-w*.5)/w*2.);y=abs((y-h*.5)/h*2.)
    tube=style in ('影','旧','双')
    factor=1.-(.27 if tube else .143)*(x*x+y*y)-(.33 if tube else .166)*(x*y)**2.
    factor*=np.clip((.991-y)*57,0,1)*np.clip((.99-x)*55,0,1)
    factor*=1-.159*((np.arange(h)%3==0)[:,None] if style in('磁','沙')else .13)
    t=np.uint8(np.clip(255*factor,0,255))
    return cv.merge([t]*3)
def matte(w,h,power=1):
    return gates(w,h,'影')
def linegrid(t,w=W,h=H,force=1):
    d=np.zeros((h,w),np.uint8)
    off=round(5*force*math.sin(t*42)*math.exp(-t*.34))
    for k in range(0,w,28):
        x=k+(off if k%2 else -off)
        cv.line(d,(x,0),(x,h),122,2)
    for k in range(0,h,27):cv.line(d,(0,k+off),(w,k),103,2)
    return d
@lru_cache(16)
def zgrade(tint,contrast,offset):
    return np.clip((np.arange(256,dtype='f')[:,None]*contrast+offset)*np.array(tint)[None,:],0,255).astype('uint8').reshape(256,1,3)
def gate_scan(a,t,id,style,grain=.86):
    h,w=a.shape[:2]
    if not np.any(a):return a
    frame=round(t*fps);r=np.random.default_rng((frame+19)*137)
    # A few gate flecks, two faint edge scratches. Restrained change avoids
    # using full-frame flashes even on the simulator.
    a=a.copy()
    if style in ('磁','家','沙','银'):
        y=round((t*61.16+54)%(h+70))-49
        if 6<y<h-18:
            a[y:y+16]=scale(a[y:y+16],1.031)
            a[y:y+1]=scale(a[y:y+1],1.096)
        if style=='银':
            for j in range(6):
                x=int(r.integers(w));y=int(r.integers(h))
                cv.line(a,(x,y),(x+1,y+int(r.integers(1,5))),(61,60,57) if j%2 else(139,134,126),1)
            if frame%168<31:
                x=int(w*(.12 if (frame//168)%2 else .835)+math.sin(t*5)*2)
                a[2:-3,x:x+1]=scale(a[2:-3,x:x+1],1.41)
        elif frame%171>=168:
            y=int(r.integers(h-11));a[y:y+4]=np.roll(a[y:y+4],int(r.integers(-8,7)),1)
    if style=='银':
        a=grey(a,.917);p=((.971,1,.981),.81,2.)
    elif style=='家':a=grey(a,.387);p=((.846,.971,1.06),.791,3.)
    elif style=='沙':p=((.822,.96,1.),.78,1.)
    elif style=='磁':p=((.972,1.,1.022),.756,1.)
    elif style=='双':p=((1.,.986,.986),.84,1.)
    else:p=((.967,1.,1.01),.86,0.)
    a=cv.LUT(a,zgrade(*p))
    a=cv.multiply(a,gates(w,h,style),scale=(1.+.0082*math.sin(2.4*t)+.003*math.sin(3.71*t))/255)
    return a

def beltrun(t):
    # Projected empty lining, above a real sliding costume rail. A vertical
    # clock line advances from shadow to shadow, stopping on three shutters.
    first=void()
    line=np.zeros((H,W),np.uint8)
    y=518
    for i in range(16):
        x=round((i*121+t*8.5)%1340)-198
        cv.line(line,(x,69),(x,649),17,1)
    cv.line(line,(0,83),(W,83),84,5)
    cv.line(line,(0,94),(W,94),51,1)
    start=110+241*(low(t,11,19)+low(t,29,34)+low(t,42,48))+.6*math.sin(t*3.7)
    for j in range(6):
        x=round(462+j*241-start);y=151+round(3.11*math.sin(j*.87+1.651*t))
        v=122-14*abs(x-462)//140
        pts=np.int32([(x+u,y+a)for u,a in[(-22,1),(-73,32),(-110,311),(-84,314),(-55,160),(-63,382),(62,380),(54,169),(83,304),(104,303),(70,31),(22,1),(15,37),(-15,37)]])
        cv.polylines(line,[pts],True,max(26,v),2,cv.LINE_AA);cv.line(line,(x,y+57),(x,y+367),v//2,2)
        cv.line(line,(x,86),(x,y-18),61,2);cv.ellipse(line,(x,y-12),(9,11),0,0,330,76,2)
        for i in range(5):cv.ellipse(line,(x+10,y+78+i*51),(3,4),0,0,360,v,1)
    cv.line(line,(462,109),(462,612),136,3)
    # Four dark tick marks stop at the coats; the last is still out.
    for j,start in enumerate([7,29,42,65]):
        if t>=start and start!=65:cv.circle(line,(433+21*j,634),4,117,-1)
    # Reprint the actual hanging garments through the rear shadow layer.
    k=min(92,3+round(low(t,7,23)*23+low(t,29,39)*24+low(t,42,53)*18+low(t,59,65)*24))
    orig=cv.imread(str(TEMP/('render/B1/%04d.jpg'%k)))
    assert orig is not None
    roi=orig[114:983,round(516*(1-k/95)):round(516*(1-k/95))+1138]
    shadow=cv.resize(mono(roi),(W,H),interpolation=cv.INTER_AREA)
    shadow=blur(shadow,2.1);grain=blur(line,3.2)
    light=sm((t-7)/9)*(.66+.14*math.sin(.59*t))
    value=cv.addWeighted(cv.addWeighted(line,.73,grain,.62,0),1.-.39*light,shadow,.614*light,0)
    return shine(value,(.886,.978,1),.926)
def tapehead(t,v,flag):
    a=v.copy()
    if flag=='choke':
        if t>2.39:return void()
        for j in range(7):
            p=int(H*(.159+j*.123)-t*87)%H
            a[p:p+6]=np.roll(a[p:p+6],round(26*math.sin(j*4.234+t*3.34)),axis=1)
        a=scale(a,1-low(t,.42,2.22))
    if flag=='rewind':
        for u in range(6):
            y=round((u*180+t*144.541)%H)
            a[y:y+9]=np.roll(a[y:y+9],-12,axis=1)
    return a

@lru_cache(20)
def windbase(i):
    r=np.random.default_rng(1498+83*i)
    return cv.resize(r.integers(0,232,(17+i*6,41+i*17),dtype='uint8'),(W,H),interpolation=cv.INTER_CUBIC)
def sand(t,q,a=None):
    mats=[];theta=.63*math.sin(t*1.05)
    for j,b in enumerate([.061,.174,.243]):
        u=np.roll(windbase(j),(round(6*math.sin(t*1.77+j)),round(W*b*t)),axis=(0,1))
        mats.append(u)
    g=cv.addWeighted(cv.addWeighted(mats[0],.6,mats[1],.4,0),.71,mats[2],.29,0)
    shade=shine(g,(.321,.739,1.27),1.)
    if a is None:a=void()
    back=cv.add(shine(mono(a),(.381,.581,.74),.87),shade)
    out=blend(a,back,q*.78)
    dust=out.copy()
    for j in range(235):
        x=round((42*j+t*(117+61*math.sin(j*72.387)+34*(j%7))+(j%5)*1492)%(W+177))-120
        y=round((71*j+1156+38*math.sin(t*(.591+j%3)+j*2.641)+8.51*t)%(H+25))-10
        b=int((123+j%67)*(.85+.12*q))
        cv.line(dust,(x,y),(x+3+(j%11)*2,y+round(2*math.cos(j*8+t))),(int(b*.59),int(b*.83),b),1,cv.LINE_AA)
    return blend(out,dust,.189+.197*q)
def drops(t,glass):
    a=void()
    a+=fadefield(W,H,(377 if glass else 663,348),(241,412)if glass else(193,482),(.064,.073,.042))
    echo=a.copy()
    ys=589 if glass else 638
    if glass:
        cv.ellipse(a,(363,140),(117,41),0,0,360,(44,57,49),2,cv.LINE_AA)
        cv.ellipse(a,(363,148),(117,38),0,0,360,(24,43,52),1,cv.LINE_AA)
        cv.ellipse(a,(363,522),(101,43),0,0,360,(27,49,42),2,cv.LINE_AA)
        cv.ellipse(a,(363,522),(101,37),0,0,360,(30,49,46),1,cv.LINE_AA)
        cv.line(a,(246,140),(262,526),(49,71,64),2)
        cv.line(a,(480,140),(464,526),(31,46,45),2)
    else:
        for x in [535,736]:
            cv.line(a,(x,0),(x,717),(24,34,35),6);cv.line(a,(x+4,0),(x+6,717),(29,38,42),2)
    for i in range(18 if not glass else 9):
        x0=(276+i*23 if glass else 471+i*18)+math.cos(i*872.12)*6
        y0=116+i*16
        fin=552 if glass else 652;bar=(16.971+5.13*math.cos(i*3.47))
        f=(t+i*3.211+41.123)%bar
        y=int(y0+(fin-y0)*low(f,1.4,bar-1.)+.72*math.sin(2.127*f));x=int(x0+math.sin(y*.071+.41*i)*1.87)
        gl=1 if i%5==0 else .418
        sz=6 if i%5==0 else 2
        col=tuple(int(z*gl*(.88+.125*math.sin(y*.37)))for z in (141,197,173))
        cv.line(echo,(x0.__int__(),y0),(x,y),(22,37,35),1)
        cv.ellipse(a,(x,y),(sz,sz+3),0,14,157,col,1,cv.LINE_AA)
        cv.ellipse(a,(x-1,y-2),(sz,sz+2),0,184,275,col,2,cv.LINE_AA)
        cv.circle(a,(x-1,y-sz+1),1,col,-1)
    cv.line(a,(31,ys),(903,ys),(18,27,23),3)
    return cv.addWeighted(a,1.,blur(echo,4),.665,0.)
def holder(t,c):
    f=void()
    cloud=fadefield(W,H,(456,352),(439,262),(.41,.43,.419))
    if c=='grid':
        grid=linegrid(t)
        return cv.multiply(cloud,rgb(cv.subtract(255,grid)),scale=1/255)
    if c=='vent':
        d=cloud.copy()
        for j in range(12):
            y=91+j*49+round(1.74*math.sin(3.735*t+j))
            cv.line(d,(139,y),(777,y+6),(4,5,6),17)
            cv.line(d,(139,y+10),(777,y+16),(56,63,73),2)
        return blend(d,sand(t,.843),.174+low(t,3,13)*.582)
    return cloud
def projector(t,fx,qid,u,d):
    if fx.startswith('belt'):return beltrun(t)
    if fx in ('leader','white','hold'):
        if fx=='white':return scale(holder(t,fx),1.226*(1-.82*low(u,4.78,d)))
        if fx=='hold':return scale(holder(t,fx),.826*(1-low(u,.545,d)))
        a=scale(holder(t,fx),.149)
        v=int(u*fps)
        if u<5.634:
            tag(a,193,226,'КИНОЛАБОРАТОРИЯ   12',38,(153,161,164))
            cv.line(a,(192,307),(767,307),(137,155,162),2)
            tag(a,193,332,'ОПЫТ   043-Б    /    03',38)
            tag(a,193,413,'18.III.1978',32)
            for i in range(16):cv.rectangle(a,(17,14+i*49),(51,35+i*49),(57,61,65),-1)
        else:
            cv.circle(a,(480,360),204,(93,91,90),2)
            cv.line(a,(209,360),(751,360),(144,143,141),2)
            cv.line(a,(480,91),(480,629),(144,143,141),2)
            tag(a,436,288,str(max(1,round(d-u))),133)
        return a
    if fx in ('BUS','OUT','shutter'):
        track='BUS'if fx=='BUS'else 'OUT'
        p=(u/d if t<131 else .24+u/d*.76)
        if fx=='shutter':p=1.
        a=shot(track,progress=p).copy()
        sandamt=.147+.133*math.sin(t*.463)+.414*low(t,112,145)+.375*low(t,139,169)
        a=sand(t,sandamt,a)
        if fx=='shutter':
            y=round(H*.831*low(u,.12,1.998))
            if y>0:
                a[:y]=scale(a[:y],.173)
                cv.line(a,(0,y),(W,y),(0,0,0),12)
            a=scale(a,1-low(t,168,176))
        if t<126.3:
            tag(a,43,52,'REC',28,(119,129,214),outline=True)
            tag(a,-53,52,'00:00:%02d'%int(t-99.),28,outline=True)
            tag(a,-47,-56,'18.04.2000',27,outline=True)
        return a
    if fx in('grid','vent'):return holder(u,fx)
    if fx in('storm','wind'):
        m=sand(u,.811+.188*math.sin(t*.722))
        if fx=='wind':m=scale(m,.785-.517*low(u,.17,d))
        if qid=='Q0c':
            mask=np.zeros((H,W),np.uint8)
            cv.rectangle(mask,(0,60),(W,224),237,-1)
            m=cv.multiply(m,rgb(blur(mask,26.)),scale=1/255)
        return m
    if fx in('drop','wetrail'):return drops(u,fx=='drop')
    if fx=='line':
        a=void();val=1-low(u,min(d-1.,d*.64),d-.16)
        x=round(124+622*low(u,0,d))
        cv.line(a,(94,492),(813,492),(47,54,53),1)
        cv.rectangle(a,(x,484),(x+2,501),(101,121,113),-1)
        return scale(a,val)
    if fx=='choke':
        return tapehead(u,still('F90') if t<1351 else still('F90x'),fx)
    if fx in('tape','rewind'):
        return tapehead(u,shot('REC',progress=(1.-u/d if fx=='rewind'else .39+.61*bound(u/d))),fx)
    if fx=='chair':
        a=still('F90').copy()
        idx=shot('CAL',progress=.914)
        x=round(383*low(u,.9,4.3))
        if x:
            a[:,W-x:]=blend(a[:,W-x:],idx[:,W-x-313:W-313],.72)
        return a
    if fx=='pair':
        a=void();a[80:640,37:452]=still('I2',415,560);a[80:640,492:907]=still('F80',415,560)
        return a
    if fx in ('palm','print','sleeve'):
        # A moving double shadow, using the photographed rig, not an animator
        # sliding a photograph. The printed trace is from the resting pose.
        if fx=='sleeve':
            # side part of the negative, no faces in the window
            src=grab('PAL',u,.64,d-3.12,.06,1.)[:,108:583]
            v=1-low(u,d-4,d)
        elif fx=='palm':
            src=grab('PAL',u,2.33,d*.743,0,.76)[:,99:667]
            v=1.
        else:
            src=shot('PAL',progress=.84)[:,211:666];v=1-low(u,d*.521,d-.12)
        sp=fit(src,W,H,False)
        b=mono(sp);y=cv.LUT(b,np.uint8(np.clip((np.arange(256)-54)*2.42,0,148)))
        b=blur(y,2.67 if fx!='print'else 4.21)
        if fx=='print':
            trace=np.zeros_like(b)
            cv.ellipse(trace,(512,396),(52,69),-18,0,360,106,-1)
            for x0,y0,yf,dw in [(454,363,329,-34),(482,354,237,-19),(511,343,219,-13),(537,350,233,5),(562,370,279,26)]:
                cv.line(trace,(x0,y0),(x0+dw,yf),141,18)
                cv.ellipse(trace,(x0+dw,yf),(10,14),0,0,360,157,-1)
            trace=cv.multiply(blur(trace,5),windbase(7),scale=1/164)
            b=blend(b,trace,low(u,3.6,8.97))
        x=np.arange(W,dtype='f');curtain=np.tile((252+3*np.cos(x*.027)-26*(1+np.cos(x*.081)))**1.,(H,1)).astype('uint8')
        return shine(cv.multiply(b,curtain,scale=1/255),(.856,.938,1),v)
    if fx=='pillow':
        k=min(239,112+round(111*low(u,.33,d-1.1))) if not CHECK else 215
        a=cv.imread(str(TEMP/('render/B4/%04d.jpg'%k)))
        cut=a[588:985,982:1666]
        return scale(shine(blur(mono(fit(cut,fill=True)),2.1),(.669,.797,.913),.683),1-low(u,d-3.,d))
    if fx=='remat':
        return tapehead(u,shot('MAT',progress=1-low(u,.7,d-1)), 'rewind' if u<5.3 else'')
    if fx in('CRL','CRL2','CRL3'):
        a=shot('CRL',progress=bound(u/d*(.54 if fx=='CRL'else .626)+(.374 if fx=='CRL2'else 0)))
        if fx=='CRL3':a=cv.flip(a,1)
        shape=(.461,.565,1.523)if fx=='CRL2'else (.541,.632,1.187) if fx=='CRL3' else(.5,.53,1.)
        a=fit(crop(a,*shape),fill=True,size=1.)
        a=grey(a,.82)
        return scale(a,1.478 if fx=='CRL2'else 1.072)
    if fx in shots:
        speed=bound(u/(shots[fx]['duration']*1.38))if fx not in('WET','BED','REC')else bound(u/d)
        return shot(fx,progress=speed)
    if fx in land or fx.startswith('P')or fx in stills_bycode:
        return still(fx)
    raise ValueError((qid,t,fx))

def double(t,fx,u,d):
    # Wide single-master timebase, each theatre half can be cropped without
    # shifting the clock. The negative on the other side waits quietly.
    a=void(1280,H)
    if fx=='thread':
        cv.line(a,(639,64),(639,661),(19,22,23),1)
        return a
    if fx in('MAT','SHT','home','again','miss','stop'):
        image=shot(fx,progress=bound(u*.95/d))if fx in ('MAT','SHT')else still({'home':'F83','again':'F84','miss':'F85','stop':'F85'}[fx])
        a[:,160:1120]=image
        if fx=='stop':a=scale(a,1-low(u,.67,d-.13))
        return a
    left=shot('VNT',progress=.042)
    right=shot('RIM',progress=0.)
    lv=.247;rv=.157
    if fx=='both':
        lv=.47+.38*low(u,4,23);rv=.437+.214*low(u,.1,10.)
    if fx=='VNT':
        left=grab('VNT',u,.97,d-.75)
        lv=1.073
    if fx=='EAR':
        left=grab('EAR',u,.42,17.3)
        lv=.953
    if fx in ('HLD','HLD2','HLD3'):
        k=['HLD','HLD2','HLD3'].index(fx)
        left=shot('HLD',progress=(k+.919*bound(u/d))/3.)
        if k:left=grey(left,[0.,.16,.47][k])
        lv=[1.08,1.286,1.177][k];rv=.239+.371*low(t,4027,4042)
    if t>=4039:
        left=shot('HLD',progress=.99)
        lv=.414*(1-low(t,4044,4075))
        rv=1.19
        if fx=='RIM':right=grab('RIM',u,.021,d-.871)
        if fx=='END':right=grab('END',u,.031,d-.521)
        if fx=='feet':
            right=crop(shot('END',progress=.999),.523,.874,1.821)
    for rect,v,off in [(left,lv,0),(right,rv,640)]:
        # Keep the projected contact edge, feet and hands fully in frame.
        a[:,off:off+640]=fit(scale(rect,v),640,H,size=.977)
    return a
def raw_frame(k,s):
    row=handle(k);tag=row[-1];when,fx,note,stop=at(k,s)
    if fx=='off':return void(1280 if k=='Q4a'else W)
    u=s-when;d=stop-when
    frame=double(s,fx,u,d)if k=='Q4a'else projector(s,fx,k,u,d)
    return frame
def plate(k,s):
    c,r,a,b,title,style=handle(k)
    t0,fx,note,end=at(k,s)
    u=s-t0;d=end-t0
    img=raw_frame(k,s)
    # Brief lap between selected edits. Others cut like a working print.
    soften=['I2x','F90x','P05x','P04x','F90','I3x','remat','RIM','END','feet','HLD','MAT','SHT','home','pair','VNT','EAR','CRL3','CAL','VNT','white','drop','storm','pillow','belt2','print','chair']
    if fx!='off'and t0>a and u<1.38 and (fx in soften or at(k,t0-.095)[1]=='off'):
        transition=1.38 if k=='Q4a'else .69
        if u<transition:img=blend(raw_frame(k,t0-1/fps),img,sm(u/transition))
    if t0==a:img=scale(img,low(u,0,.917 if k!='Q1a'else .532))
    if fx!='off'and (end==b or at(k,end)[1]=='off'):
        out=1.016 if fx not in ('line','white','choke','pillow','hold','stop')else .113
        if end-s<out:img=scale(img,low(end-s,0,out))
    return gate_scan(img,s,k,style)
def tc(x):
    m,s=divmod(int(round(x*1000)),60000)
    return '%02d:%02d:%02d.%03d'%(m//60,m%60,s//1000,s%1000)
def caps(k):
    c,r,a,b,_,_=handle(k)
    data=[]
    for q in get()['cues']:
        if q['track']not in ('ALL','A'if c=='Q1'else 'B'if c=='Q2'else''):continue
        for line in q['lines']:
            if line['kind']!='录音'or not a<=line['at']<b:continue
            start=line['at']-a
            data.append((start,min(b-a,start+line['seconds']),line['voice']+' · '+line['text']))
    out=FROOT/subtitle(k)
    if not data:
        for t,fx,n in EDITS[k]:
            duration=min(4.1,at(k,t)[3]-t)
            data.append((t-a,t-a+duration,n))
    out.write_text('WEBVTT\n\n'+'\n\n'.join('%s --> %s\n%s'%(tc(s),tc(e),txt)for s,e,txt in data)+'\n')
def printmovie(k,crf=19):
    c,r,a,b,name,sty=handle(k)
    path=FROOT/reelname(k)
    tmp=TEMP/'render'/('cut_'+k+'.mp4')
    w=1280 if k=='Q4a'else W
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{H}','-r',str(fps),'-i','-','-an',
         '-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-c:v','libx264','-threads:v','2','-preset','veryfast','-crf',str(crf),'-g','24',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','faststart','-metadata','title=十二号站 · '+k+' '+name,str(tmp)]
    p=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for i in range((b-a)*fps):
            s=a+i/fps;v=plate(k,s)
            assert v.shape==(H,w,3)and v.dtype==np.uint8,(k,s,v.shape)
            p.stdin.write(np.ascontiguousarray(v).data)
            if i%600==0:print(k,i,'/',(b-a)*fps,flush=True)
    finally:
        p.stdin.close();rc=p.wait()
    assert rc==0
    if tmp.stat().st_size>72500000:
        assert crf<27;return printmovie(k,crf+3)
    tmp.replace(path);caps(k);print('PRINT',k,path.stat().st_size,flush=True)
def proof(items):
    for k in items:
        c,r,a,b,name,sty=handle(k)
        for t,fx,n in EDITS[k]:
            assert t>=a
            d=at(k,t)[3]-t
            for u in (.158,min(d-.111,.392*d),d-.113):
                v=plate(k,t+u)
                if .3*d<=u<=.6*d:cv.imwrite(str(PROBE/f'{k}-{t}.jpg'),v)
        print('PROOF',k,flush=True)
if __name__=='__main__':
    op=sys.argv[1]
    todo=sys.argv[2:]or list(EDITS)
    if op=='proof':proof(todo)
    elif op=='film':
        for k in todo:printmovie(k)
    elif op=='caption':
        for k in todo:caps(k)
