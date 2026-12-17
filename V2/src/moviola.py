"""ST12 / 02 · editorial conform tools. All frame numbers are zero based at
24/1. Relative time is in seconds, audio edits run on the 48 kHz grid.
No remote fonts, live URLs, or absolute paths in the player or film metadata.
"""
from screening import *
from functools import lru_cache
import math,time,shutil,re
from scipy.io import wavfile
import scipy.signal as sig
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(1)
ED=TEMP/'edit';ED.mkdir(parents=True,exist_ok=True)
FX=D['06']/'拟音'
MUSIC=D['06']/'配乐'
W,H,FPS,SR=1920,1080,24,48000
CREAM='#f4eedb';WHITE='#faf6ec';PAPER='#ebe7d7';RED='#f47c5d';CYAN='#a2ded5';DUST='#acab9a';DULL='#83a59f';BLACK='#0c1515'
FONT={
  'c':('STHeiti Light.ttc',1),'b':('STHeiti Medium.ttc',1),'t':('Supplemental/Songti.ttc',1),
  's':('Supplemental/Songti.ttc',6),'m':('Menlo.ttc',0),'n':('Menlo.ttc',1),
  'e':('Supplemental/Georgia.ttf',0),'g':('Supplemental/Georgia Bold.ttf',0),
  'i':('Supplemental/Georgia Italic.ttf',0),'f':('Supplemental/DIN Condensed Bold.ttf',0)}
@lru_cache(94)
def face(f,h):
    name,idx=FONT[f]
    return ImageFont.truetype('/System/Library/Fonts/'+name,int(h),index=idx)
def bound(q,lo=0,hi=1):return max(lo,min(hi,q))
def sm(q):q=bound(q);return q*q*(3-2*q)
def easy(x,a,b):return sm((x-a)/(b-a))
def mix(a,b,q):q=bound(q);return cv.addWeighted(a,1-q,b,q,0)
def fade(a,g):return a if g>=.99999 else cv.convertScaleAbs(a,alpha=bound(g))
def edge(t,a,b,up=.25,dn=.25):return min(easy(t,a,a+up),easy(t,b,b-dn))
def tween(u,v,t):return u*(1-t)+v*t
def rgb(s):return tuple(bytes.fromhex(s.lstrip('#')))
def bgr(s):return rgb(s)[::-1]
def flat(w=W,h=H,color=BLACK):
    a=np.zeros((h,w,3),np.uint8)
    if color:a[:]=bgr(color)if isinstance(color,str)else color
    return a
def stamp(a,c,x=0,y=0,g=1):
    if g<=.001:return a
    x=round(x);y=round(y)
    h,w=c.shape[:2];ye=min(y+h,len(a));xe=min(x+w,a.shape[1]);xi=max(0,x);yi=max(0,y)
    if xi>=xe or yi>=ye:return a
    l=a[yi:ye,xi:xe];r=c[yi-y:ye-y,xi-x:xe-x]
    if g>=.99999:l[:]=r
    else:cv.addWeighted(l,1-g,r,g,0,l)
    return a
def vign(a,x=0,y=0,w=None,h=None,color=BLACK,level=.65,kind='L'):
    if level<=.001:return
    w=w or a.shape[1];h=h or a.shape[0]
    c=a[y:y+h,x:x+w];h,w=c.shape[:2]
    if not w or not h:return
    q=curve(w,h,kind,color)
    if kind=='F':cv.addWeighted(c,1-level,q,level,0,c)
    else:
        alpha,mat=q
        ad=cv.multiply(alpha,float(level))
        cv.add(cv.multiply(c,cv.subtract(255.,ad),scale=1/255),cv.multiply(mat,ad,scale=1/255),c)
@lru_cache(14)
def curve(w,h,kind,col):
    c=flat(w,h,col)
    if kind=='F':return c
    x=np.linspace(0,1,w if kind in 'RL'else h,dtype='f')
    if kind in 'LT':x=1-x
    m=np.minimum(255,np.rint(272*x*x*(3-2*x))).astype('u1')
    if kind in 'RL':m=m.reshape(1,-1)
    else:m=m.reshape(-1,1)
    return cv.merge([cv.resize(m,(w,h),interpolation=cv.INTER_NEAREST)]*3),c
@lru_cache(500)
def glyphs(s,h,f,sp=0):
    # Meters: trim edge whitespace to use top and baseline consistently.
    name=str(s);ff=face(f,h)
    if f not in 'cbts':assert not re.search('[一-龥。！？，、]',name),(s,f)
    if not sp:width=math.ceil(ff.getlength(name))
    else:width=math.ceil(sum(ff.getlength(c)for c in name)+(len(name)-1)*sp)
    pad=round(.4*h)+2
    v=Image.new('L',(width+pad*2,h*2+2*pad))
    d=ImageDraw.Draw(v)
    if not sp:d.text((pad,h+pad),name,255,font=ff,anchor='ls')
    else:
        x=pad
        for ch in name:
            d.text((x,h+pad),ch,255,font=ff,anchor='ls')
            x+=ff.getlength(ch)+sp
    l,t,r,b=v.getbbox()or(0,0,2,2)
    return np.array(v.crop((l,t,r,b))),t-h-pad
def tw(s,h=30,f='c',sp=0):return glyphs(s,h,f,sp)[0].shape[1]
def paint(a,mask,x,y,col,g=1):
    h,w=mask.shape;x=round(x);y=round(y);r=min(w+x,a.shape[1]);b=min(h+y,len(a))
    x0=max(0,x);y0=max(0,y)
    if r<=x0 or b<=y0 or g<=.001:return
    dst=a[y0:b,x0:r];alpha=mask[y0-y:b-y,x0-x:r-x]
    if g<.999:alpha=cv.convertScaleAbs(alpha,alpha=g)
    m=cv.merge([alpha]*3)
    text=cv.multiply(m,tuple(v/255 for v in bgr(col)))
    cv.add(cv.multiply(dst,cv.bitwise_not(m),scale=1/255),text,dst)
def title(a,x,y,s,h=33,f='c',col=WHITE,sp=0,align='l',g=1,shadow=0,val='t'):
    if g<=.001 or not s:return 0
    m,off=glyphs(str(s),h,f,sp)
    H,W=m.shape
    if align=='r':x-=W
    if align=='m':x-=W/2
    if val=='b':y+=off
    if val=='m':y-=H/2
    if shadow:paint(a,cv.GaussianBlur(m,(9,9),2),x,y+2,'#000000',shadow*g)
    paint(a,m,x,y,col,g)
    return W
def ln(a,x,y,u,v,col=DUST,w=1):
    cv.line(a,(round(x),round(y)),(round(u),round(v)),bgr(col),round(w),cv.LINE_AA)
def box(a,x,y,w,h,col=RED):
    cv.rectangle(a,(round(x),round(y)),(round(x+w-1),round(y+h-1)),bgr(col),-1)
def badge(a,x,y,scale=1,col=RED,g=1):
    # Same mark as the station field book.
    m=np.zeros((192,192),np.uint8)
    for p in [[(2,6),(11,6),(8,10),(2,10)],[(2,14),(8,14),(8,18),(2,18)],[(2,22),(8,22),(8,26),(2,26)],[(2,30),(8,30),(8,34),(2,34)],[(11,36),(11,13),(8,13),(14,5),(19,5),(19,36)],[(22,21),(22,9),(26,5),(39,5),(43,9),(43,18),(31,29),(43,29),(43,36),(22,36),(22,30),(36,15),(36,11),(29,11),(29,21)],[(2,40),(43,40),(43,42),(2,42)]]:
        cv.fillPoly(m,[np.array(p,np.int32)*4],255)
    paint(a,cv.resize(m,(round(48*scale),)*2,interpolation=cv.INTER_AREA),x,y,col,g)
def cover(im,w=W,h=H,cx=.5,cy=.5,zoom=1):
    sy,sx=im.shape[:2]
    q=max(w/sx,h/sy)*zoom
    ix=round(w/q);iy=round(h/q)
    x=round(bound(sx*cx-ix/2,0,sx-ix));y=round(bound(sy*cy-iy/2,0,sy-iy))
    out=im[y:y+iy,x:x+ix]
    return cv.resize(out,(w,h),interpolation=cv.INTER_AREA if q<.7 else cv.INTER_LINEAR)
def inside(im,w,h,pad=0,color=BLACK):
    H,W=im.shape[:2];q=min((w-pad*2)/W,(h-pad*2)/H)
    n,m=round(W*q),round(H*q)
    return stamp(flat(w,h,color),cv.resize(im,(n,m),interpolation=cv.INTER_AREA if q<.8 else cv.INTER_LINEAR),(w-n)//2,(h-m)//2)
def sample(path,w=None):
    a=cv.imread(str(path))if path.is_file()else None
    assert a is not None,str(path)
    if w and a.shape[1]!=w:return cv.resize(a,(w,int(round(len(a)*w/a.shape[1]))),interpolation=cv.INTER_AREA)
    return a
@lru_cache(14)
def poster(k,w=None):return sample(next(D['07'].glob(k+'_*.png')),w)
class Footage:
    def __init__(self,path):
        self.path=path;self.cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        assert self.cap.isOpened(),path
        self.i=0;self.total=round(self.cap.get(7));self.fps=self.cap.get(5);self.im=None
    def __del__(self):self.cap.release()
    def at(self,t):
        j=bound(math.floor(t*self.fps+.00001),0,self.total-1)
        if j==self.i-1 and self.im is not None:return self.im.copy()
        if self.i>j or j-self.i>20:
            assert self.cap.set(1,j);self.i=j
        while self.i<j:self.cap.grab();self.i+=1
        ok,self.im=self.cap.read();assert ok,(self.path,j);self.i+=1
        return self.im.copy()
@lru_cache(7)
def vid(path):return Footage(path)
def spool(k,s):
    return vid(next((D['06']/'放映').glob(k+'_*.mp4'))).at(s)
def sourcefile(k,n):
    if k=='G':return R/'gallery'/('T-%04d.jpg'%(1+n))
    if k.startswith('K'):return R/'tracks'/('%04d.jpg'%((int(k[1:])-1)*120+n+1))
    if k[0]=='T':n+=1
    return R/k/('%04d.jpg'%n)
def negative(k,u,rough=False):
    n=round(u*24)
    lim=696 if k=='G'else 120 if k[0]=='K'else 480 if k[0]=='T'else 240
    assert 0<=n<lim,(k,u,n)
    p=sourcefile(k,n)
    if rough and not p.is_file():
        if k[0]=='K':p=TEMP/'travelproof'/('%04d.jpg'%((int(k[1:])-1)*120+(1 if n<60 else 120)))
        elif k[0]=='T':p=sourcefile('T1',min(161,n))
        elif k[0]=='D':p=sourcefile('B'+k[1:],n)
        else:raise FileNotFoundError(p)
    a=sample(p)
    return a if a.shape==(1080,1920,3)else cover(a)
def write_subs(dst,lines):
    def tm(t):
        m,s=divmod(round(t*1000),60000)
        return f'{m//60:02}:{m%60:02}:{s//1000:02}.{s%1000:03}'
    lines=sorted(lines)
    for ext in ['srt','vtt']:
        c=lambda q:tm(q)if ext=='vtt'else tm(q).replace('.',',')
        out='WEBVTT\n\n'if ext=='vtt'else''
        e=0
        for j,(s,t,txt)in enumerate(lines):
            assert txt and s>=e and t>s,(s,t,e,txt)
            e=t;out+=f'{j+1}\n{c(s)} --> {c(t)}\n{txt}\n\n'
        dst.with_suffix('.'+ext).write_text(out,encoding='utf8')
def infofile(key,title1,sub,chap,duration):
    assert chap and chap[0][0]==0
    meta=ED/(key+'.ffmeta')
    txt=';FFMETADATA1\ntitle='+title1+'\nartist=free0mind\nalbum=十二号站 · 第二版\ncomment='+sub+'\n'
    for i,(t,s)in enumerate(chap):
        end=chap[i+1][0]if i+1<len(chap)else duration
        assert t<end
        txt+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(t*1000)}\nEND={round(end*1000)}\ntitle={s}\n'
    meta.write_text(txt)
    return meta

def nsm(t):return round(SR*t)
@lru_cache(18)
def stock(k):
    src=next(FX.glob(k+'_*.wav'))if k[0]=='F'else TEMP/'sound'/(k+'.wav')
    if src.is_file():
        rate,a=wavfile.read(src,mmap=True)
        assert rate==SR and a.dtype==np.int16,src
        return a.astype('f')/32768
    return read_audio(next(MUSIC.glob(k+'_*.flac')))
def read_audio(path,at=0,d=None):
    a=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(at),'-i',str(path),*(['-t',str(d)]if d else[]),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(a,dtype='f').reshape((-1,2))
def ambi(route,start,d,stem='master'):
    p=TEMP/'sound'/(route+stem+'.pcm')
    if p.exists():
        a=np.memmap(p,dtype='f',mode='r',shape=(round(d*32000),2),offset=8*round(32000*start))
        return sig.resample_poly(a,3,2,axis=0).astype('f')
    assert stem=='master',p
    return read_audio(D['06']/f'声场/七十分钟_{route}.m4a',start,d)
def env(a,dt=.01,tail=.16):
    n=min(nsm(dt),len(a));m=min(nsm(tail),len(a))
    sh=(-1,)+(1,)*(a.ndim-1)
    if n:a[:n]*=np.sin(np.linspace(0,math.pi/2,n,dtype='f')).reshape(sh)**2
    if m:a[-m:]*=np.sin(np.linspace(math.pi/2,0,m,dtype='f')).reshape(sh)**2
    return a
class Trackmix:
    def __init__(self,d,name):
        self.name=name;self.buf=np.zeros((nsm(d),2),dtype='f');self.events=[]
    def add(self,k,t,db=0,pan=0,at=0,d=None,up=.009,tail=.185,key=None):
        ix=nsm(t);source=stock(k)if isinstance(k,str)else k
        a=source[nsm(at):][:min(len(self.buf)-ix,nsm(d)if d else len(source))].copy()
        if ix<0:a=a[-ix:];ix=0
        assert len(a)>0 and ix>=0,(t,at,d)
        if a.ndim==1:a=np.stack([a,a],axis=1)
        a*=10**(db/20)
        a[:,0]*=min(1,math.sqrt(1-pan));a[:,1]*=min(1,math.sqrt(1+pan))
        self.buf[ix:ix+len(a)]+=env(a,up,tail)
        self.events.append([round(t,5),round(len(a)/SR,5),key or (k if isinstance(k,str)else'原场'),at,db,pan,up,tail])
    def effect(self,i,u,db=-8,pan=0,d=None,at=0,up=.005,tail=.15):self.add('F%02d'%i,u,db,pan,at,d,up,tail)
    def actual(self,k,u,d=3,j=0,db=-2,pan=0,up=.033,tail=.23):
        z=route(k);start=sec(CUTS[k-1][2])+j
        self.add(ambi(z,start,d),u,db,pan,0,d,up,tail,z+' '+sl(start))
    def gain(self,pts):
        x,y=zip(*pts)
        for i in range(0,len(self.buf),SR*5):
            r=self.buf[i:i+SR*5]
            r*=10**(np.interp((np.arange(len(r))+i)/SR,x,y)[:,None]/20.)
    def write(self,level=-19.5,lim=.826,exact=False):
        a=self.buf
        env(a,.017,.092)
        if not exact:
            gain=10**(level/20.)/max(1.e-5,np.mean(a*a)**.5)
            for i in range(0,len(a),SR*6):
                r=a[i:i+SR*6]
                r[:]=lim*np.tanh((gain/lim)*r)
        rms=lambda a:round(10*math.log10(np.mean(a*a)+.00000001),2)
        print(self.name,'mix',len(a)/SR,'peak',round(float(abs(a).max()),4),'RMS',rms(a),flush=True)
        assert np.isfinite(a).all() and abs(a).max()<=.98
        dst=ED/(self.name+'.wav')
        wavfile.write(dst,SR,np.round(a*32767).astype(np.int16))
        csvfile(ED/(self.name+'-mix.csv'),['秒','长','源','入','dB','横向','起','止'],sorted(self.events))
        return dst
class Cut:
    def __init__(self,key,dst,dur,title1,note,chap,sound,w=W,h=H,crf=15,rate=0,pre='medium',fps=FPS):
        self.key=key;self.dst=Path(dst);self.width=w;self.height=h;self.fps=fps;self.n=round(dur*fps);self.duration=dur
        self.start=time.perf_counter();self.i=0
        self.meta=infofile(key,title1,note,chap,dur)
        self.tmp=ED/(key+'_print.mp4')
        self.sound=sound
        self.options=['-c:v','libx264','-preset',pre,'-threads:v','3','-bf','3','-g',str(fps*2),'-pix_fmt','yuv420p',
            '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709']
        self.delivery=['-ar',str(SR),'-c:a','aac','-b:a','192k','-movflags','faststart']
        vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p'
        self.cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','1','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','bgr24','-r',str(fps),'-i','-','-i',str(sound),'-i',str(self.meta),
          '-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-vf',vf,'-t',str(dur),*self.options,'-crf',str(crf),
          *(['-maxrate:v',str(rate)+'k','-bufsize:v',str(rate*2)+'k']if rate else[]),*self.delivery,str(self.tmp)]
        self.proc=sp.Popen(self.cmd,stdin=sp.PIPE)
    def frame(self,a):
        assert a.shape==(self.height,self.width,3) and a.dtype==np.uint8,a.shape
        self.proc.stdin.write(a.data if a.flags.c_contiguous else a.tobytes())
        self.i+=1
        if self.i%120==0:print('PRINT',self.key,self.i,'/',self.n,round(time.perf_counter()-self.start,1),flush=True)
    def close(self,cap=95400000):
        self.proc.stdin.close()
        assert self.proc.wait()==0 and self.i==self.n,(self.i,self.n)
        test(self.tmp,self.n,self.width,self.height,self.fps)
        self.dst.parent.mkdir(parents=True,exist_ok=True)
        if cap and self.tmp.stat().st_size>cap:
            print('TWO PASS',self.key,flush=True)
            reduce(self.tmp,self.dst,cap,self.n,self.width,self.height)
        else:self.tmp.replace(self.dst)
def reduce(inp,out,limit,n,w=W,h=H,pre='slow'):
    v=int(8*limit/n*FPS*.000972-198)
    assert v>1280
    stub=ED/(out.stem+'-2pass')
    temp=ED/(out.stem+'-temp.mp4')
    base=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-i',str(inp),'-map','0:v:0','-c:v','libx264','-preset',pre,'-threads:v','3','-g','48','-pix_fmt','yuv420p','-b:v',str(v)+'k','-passlogfile',str(stub)]
    sp.run(base+['-pass','1','-an','-f','null','-'],check=True)
    sp.run(base+['-pass','2','-map','0:a:0','-c:a','copy','-map_chapters','0','-map_metadata','0','-movflags','faststart',str(temp)],check=True)
    assert test(temp,n,w,h,FPS)<limit
    temp.replace(out)
def board(root,indices,cols=3,width=416,vertical=False,fun=None,outfile=None):
    hh=round(width*(16/9 if vertical else 9/16));path=ED/root
    path.mkdir(exist_ok=True);wid=width;gap=4
    sheet=flat(cols*(wid+gap)-gap,math.ceil(len(indices)/cols)*(hh+gap)-gap,'#a5a39d')
    for j,i in enumerate(indices):
        p=path/('%05d.jpg'%i)
        if fun:
            frame=fun(i)
            cv.imwrite(str(p),frame,[cv.IMWRITE_JPEG_QUALITY,92])
        else:frame=sample(p)
        z=cv.resize(frame,(wid,hh),interpolation=cv.INTER_AREA)
        stamp(sheet,z,(wid+gap)*(j%cols),(hh+gap)*(j//cols))
    dst=ED/((outfile or root)+'-board.jpg')
    cv.imwrite(str(dst),sheet,[cv.IMWRITE_JPEG_QUALITY,94])
    return dst
