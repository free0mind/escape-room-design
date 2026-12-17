"""Authored tileable surface library for the physical set, + relief & roughness.
No external materials. linear layering, tiled Gaussian/octaves, packed RG.
Run in ordinary Python. Baked in metres by atelier.py.
"""
from plan import *
import numpy as np,cv2 as cv,random
from PIL import Image, ImageDraw, ImageFont
rng=np.random.default_rng(1311980)
random.seed(1204)
tex=TEMP/'maps';tex.mkdir(exist_ok=True)
W=1024; y,x=np.mgrid[0:W,0:W].astype(np.float32)/np.float32(W)
def tone(v):
    return np.array([int(v[i:i+2],16) for i in (0,2,4)],dtype=np.float32) if isinstance(v,str) else v
def a(t):return np.asarray(t,dtype=np.float32)[...,None]
def mix(c,d,t):return tone(c)+(tone(d)-tone(c))*a(np.clip(t,0,1))
def ramp(f,z=0,k=1):return np.clip((f-z)/k,0,1)
def n(u,v=None):
    v=v or u
    s=rng.normal(size=(v,u)).astype(np.float32)
    if u==v==W:return s
    return cv.remap(s,x*u,y*v,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def fb(k=4,m=1,l=6):
    return sum(n(k*2**j,max(1,int(k*2**j*m)))*(.65**j)for j in range(l))
def save(name,col,h,r,sz=None):
    c=np.uint8(np.clip(col,0,255)); h=np.uint8(np.clip(h,0,1)*255);r=np.uint8(np.clip(r,0,1)*255)
    f=np.stack([h,r,np.uint8(np.clip((r*.18+h*.82),0,255))],axis=2)
    if sz:
        c=cv.resize(c,(sz,sz),interpolation=cv.INTER_AREA);f=cv.resize(f,(sz,sz),interpolation=cv.INTER_AREA)
    for k,img in [('',c),('_h',f)]:
        cv.imwrite(str(tex/(name+k+'.jpg')),img[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,93 if k else 96])
def scratches():
    s=np.zeros([W,W],np.float32)
    for i in range(320):
        u,v=rng.integers(0,W,2);v=int(v);u=int(u)
        j=rng.normal(0,19,2)
        cv.line(s,(u,v),(u+int(j[0]),v+int(j[1])),random.uniform(.12,.95),random.choice([1,1,1,2]))
    return s
def noisebase():
    fine=n(W);cloud=fb(3);patch=fb(13);pebble=fb(45)
    cracks=np.zeros([W,W],np.float32)
    def crack(p,q,d,s):
        if d==0:
            cv.line(cracks,tuple(np.int32(p)),tuple(np.int32(q)),float(s),1);return
        z=.5*(p+q)+rng.normal(size=2)*np.linalg.norm(q-p)*.106
        crack(p,z,d-1,s)
        crack(z,q,d-1,s)
        if d>3 and rng.random()<.24:crack(z,z+np.array([q[1]-p[1],p[0]-q[0]])*.26,d-2,s*.67)
    for k in range(6):
        p=rng.random(2)*W;crack(p,p+rng.uniform(-390,390,2),6,.7)
    return fine,cloud,patch,pebble,cracks
def ground():
    for nm,lo,hi in [('plaster','60776e','c3c1a0'),('clinic','3a827f','dbd3b9'),('dark','5d4038','a48c75'),('ochre','a66936','e0ce9e')]:
        fine,g,d,b,c=noisebase()
        # y=1 at floor. UV lower edge starts there.
        stain=fb(63,.063,4);ooze=fb(132,.016,3)
        cutoff=(.55 if nm!='dark' else .4)+n(6,1)*.003+fine*.0013
        t=(cutoff-y)
        paint=mix(lo,hi,ramp(t,0,.002))
        paint=mix(paint,'362d26',ramp(t,.010,.002)*(1-ramp(t,.018,.002))*.9)
        paint=mix(paint,'bbb49e',ramp(t,.021,.002)*(1-ramp(t,.026,.002))*.8)
        chip=d+.51*g+.29*b+.16*fine+.38*stain+2.63*y**8+1.56*(1-y)**14
        stone=mix('504b40','aca38b',.43+.33*b+.18*g)
        paint=mix(paint,'d9c9a6',ramp(chip,1.85,.15))
        paint=mix(paint,stone,ramp(chip,2.09,.21))
        col=paint*a(.945-.069*d+.035*b+.041*fine+.048*g-.070*abs(g))
        drips=ramp(stain+.33*ooze+.44*g,1.2,1.8)*(.2+.6*ramp(d,.7,1))
        col=mix(col,'44291a',drips*.83+.26*y**12+.28*(1-y)**24+.76*c)
        col=mix(col,'332a23',ramp(chip,3.5,1.9)*.67)
        save(nm,col,.64+.055*b+.04*d-.22*c-.24*ramp(chip,1.86,.26)+.019*fine,.67+.078*g+.06*b+.08*stain)
    for nm,count in [('slab',4),('tile',10),('rustfloor',5),('tilewall',9)]:
        fine,g,d,b,c=noisebase()
        u=x*count+.0012*b;v=y*count+.0011*b
        fi,gi=np.floor(u).astype(int),np.floor(v).astype(int)
        edge=np.minimum(abs(u-np.round(u)),abs(v-np.round(v)))
        l=1 if nm in ['tilewall','tile'] else .48
        joint=ramp(edge+.003*b+.0015*fine,.009*l,.012*l)
        seam=1-ramp(edge,0,.047)
        k=rng.uniform(.79,1.17,(count+2,count+2))[fi+1,gi+1]
        alt=(fi+gi)%2
        if nm=='tile':base=mix('425155','b8af94',alt)
        elif nm=='tilewall':base=mix('458a83','c0cbb8',(gi<3)*1.)
        elif nm=='slab':base=mix('403d39','847b70',.62+.1*g+.08*d)
        else:base=mix('272e32','5d605c',.53+.1*d+.13*g)
        dirt=g-.5*d+.18*fine+.31*b+.9*seam
        chip=ramp(dirt,2.4,.7)
        col=base*a(k*(1+.05*b+.105*fine+.04*d))
        col=mix('322d26',col,joint)
        col=mix(col,'773d1c'if nm=='rustfloor' else '3a2c1d',.36*ramp(dirt,1,1.65)+chip*.32+.6*c)
        save(nm,col,.62-.4*(1-joint)-.07*seam+.052*d+.018*fine-.31*c-.23*chip,.48+.145*g+.081*b+.065*seam)
    for nm,lo,hi in [('board','482613','aa7e4a'),('pine','73513a','c5ab87')]:
        f,g,d,b,c=noisebase()
        w=x+.008*n(4)+.003*n(15,5)
        grain=np.sin(424*w+1.9*n(22,2)+.13*f)+.7*n(265,8)
        edge=np.minimum(abs(x*11-np.round(x*11)),abs(y+np.floor(x*11)*.37-np.round(y+np.floor(x*11)*.37)))
        line=ramp(edge,0,.023)
        col=mix(lo,hi,.48+.16*grain+.085*n(69,3)+.055*f+.044*g+.065*n(8,2))
        save(nm,col*a(.3+line*.7),.34+.22*line+.064*grain+.04*b,.51+.04*grain+.077*d)
    # Soft, hammered and coarse response fields; colour tint in the material.
    for k in ('metal','coarse','cotton','paper','leather','rubber','cloth','can','rust','grey'):
        f,g,d,b,c=noisebase()
        z=.86+.028*g+.043*f+.04*b+.034*d
        h=.54+.067*b+.027*f+.03*d
        r=.53+.054*g+.04*b
        if k in ('cotton','cloth'):
            weave=np.sin(x*2*np.pi*228+np.sin(y*2*np.pi*154))*np.sin(y*2*np.pi*253)+.24*n(230,9)
            z+=weave*.094;h+=weave*.23;r+=.16
            if k=='cloth':
                folds=ramp(abs(np.sin(x*8*np.pi-1.25*y*2*np.pi+.28*n(3))),.93,.07)
                z-=folds*.19;h-=folds*.21
        if k=='leather':z-=.092*abs(b);h+=.066*abs(b);r+=.07*d
        if k=='coarse':z-=.14*c+.083*g+.03*d;h-=.36*c+.049*f
        if k=='paper':z+=.08+f*.012;r+=.29
        if k in ('metal','can'):
            s=scratches()
            streak=n(3,460)
            z=z+.071-.035*g-.14*s+.054*streak;h+=.023*streak-.17*s;r+=.09*d-.18+.045*streak
        if k in ('rust','can','grey'):
            c=g+.65*b+.3*f+.5*n(50,4)+.76*d
            rust=ramp(c,1.48 if k=='rust' else 2.45,.43)
            col=mix('eae7dc',mix('5a3423','b2632d',.48+.23*b),rust)*a(z)
            h-=.205*rust;r+=.27*rust
        else:col=tone('ffffff')*a(z)
        save(k,col,h,r,768 if k in ('metal','rust','can','cloth','cotton')else 512)
def graphics():
    d=Path('/System/Library/Fonts/Supplemental')
    def F(p=28,v=0):return ImageFont.truetype(str(d/('Arial Narrow Bold.ttf'if not v else 'Courier New Bold.ttf')),p)
    def paper(w,h,col):
        img=Image.new('RGB',(w,h),col)
        return img,ImageDraw.Draw(img)
    def text(t,pt,sz,col,v=0,anchor='mm'):draw.text(pt,t,fill=col,font=F(sz,v),anchor=anchor)
    def finish(name):
        arr=np.asarray(im);h,w=arr.shape[:2]
        wear=rng.normal(size=(h,w,1))*6+cv.resize(rng.normal(size=(20,20)),(w,h))[:,:,None]*6
        Image.fromarray(np.uint8(np.clip(arr.astype(float)+wear,0,255))).save(tex/(name+'.jpg'),quality=95)
    for k,color in enumerate(('#d1c6a6','#242927','#ab3826')):
        im,draw=paper(512,512,color);ink='#182526'if k==0 else '#f4ead0'
        for j in range(61):
            r=math.radians(-222+4.4*j)
            def m(a):return 256+a*math.cos(r),265+a*math.sin(r)
            draw.line([m(211),m(182 if j%5==0 else 195)],ink,4 if j%5==0 else 2)
            if not j%10:text(str(int(j//10)),m(151),42,ink)
        text(['кПа','В','А'][k],(256,176),38,ink)
        text('СССР    •    12',(255,365),21,ink,1)
        draw.rounded_rectangle((150,387,360,428),5,outline=ink,width=2)
        text('№  042789',(255,406),23,ink,1)
        draw.line(((266,270),(435,209)),'#ae3528' if k!=2 else ink,6)
        finish('dial'+str(k))
    for i,(t,sm)in enumerate([('МЕТЕОСТАНЦИЯ','12    /    ПРИАРАЛЬЕ'),('ЛИФТ','ТОЛЬКО ДЛЯ СЛУЖЕБНОГО ПОЛЬЗОВАНИЯ'),('ДЕЖУРНЫЙ','ОТДЕЛЕНИЕ   03'),('ФОТОЛАБОРАТОРИЯ','ПОСТОРОННИМ ВХОД ВОСПРЕЩЁН'),('ПАЛАТА  02','ТИШИНА'),('КИНОЗАЛ','БЛОК   04'),('ОБЪЕКТ  12','1959     —     ОТДЕЛ КАДРОВ'),('ВЫЗОВ','ВНУТРЕННЯЯ СВЯЗЬ'),('ФЭД','3,5 / 50      № 58378'),('043 / Б','АРХИВ   •   1978'),('ЛИДА','1980  /  1990'),('ПОСТ   12','ВОЗВРАТ'),('СТАНЦИЯ   12','ПОСАДКА ЗАВЕРШЕНА'),('КОНЕЦ','2000. 04. 18.'),('ЛИЧНОЕ ДЕЛО','ЗАКРЫТЫЙ АРХИВ'),('ВЕНТИЛЯЦИЯ','СЕКЦИЯ  Б'),('А   /   04','ЗАПАД'),('Б   /   04','ВОСТОК'),('ГОТОВ','СЕКТОР  12')]):
        im,draw=paper(768,256,['#184943','#7c231d','#272c28','#d6c5a0'][i%4])
        ink='#2a271f'if i%4==3 else '#f0e6c6'
        for z in (10,19):draw.rounded_rectangle((z,z,767-z,255-z),radius=15,outline=ink,width=2)
        fs=132
        while F(fs).getlength(t)>671:fs-=2
        text(t,(384,94),fs,ink);text(sm,(384,193),min(35,int(1040/len(sm))),ink,1)
        for px in (33,735):
            draw.ellipse((px-5,124,px+5,134),fill='#40372c')
        finish('sign%02d'%i)
    for i in range(4):
        im,draw=paper(512,688,'#d5c59e')
        ink='#483e33'
        text(['СССР   12','ЛИЧНОЕ ДЕЛО','МЕДКАРТА','ПИСЬМО'][i],(256,60),55,ink)
        text(['ПРОТОКОЛ    8','ДЕТСКИЙ ДОМ','ПАЛАТА   №2','№  47   1980'][i],(256,110),22,ink,1)
        for j in range(24):
            yy=157+j*20
            draw.line((43,yy,466,yy),'#9f977e',1)
            for l in range(random.randrange(2,8)):
                u=48+l*54;draw.line((u,yy-8,u+random.randint(24,51),yy-8),ink,random.randint(1,3))
        draw.ellipse((294,486,440,632),outline='#8a3d30',width=5)
        draw.ellipse((301,493,433,625),outline='#8a3d30',width=2)
        text('12',(367,558),50,'#8a3d30',1);finish('page%d'%i)
    im,draw=paper(768,512,'#262923')
    for j in range(0,768,38):draw.line([(j,0),(j,512)],'#465342',1)
    for j in range(0,512,32):draw.line([(0,j),(768,j)],'#465342',1)
    draw.line([(u,260+36*math.sin(u*.022)*math.sin(u*.04)+(170 if 199<u%330<210 else 0))for u in range(768)],'#79d396',5)
    text('K 12     •    0418',(180,45),23,'#dae4a2',1)
    finish('scope')
if __name__=='__main__':ground();graphics();print('Surface library',len(list(tex.glob('*.jpg'))))
