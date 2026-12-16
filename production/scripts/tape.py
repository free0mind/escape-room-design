"""In-world playback. All source motion comes from the four armatures, two real moveable cameras.
Low resolution, chroma bleed, uneven line hold and dropped sync are deliberate signal treatment.
"""
from video import *
from score import vo
from functools import lru_cache
import numpy as np, cv2,os,sys
cv2.setNumThreads(2)
T=BUILD/'tape'
out=DEPT['06']/'放映带';out.mkdir(exist_ok=True)
FPS=24;W,H=720,540
sources={
'P22':('病区旧带','B',80,126,1460,[(40.5,'01_姐姐'),(58.2,'02_雷声之前'),(91.5,'03_第三步')]),
'P14':('昨夜试线','A',310,80,1690,[(6.4,'04_伏影'),(41.1,'05_拦截')]),
'G6':('北闸纱幕','R6',480,40,3600,[(20.9,'06_守门')])}
rng=np.random.default_rng(120212)
Y,X=np.mgrid[:H,:W].astype(np.float32)
corners=((X/W-.5)**2+(Y/H-.5)**2)
shade=np.clip(1.057-1.12*corners-.58*corners**2,.22,1)
scan=(np.cos(np.pi*Y)*.069+1)
au=.46-.11*X/W
def fade(t,a,b):
    p=np.clip((t-a)/(b-a),0,1);return float(p*p*(3-2*p))
def window(t,a,b,k=.55):return fade(t,a,a+k)*(1-fade(t,b-k,b))
def lerp(v,points):
    return float(np.interp(v,[x[0] for x in points],[x[1] for x in points]))
@lru_cache(maxsize=48)
def read(f):
    file=T/f'{f:04d}.jpg';p=cv2.imread(str(file))
    assert p is not None and p.shape==(H,W,3),file
    return p
def mask(o):
    x=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY)
    return cv2.GaussianBlur(x,(7,7),1.75)
def prepare():
    mdir=BUILD/'shadow';mdir.mkdir(exist_ok=True)
    for k in ['M2','L']:
        with np.load(T/(k+'.npz')) as mesh:
            tri=mesh['tri'];xy=mesh['xy']
            for f in range(186,324):
                z=xy[f].astype(np.int32)[tri]
                mask=np.zeros((1080,1440),np.uint8)
                for polygon in z:cv2.fillConvexPoly(mask,polygon,255)
                fg=cv2.resize(mask,(W,H),interpolation=cv2.INTER_AREA)
                cv2.imwrite(str(mdir/(k+'_%03d.png'%f)),fg)
        print('Matte ready',k,flush=True)
@lru_cache(maxsize=15)
def sil(f):
    a,b=[cv2.imread(str(BUILD/'shadow'/(k+'_%03d.png'%f)),cv2.IMREAD_GRAYSCALE)for k in ['L','M2']]
    back=cv2.GaussianBlur(b,(23,23),3.18).astype(np.float32)
    front=cv2.GaussianBlur(a,(15,15),2.61).astype(np.float32)
    # The two depths are visible together. Foreground wrist and back spines read separately.
    return front*.58+back*.31*(1-front/255)
def shadow(t):
    # Each guard sound peaks 1.12 seconds into its short clip. Three timed hand closures.
    rep=min(2,int((t+3.35)//10))
    a=t-rep*10
    u=min(26.91,19.96+a)
    g=window(a,(-.05 if rep==0 else -3.28),6.6 if rep<2 else 14.0,.65 if rep==0 else 1.2)
    if a>5 and rep==2:g*=1-.68*fade(a,5,10)
    f=max(186,min(323,round(u*12)))
    lum=sil(f)*shade*g*(.75+rep*.10)
    return cv2.merge(tuple(np.uint8(lum*k) for k in (1,1,.825)))
def counter(frame,text,x,y,scale=.83):
    for dx,dy,color,th in [(2,2,(11,17,19),4),(0,0,(179,192,184),2)]:
        cv2.putText(frame,text,(x+dx,y+dy),cv2.FONT_HERSHEY_PLAIN,scale*1.9,color,th,cv2.LINE_AA)
def tape(key,t):
    if key=='G6':return shadow(t)
    old=key=='P22';clk=t;play=0;paused=False;re=False;dist=0.
    if old:
        # The transport turns at 24:20. The handset PLAY takes us to the first full frame at 25:00.
        clk=17*3600+9*60+17
        play=max(0,min(67.92,t-40))
        if t<40:play=max(0,40-t)*.075
        f=1+min(815,round(play*12))
        signal=window(t,33,39.9,.73)*.69+window(t,39.66,125.6,.65)
        wob=.5*window(t,11,27,2.7)+1.1*window(t,25,34,1.2)+.77*window(t,33,40,1.4)+.52*window(t,104.6,109,.51)+1.2*window(t,119.38,125.9,.93)
        re=24.7<t<34
        if t>=108:signal*=.36
        if t>=120:signal*=1-fade(t,120,124.7)
        paused=t>=108
    else:
        clk=22*3600+31*60+40
        play=lerp(t,[(0,0),(19,14),(28,14),(31,10.76),(47,26.76),(48,26.76),(50,19.84),(56.9,26.74),(62,26.74),(63,19.97),(69.6,26.57),(80,26.57)])
        f=817+min(323,round(play*12));paused=(19<t<28 or 47<t<48 or 56.9<t<62 or t>69.6)
        re=(28<t<31 or 48<t<50 or 62<t<63)
        wob=.37*window(t,18.8,28,1.44)+.83*re+.60*window(t,69,78,1.5)
        signal=window(t,0,78,1.25)
    base=read(f).copy()
    if old and t<40 and t>32:base=cv2.resize(base[238:534,0:394],(W,H))
    if old:
        base=cv2.resize(cv2.resize(base,(387,263),interpolation=cv2.INTER_AREA),(W,H))
        yuv=cv2.cvtColor(base,cv2.COLOR_BGR2YCrCb)
        chrom=cv2.GaussianBlur(yuv[:,:,1:],(33,9),(9))
        yuv[:,:,1:]=np.uint8(np.clip((np.roll(chrom.astype(np.float32),3,axis=1)-128)*.54+128,0,255))
        base=cv2.cvtColor(yuv,cv2.COLOR_YCrCb2BGR)
    else:
        v=mask(base).astype(np.float32)
        v=np.clip(v*1.24+12,5,217)
        base=cv2.merge(tuple(np.uint8(v*k) for k in (1,1,.85)))
    date='16.04.90' if old else '17.04.00'
    part=clk+round(play);clock=f'{part//3600:02d}:{part//60%60:02d}:{part%60:02d}'
    if not old:counter(base,'CAM 08',47,55)
    counter(base,date,48,492);counter(base,clock,526,492)
    if paused:counter(base,'II',618,54)
    if re:counter(base,'<<',618,54)
    base=base.astype(np.float32)
    belt=(((Y+93*t)%621)-76.)
    jitter=np.float32(.85*np.cos(t*3.1+Y*.092)+rng.normal(0,.52+wob*2.24,(H,1)))+np.float32(12*wob*np.sin(t*13+Y*.085))
    jitter+=np.clip((Y-499)/40,0,1)*sinus(t)
    if re:jitter+=np.sign(np.sin(t*9+Y*.025))*62
    if paused or re:jitter+=25*np.clip((14-np.abs(belt))/14,0,1)
    base=cv2.remap(base,X+jitter,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    fog=16+7*np.sin(t*2+Y*.052)
    noise=rng.standard_normal((H,W),dtype=np.float32)*(3.55+7.3*wob+6*(1-signal))
    if re or wob>.45 or paused:
        noise+=np.clip((11-np.abs(belt))/11,0,1)*rng.standard_normal((H,W),dtype=np.float32)*25
    for i in range(rng.integers(1,4)):
        a=rng.integers(0,H);k=rng.integers(0,670);noise[a,k:k+rng.integers(40,285)]+=rng.uniform(10,64)
    y=shade*scan
    comp=((base*(.93 if not old else .789)+6)*signal+(fog*(1-signal)+noise)[:,:,None])*y[:,:,None]
    comp*=np.float32(1-fade(t,sources[key][3]-.68,sources[key][3]-.08))
    comp[:6]=5;comp[-7:]=4;comp[:,:9]=4;comp[:,-8:]=4
    return np.uint8(np.clip(comp,0,255))
def sinus(t):return 8*np.sin(t*6.9)
def generate(key,preview=False):
    label,track,offset,dur,clock,imgs=sources[key]
    target=out/(key+'_'+label+'.mp4')
    if preview:
        for t,name in imgs:
            im=tape(key,t)
            cv2.imwrite(str(BUILD/(name+'.jpg')),im)
        return
    proc=encode(target,dur,['-ss',str(offset),'-i',DEPT['06']/'排演声场'/(track+'.m4a')],'',FPS,(W,H),crf=21,maxrate='1360k',title='十二号站  /  '+label,input_pipe=True)
    for i in range(dur*FPS):
        frame=tape(key,i/FPS);proc.stdin.write(frame.tobytes())
        for sec,name in imgs:
            if i==round(sec*FPS):cv2.imwrite(str(out/(name+'.jpg')),frame,[cv2.IMWRITE_JPEG_QUALITY,96])
        if i%(FPS*10)==0:print(key,i//FPS,flush=True)
    proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError(key)
    check(target,dur,FPS,W,H)
    if key=='P22':
        items=[(at-clock,at-clock+dur,who+'  '+txt) for take,cue,side,hm,at,dur,who,txt,act in vo if side=='B' and clock<=at<clock+126]
        subs(target.with_suffix('.srt'),items)
    elif key=='P14':
        subs(target.with_suffix('.srt'),[(6,9.6,'马拉特  这是昨晚送电的时候？'),(12,14.9,'北站  对，试线时录下来的。'),(56,60,'马拉特  看见没，长手在拦它。')])
if __name__=='__main__':
    for key in sys.argv[1:]:
        if key=='masks':prepare()
        if key in sources:generate(key,'preview' in sys.argv)

