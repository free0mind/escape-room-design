
"""Two independent audience-perspective sound rehearsals.

M00 intentionally drops the score. Music, action effects and variable
air have separate busses. No performers or speech services simulated.
Only the actors who commissioned/approved takes should be dubbed.
"""
from score import *
from roles import speaker,points,vo_notes,rows
from scipy.io import wavfile
SR=32000;dur=4200
P=points();S2=D['02'];G=HA
pathdata=json.loads((S2/'走位/轨迹.json').read_text())['paths']
gaze=json.loads((S2/'走位/视线与朝向.json').read_text())
N=lambda d:round(SR*d)
def xyz(player,t):
    xy=np.array(pathdata[player],dtype=float).T
    f,ang=np.array(gaze['yaw'][player],dtype=float).T
    angle=np.deg2rad(np.interp(t,f,ang))
    z=1.58
    for a,b in gaze['sitting'][player]:
        z=z-.423*np.clip(np.minimum((t-a+1.37)/1.37,(b-t+1.37)/1.37),0.,1.)
    return np.interp(t,xy[0],xy[1]),np.interp(t,xy[0],xy[2]),z,angle
def listen(player,t,key):
    x,y,z,theta=xyz(player,t);s=P[key]
    dx=s['x']-x;dy=s['y']-y
    d=np.sqrt(dx*dx+dy*dy+.021)
    dn=np.sqrt(d*d+(z-s['z'])**2)
    front=(dx*np.sin(theta)-dy*np.cos(theta))/d
    horiz=(dx*np.cos(theta)+dy*np.sin(theta))/dn
    return dn,front,horiz
def qs(k):return [q for q in rows if q['track']in (k,'ALL')]
def buf(k,mode='w+',secs=4200):
    return np.memmap(sc/(k+'.pcm'),dtype='f',mode=mode,shape=(secs*SR,2))
@lru_cache(32)
def patch(low,high,n=2):return filt(low,high,n,SR)
def Filter(y,lo=44,hi=15500,order=2):
    return S.sosfilt(patch(lo,hi,order),y,axis=0).astype('f')
def cast(source):
    return S.resample_poly(source,2,3,axis=0).astype('f')
@lru_cache(170)
def stock(i,j):
    return cast(mono(i,j))
@lru_cache(10)
def walls(key):
    n='HFXWEABCR'.index(key);tail=[.68,.55,.48,.84,1.12,.992,.432,1.328,.797][n]
    return cast(room(14+n,tail))
@lru_cache(6)
def musiccue(k):
    s,data=wread(sc/(k+'.wav'))
    return cast(data.astype('f')/32768)
def regions(k):
    al=[]
    for q in qs(k):
        code=q['music']
        if not al or al[-1][0]!=code:al.append([code,q['start'],q['end']])
        else:al[-1][2]=q['end']
    return al
def db_envelope():
    return {'M01':-7.6,'M02':-13,'M03':-13.75,'M04':-11.86,'M05':-12.037,'M06':-10.243,'M07':-13.31,'M08':-11.172,'M09':-7.621}
def mus(k):
    ctl=db_envelope();d=buf(k+'mus')
    log=[];hit=defaultdict(int)
    for code,a,b in regions(k):
        length=b-a
        if code=='M00':
            log.append([sl(a),sl(b),a,b,length,code,'留空','','','']);continue
        base=musiccue(code);end=N(length)
        target=d[N(a):N(b)]
        blen=len(base)
        g=db(ctl[code])
        phase=hit[code];hit[code]+=1
        wanted=0 if code in ('M01','M09')else [0,.25,.5,.1875][phase%4]
        if code=='M06'and a in (1598,2066):wanted=0 if a==1598 else .3333
        n=round(wanted*blen);pi=n;mix=N(3.36);u=0
        while u<end:
            take=min(blen-n,end-u);layer=base[n:n+take].copy()
            if u:
                layer[:mix]*=np.sqrt(np.linspace(0.,1.,mix,dtype='f')[:,None])
                target[u:u+mix]*=np.sqrt(np.linspace(1.,0.,mix,dtype='f')[:,None])
            target[u:u+take]+=layer*g
            n=0;u+=take
            if u<end:u-=mix
        ease=N(.186 if length<=12 else .974)
        release=N(.224 if length<=12 else .732 if code in ('M01','M06')else 2.914)
        target[:ease]*=np.sin(np.linspace(0,np.pi/2,ease,dtype='f')[:,None])**2
        target[-release:]*=np.cos(np.linspace(0,np.pi/2,release,dtype='f')[:,None])**2
        log.append([sl(a),sl(b),a,b,length,code,MUS[code[-1]],round(pi/SR,4),ctl[code],round(max(0,end-(blen-pi))/(blen-mix),4)])
    d.flush()
    csvfile(G/(k+'_配乐接点.csv'),['起','止','起秒','止秒','段长','曲号','曲名','入点秒','乐轨修整 dB','重叠续播圈数'],log)
    print('M',k,len(log),flush=True)
    del d
def floor(k):
    d=buf(k+'air')
    r=np.random.default_rng(77315 if k=='A'else 63417)
    # Shared spaces have the same noise source for both subjective listeners.
    sets=[]
    for q in qs(k):
        if not sets or sets[-1][0]!=q['zone']:sets.append([q['zone'],q['start'],q['end']])
        else:sets[-1][2]=q['end']
    level={'H':-42,'F':-45,'X':-43.3,'W':-44.7,'E':-45.28,'A':-46,'B':-47.8,'C':-48.2,'R':-43.71}
    for zid,a,b in sets:
        z='HFXWEABCR'.index(zid)
        r=np.random.default_rng(23000+a+z*99)
        for t0 in range(a,b,27):
            l=max(0,t0-1.63);d1=min(4200,min(t0+27,b)+1.61);length=d1-l
            t=time(length,SR)
            def hiss(lo,hi):return setr(Filter(r.standard_normal(len(t),dtype='f'),lo,hi))
            pair=hiss(66+z*6,151+z*17)
            env=window(t,0,length,2.837,3.156)*curve(t,.287,r,.743,1.23)
            wind=curve(t,.437,r,.61,1.09)
            for j in (0,1):
                y=(hiss(56+z*4,121+z*8)*.68+pair*.43+.544*hiss(190+z*21,323+z*32)+.237*hiss(511,1058+z*100))*wind
                y+=.073*hiss(1336,4945)
                y+=.223*np.sin((l%1+t)*tau*(49.+z%3)+.167*j)+.091*np.sin(tau*(l%1+t)*100+.313*j)
                y+=.239*freq(t,69.281+z*.86)*curve(t,.2,r)
                m=level[zid] if l<3928 else -53.64
                d[N(l):N(l)+len(y),j]+=db(m)*y*env
    d.flush();del d
    print('ROOMS',k,len(sets),flush=True)
def process_sound(src,player,key,at,zone,ix,short):
    # Head bearing and changing distance, including in the turns of W and R.
    ts=np.arange(0,len(src)+4096,4096)
    dn,front,pan0=listen(player,at+ts/SR,key)
    sample=np.arange(len(src),dtype='f')
    def interp(a):return np.interp(sample,ts,a).astype('f')
    gain=interp(np.clip((2.35/(dn+.423))**.63,.552,1.214))
    pan1=interp(pan0*.862)
    fr=interp(front)
    level=[0,-23,-19,-21,-20,-22,-21,-24,-20,-20,-22,-27,-22,-21,-18,-21,-20,-23,-18,-21,-24,-22,-23,-18,-26,-18,-21,-19,-22,-20,-20,-20,-22,-20,-25,-19,-21,-23,-24,-25,-24][ix]
    if ix in(17,10,34,15):level-=2.25
    boost=min(db(level)/rms(src),db(-7.31 if ix not in (2,4,14,18,23,25,27,35)else -5.113)/peak(src))
    src=src*boost
    if short:
        src=src.copy()
        roomend=N(short)
        src[roomend:]=0
        samplecount=min(roomend,N(.087))
        if samplecount:src[roomend-samplecount:roomend]*=np.linspace(1,0,samplecount,dtype='f')
    dull=Filter(src,63,2928,2)
    y=np.zeros((len(src),2),dtype='f')
    back=.351*(1-fr)
    for i,p in enumerate((-1,1)):
        dist=np.maximum(-p*pan1,0)
        damp=.631*dist+back*(1-.631*dist)
        v=src*(1-damp)+dull*damp
        yd=np.interp(sample-16*dist,sample,v,left=0,right=0)
        y[:,i]=yd*np.sqrt((1+p*pan1)*.5)*gain
    if ix not in(38,21):
        imp=walls(zone)
        direct=Filter(src,85,6887)
        bv=(np.clip(.105*dn[0]+.021,.198,.462)*.897) if ix not in(1,7,20,11)else .144
        for z in(0,1):
            echo=S.oaconvolve(direct,imp[:,z])
            if len(echo)>len(y):y=np.pad(y,((0,len(echo)-len(y)),(0,0)))
            y[:len(echo),z]+=echo*bv
    return y,[round(float(x),4)for x in (dn[0],front[0],pan0[0],dn[-2],front[-2],pan0[-2],todb(peak(y)))]
def spot(k):
    player='P1'if k=='A'else'P4'
    d=buf(k+'fx')
    calls=[(q,f)for q in qs(k)for f in q['sounds']]
    log=[]
    for seq,(q,f) in enumerate(calls):
        ix=int(f['id'][1:]);at=f['at']
        key=speaker(q,at,f['id'])
        assert key in P,(key,f)
        alt=1+(at*27+ix*2+(at//4))%4
        if ix in(3,4,6,10,25,34,38,40):alt=1
        src=stock(ix,alt)
        short=None
        for q2,f2 in calls[seq+1:seq+10]:
            rest=f2['at']-at
            if rest<=0:continue
            if rest>=len(src)/SR:break
            if f2['id']in (f['id'],'F38')or ix==11 and f2['id']=='F21':
                short=rest;break
        y,params=process_sound(src,player,key,at,q['zone'],ix,short)
        lay(d,y,at,fs=SR)
        log.append([seq+1,at,sl(at),q['id'],player,f['id'],f['name'],alt,key,short or round(len(src)/SR,4),*params])
    d.flush();del d
    csvfile(G/(k+'_拟音落点.csv'),['次','秒','分秒','段','听者','音效','名称','遍','主点','干声秒','距离 m','前向','右向','末距离','末前向','末右向','双声道峰 dBFS'],log)
    print('SPOT',k,len(calls),flush=True)
def plays(k):
    return sorted([d for q in qs(k) for d in q['lines']],key=lambda r:r['at'])
def mask(k,kind='line'):
    a=np.ones(N(4200)//320,dtype='f')
    t=np.arange(len(a),dtype='f')/100
    for r in plays(k):
        lo,hi=r['at'],r['at']+r['seconds']
        a*=1.-(.324 if kind=='fx'else .539)*window(t,lo-.425,hi+.774,.425,.774)
    for q in qs(k):
        for f in q['sounds']:
            if f['id']=='F38':
                s=f['at'];a*=1-(.975 if kind=='fx'else .89)*window(t,s+.16,s+(2.24 if s!=4194 else 8),.193,.464)
    if kind=='fx':a*=window(t,0,4196.9,.164,1.713)
    else:a*=window(t,0,4195.723,.006,2.126)
    return a
def master(k):
    stems=[buf(k+tag,'r')for tag in ('mus','air','fx')]
    out=buf(k+'master')
    g1,g2=mask(k),mask(k,'fx')
    log=[];p=0;energy=0;n=0
    for a in range(0,dur,20):
        for i in (a,a+10):
            slc=slice(N(i),N(i+10));span=(N(10)//320)
            r=np.arange(N(10),dtype='f')/320
            w=np.arange(span+1)
            def gain(v):
                g=v[i*100:i*100+len(w)];return np.interp(r,w[:len(g)],g).astype('f')[:,None]
            x=stems[0][slc]*gain(g1)+stems[1][slc]*gain(g2)+stems[2][slc]*gain(g2)
            m=(.689*np.tanh(1.973*x)).astype('f')
            assert np.isfinite(m).all()
            out[slc]=m
            log.append([sl(i),i,todb(peak(m)),todb(rms(m)),*[todb(rms(y[slc]))for y in stems]])
            p=max(peak(m),p);n+=1;energy+=rms(m)**2
    out.flush()
    csvfile(G/(k+'_分段电平.csv'),['起','秒','混音峰值','混音有效值','音乐有效值','环境有效值','拟音有效值'],log)
    print('MIX',k,'PEAK',todb(p),'RMS',todb(np.sqrt(energy/n)),flush=True)
def raw(f):return ['-f','f32le','-ar',str(SR),'-ac','2','-i',str(f)]
def deliver(k):
    dst=G/f'七十分钟_{k}.m4a'
    sp.run(['ffmpeg','-nostdin','-v','error','-y',*raw(sc/(k+'master.pcm')),'-map','0:a','-c:a','aac','-b:a','112k','-movflags','faststart','-metadata','title=十二号站 · '+k+' 路排练声场','-metadata','album=十二号站 第二版',str(dst)],check=True)
    assert 1e7<dst.stat().st_size<8.e7
    print(k,'PRINT',dst.stat().st_size,flush=True)
def vtime(t):
    m,s=divmod(int(round(t*1000)),60000);h,m=divmod(m,60)
    return f'{h:02d}:{m:02d}:{s//1000:02d}.{s%1000:03d}'
def captions(k):
    for code,lines in [('对词',[(r['at'],r['at']+r['seconds'],r['voice']+' · '+r['text']) for r in plays(k)]),('场记',[(q['start'],q['end'],q['title']+'\n'+q['player']) for q in qs(k)])]:
        path=G/f'{k}_{code}.vtt'
        path.write_text('WEBVTT\n\n'+'\n\n'.join(f'{i+1}\n{vtime(a)} --> {vtime(b)}\n{s}'for i,(a,b,s)in enumerate(lines))+'\n')
def make(k):
    import sys
    for func in (mus,floor,spot,master,captions,deliver):
        if len(sys.argv)<=2 or func.__name__ in sys.argv[2:]:func(k)
if __name__=='__main__':
    import sys
    for label in sys.argv[1]if len(sys.argv)>1 else'AB':make(label)
