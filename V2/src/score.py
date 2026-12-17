
"""Music for Station 12. All notation in quarter pulses, articulations in
performed seconds. Instrument synthesis uses only oscillators, noise, filters
and a generated room response. Separate MIDI parts describe the played pitches."""
from noises import *
import struct,math
from scipy.fft import next_fast_len
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

program=dict(hammer=0,box=10,glass=14,felt=4,bow=42,viola=41,chord=48,vent=95,reed=71,
             pipe=73,organ=19,low=43,thump=116,clock=115,brass=60,snap=45,wire=8,slash=119)
mov=[
 ('M00','留空',0,0,'不铺音乐，拟音与必要的口令照常进行。'),
 ('M01','交班',77,22,'金属衣扣领拍。第四把起落迟到半拍，最后一尺停在排风里。'),
 ('M02','压差',120,32,'低音 D 背着升降轮。二遍起把尖的部分让给风沙，三拍仍在转。'),
 ('M03','没挂断',96,24,'六个空小节把听筒留出来。两个泛音从一头移到另一头。'),
 ('M04','底片',112,32,'不对称的拨片，一根低弦离开后，音高和记录尺同时移位。'),
 ('M05','小床',104,26,'门外听见的短旋律。相同乐句逐次多一枚音钉，各少一个伴奏音。'),
 ('M06','回风',101,36,'隔网有第二只重物。三下、三下、两下，偶尔从中间剪掉一轮。'),
 ('M07','三脚架',118,30,'装上相机以后，第一次上下两个声部都把四个音弹全。'),
 ('M08','两道铁板',123,32,'隔着八度的两个长音渐近。门板落下前低声部停住。'),
 ('M09','多拍一张',270,90,'左窗六拍，右窗隔一拍回答。末段回到家用机，最后一个 D 在高音区，留出照片停住的时间。'),
 ('S01','站窗以南',180,60,'主题介绍片。每六秒两小节，出井前回到第一声。'),
 ('S02','一格',30,12,'竖版预告。只用衣扣、走带音、两枚音钉和井舱。'),
 ('S03','工作灯',96,32,'演示用。比观众版多一层木框，给翻页和拖动留空。')]
modekeys=['D','A','E♭','D']
notes={
 'd': (38,45,50,53,57,64), 'a':(33,45,52,57,60,62),'b':(34,41,50,53,57,60),
 'g':(31,43,50,55,58,65), 'f':(41,48,53,57,60,67), 'e':(39,46,50,55,58,62),
 'o':(36,43,48,52,55,62), 's':(33,40,49,52,58,64), 'n':(38,45,51,56,57,63),
 'u':(38,45,50,55,57,64),'k':(38,41,48,53,57,62),'r':(38,44,50,51,57,62)}
def room(seed,tail):
    r=np.random.default_rng(1067+seed*158)
    size=round(rate*tail)
    t=time(tail)
    def ear(j):
        layer=air(t,110,6500,r)*np.exp(-t*12/tail)*.48 + air(t,58,3400,r)*np.exp(-t*7/tail)+air(t,280,1300,r)*np.exp(-t*5/tail)*.41
        layer*=sstep(t,.019,.02)
        for v in [.025,.041,.057,.063,.079,.1,.138,.153,.22]:
            i=int((v+r.uniform(-.008,.008))*rate)
            layer[i]+=r.choice([-1,1])*r.uniform(3.,8.)*np.exp(-v*4/tail)
        layer=layer/np.sqrt(np.sum(layer*layer))
        return layer.astype('f')
    return np.stack([ear(0),ear(1)],axis=-1)
def fileout(dst,pcmarr,title,album='十二号站 · 原创配乐',abr='224k',sr=rate):
    opts=['-compression_level','7','-sample_fmt','s16']if dst.suffix=='.flac'else(['-c:a','aac','-b:a',abr,'-movflags','faststart']if dst.suffix=='.m4a'else['-c:a','pcm_s24le'])
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0','-metadata','title='+title,'-metadata','album='+album,*opts,str(dst)]
    sp.run(cmd,input=np.ascontiguousarray(pcmarr,dtype='f').tobytes(),check=True)
def envelope(t,a,d,r=.25):
    return window(t,.0002,d,a,min(d*.7,r))
def epoch(f):
    return math.floor(.5+rate*f)
def partials(t,f,p,seed=0.):
    acc=0.
    for n,l,a in p:
        phase=(seed+n*.221)*pi
        acc+=np.sin(tau*n*f*t+phase)*l*np.exp(-t/a)
    return acc
def note(inst,m,d,seed):
    r=np.random.default_rng(416+seed*20093+int(m*981)+len(inst)*779)
    f=tone(m)
    d=max(d,.072)
    def rnd(a=1):return r.uniform(-a,a)
    def periodic(slow,fast,a):return a*freq(t,slow)+.4*a*freq(t,fast)
    def init(l):
        return time(l)
    if inst in ('box','glass','felt','hammer','wire'):
        a,b,c,e,det,no={
           'box':(.78,1.53,.152,.66,.0019,.052),
           'felt':(1.45,1.38,.038,.98,.0013,.031),
           'hammer':(1.21,1.51,.177,.87,.0022,.086),
           'glass':(2.36,2.18,.213,1.51,.0026,.022),
           'wire':(.282,1.32,.158,.51,.0062,.152)}[inst]
        length=min(a*6.5,d+e*2.6)
        t=init(length);y=np.zeros_like(t);f*=1+rnd(.00092)
        modes={'box':[1,2.745,5.418,9.053,1.997,1.006],
           'glass':[1,2.073,3.961,5.212,7.44,1.007],
           'wire':[1,2.07,4.168,5.145,1.51,2.984],
           'felt':[1,2.0003,3.0018,4.013,5.0194,6.08],
           'hammer':[1,2.0012,3.008,4.021,5.04,6.094]}[inst]
        for j,n in enumerate(modes):
            if n*f>=11200:continue
            val=1. if j==0 else (c*(4 if inst in ('hammer','wire')else 1.62)/j**.97 if j!=5 or inst not in ('box','glass')else .141)
            if j==1 and inst=='felt':val=.231
            if j==2 and inst in ('felt','hammer'):val*=1.433
            y+=np.sin(tau*(f*n*t+(.17+j*.051)*np.exp(-t*137))+rnd(.24))*val*np.exp(-t*(1+j*.54)/(a*(310/f)**.19))
            if j<2:
                y+=np.sin(tau*f*n*(1+det*(1 if j==0 else -1))*t+rnd(.5))*val*.37*np.exp(-t*(1.4+j*.751)/a)
        y+=air(t,200,6410 if inst!='felt'else 1900,r)*np.exp(-t/.018)*no*1.4
        y+=air(t,117,371,r)*np.exp(-t/.049)*no*.684
        y*=(1-.91*rise(t,d,.33*e))*envelope(t,.0027 if inst!='felt'else .009,length,e*.72)
    elif inst in ('bow','viola','chord','low','brass','reed','pipe','vent','organ'):
        a,rel,vib,slow,body,breath={
          'bow':(.43,.79,.0029,.893,.64,.043),
          'viola':(.218,1.15,.0047,1.06,.56,.031),
          'chord':(1.52,1.92,.0022,.641,.32,.021),
          'low':(.183,.812,.0012,.518,.395,.009),
          'brass':(.645,.79,.0014,.94,.495,.035),
          'reed':(.163,.564,.0018,.603,.54,.092),
          'pipe':(.151,.765,.0012,.956,.286,.163),
          'vent':(1.44,2.31,.0014,.278,.32,.236),
          'organ':(.72,1.13,.00041,.23,.318,.004)
        }[inst]
        a=min(a,d*.61)
        t=init(d+rel)
        light=curve(t,1.85,r,.741,1.163)
        f0=f*(1.+vib*(.141+freq(t,4.29+rnd(.72))+.78*freq(t,slow+rnd(.078))+curve(t,7,r,-.125,.125)))
        phase=np.cumsum(f0,dtype='d')*(tau/rate)
        phase=phase.astype('f')
        y=np.zeros_like(t);shad=np.zeros_like(t)
        for j in range(1,11):
            if f*j>8000:continue
            gain=1. if j==1 else body/(j-1)**1.29
            if inst=='chord':gain*=1/j**.21
            if inst=='reed'and j%2==0:gain*=.075
            if inst=='brass'and j>2:gain*=1.5
            if inst=='pipe'and j>2:gain*=.512
            if inst in ('low','organ','vent') and j>4:continue
            layer=np.sin(phase*j+rnd(2.571))*gain
            if inst in ('bow','chord','low','viola','vent')and j<4:
                layer+=np.sin(phase*(1+rnd(.005))*j+rnd(1.88))*gain*.58
            if j<3:y+=layer
            else:shad+=layer
        noise=air(t,166,4331 if inst!='vent'else 604,r)*breath
        y=y*(.62+.217*light)+shad*light*light+noise*(.611+.47*freq(t,3.617))
        y*=envelope(t,a,d+rel,rel+.04)*(.851+.214*freq(t,slow*.62)*light+.079*freq(t,4.185))
    else:
        if inst=='snap':
            t=init(1.38)
            y=partials(t,f,[(1,1,.197),(2,.411,.153),(1.99,.341,.19),(4,.219,.12),(5.19,.157,.069)])+.081*air(t,1137,9642,r)*np.exp(-t/.022)
        elif inst=='thump':
            t=init(2.32)
            t0=.006+r.uniform(.011,.035)
            y=np.sin(tau*f*(t-.041*np.exp(-t/t0)))*np.exp(-t/.346)+np.sin(tau*f*1.603*t+rnd())*.511*np.exp(-t/.21)
            y+=.219*air(t,163,2147,r)*np.exp(-t/.044)+.532*air(t,43,161,r)*np.exp(-t/.281)
            y=np.tanh(y*1.185)
        elif inst=='clock':
            t=init(.741)
            y=partials(t,f,[(1,.731,.068),(1.37,.768,.041),(2.04,.431,.072),(3.49,.221,.044)],rnd())
            y+=.247*air(t,1193,5155,r)*np.exp(-t/.022)
        else:
            t=init(d+.644)
            y=air(t,356,5602,r)*.172+air(t,121,381,r)*.358+osc(t,f*(1+.518*rise(t,0,d)))*.253
            y*=envelope(t,d*.974,d+.642,.637)
        y=shape(y,.00086 if inst!='thump'else .006,.113)
    a=peak(y)
    assert a>1e-6
    # Percussive parts carry their own accents, sustained instruments have lower velocity.
    return (y/a).astype('f')
def vlq(n):
    n=max(0,int(n));v=bytes([n&127]);n>>=7
    while n:
        v=bytes([(n&127)|128])+v;n>>=7
    return v
def trackbody(events):
    old=0;parts=[]
    for when,evt in sorted(events,key=lambda a:a[0]):
        parts += [vlq(when-old),evt]
        old=when
    data=b''.join(parts)+b'\0\xff\x2f\0'
    return b'MTrk'+struct.pack('>I',len(data))+data
def midi(dst,play,bpm):
    ticks=960
    def stamp(t):return max(0,int(t*bpm*ticks/60+.5))
    beds=defaultdict(list)
    tempo=round(60e6/bpm)
    tracks=[trackbody([(0,b'\xff\x51\x03'+struct.pack('>I',tempo)[1:]),(0,b'\xff\x58\x04\x04\x02\x18\x08')])]
    for u,inst,m,d,g,p,*_ in play:beds[inst].append((stamp(u),int(m),max(24,stamp(d)),round(108*g**.461),min(127,round(64+63*p))))
    ports=list(range(9))+list(range(10,16))
    for j,(name,rows)in enumerate(beds.items()):
        ch=ports[j%len(ports)]
        evt=[(0,bytes([255,3,len(name)])+name.encode()),(0,bytes([255,33,1,j//len(ports)])),(0,bytes([192+ch,program[name]])),(0,bytes([176+ch,10,round(np.mean([r[4]for r in rows]))]))]
        ends=defaultdict(int)
        for t,m,d,g,p in sorted(rows,reverse=True):
            off=min(t+d,ends[m]-1)if ends[m]>t+1 else t+d
            ends[m]=t
            evt.extend([(t,bytes([144+ch,m,min(127,max(1,g))])),(off,bytes([128+ch,m,0]))])
        tracks.append(trackbody(evt))
    dst.write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),ticks)+b''.join(tracks))

# Reversible song. Each version has its own harmonic rhythm and accents.
mel=[
 [(0,62,1.44),(2,69,.82),(3,63,.81),(4,62,2.91)],
 [(.12,65,1.79),(2.1,67,.85),(3,69,1.57),(5,64,1.128),(6.48,62,1.12)],
 [(0,74,1.64),(1.83,72,1.26),(3.58,69,2.32),(6.49,65,.68),(7.1,67,.69)],
 [(0,65,1.82),(2,62,1.45),(4.35,61,1.57),(6.1,64,1.03)],
 [(0,62,3.02),(3.94,57,2.36),(6.17,58,.79),(7,60,.74)],
 [(0,62,1.5),(1.78,65,.941),(3.09,69,1.61),(5.06,67,.86),(6.02,64,1.41)],
 [(.54,67,.77),(1.39,69,1.17),(3.1,72,1.44),(4.52,74,2.67)],
 [(.026,69,1.17),(1.64,64,1.193),(3.08,65,2.917),(6.23,62,1.61)],
 [(0,62,4.12),(4.4,57,1.02),(5.91,60,.91),(6.86,62,.91)],
 [(0,62,1.48),(2,69,.71),(3,64,.91),(4,62,3.72)]]
class Song:
    def __init__(self,index):
        self.index=index
        self.id,self.name,self.length,self.bars,self.desc=mov[index]
        self.beat=self.length/(self.bars*4)
        self.bpm=60/self.beat
        self.label=self.id+'_'+self.name
        self.play=[]
        self.r=np.random.default_rng(44067+3397*index)
    def n(self,t,i,m,d,g,p=0,delay=0):
        u=t*self.beat+delay
        if u>=self.length-.109 or d<.037 or g<.002:return
        self.play.append((max(0,u),i,round(m),d*self.beat,g,p,int(self.r.integers(0,3))))
    def beds(self,bar,ch,bars=2,heat=.75,da='chord',bass='low',thin=0):
        a=notes[ch];s=4*bar;dur=4*bars
        self.n(s,bass,a[0],dur*.981,heat*.406,-.064)
        if thin<3:self.n(s+.133,da,a[2],dur*1.03,heat*.231,.364)
        if thin<2:self.n(s+.361,da,a[4],dur*.901,heat*.229,-.473)
        if thin<1:self.n(s+.543,'vent'if self.index in (1,3,4,6)else 'bow',a[3],dur*.936,heat*.111,-.131)
    def phrase(self,bar,j=0,i='felt',g=.52,up=0,p=.15,r=1,limit=30):
        for k,(start,m,d)in enumerate(mel[j][:limit]):
            self.n(4*bar+start*r,i,m+up,d*r,g*(1-.098*(k%3)),p,self.r.normal(0,.018))
    def key(self,bar,ch,g=.63,style=0,guest='felt',end=True):
        a=notes[ch]
        if style==0:w=[(0,0,3),(.117,2,2.1),(1.39,3,1.4),(2,4,1.44),(3.414,3,.72)]
        elif style==1:w=[(0,1,2.6),(.46,2,2),(1.01,4,2.3),(2.091,3,1.3),(2.874,1,1.08)]
        elif style==2:w=[(0,0,2.7),(.443,1,1.9),(2.057,3,1.3),(2.184,4,1.74)]
        elif style==3:w=[(0,0,3.6),(.307,2,2.1),(2.995,4,1.3)]
        else:w=[(0,1,3.7),(1.896,2,.91),(2.117,3,2.6)]
        for start,j,d in w:
            if not end and start>1.94:break
            self.n(4*bar+start,guest,a[j],d,g*(.542-.035*j)*self.r.uniform(.919,1.098),-.62+j*.141,self.r.normal(0,.013))
    def beatgrid(self,b,g=.4,beatset=0):
        n=self.n;t=4*b
        seq=[(0,1.49,3.00,3.5),(0,.76,2.5),(0,1.51,2.974),(0,2.,3.743),(0,1.771,2.02,3.5)][beatset%5]
        for j,off in enumerate(seq):
            n(t+off,'thump',26 if not j else [31,33,38,29][j%4],.62,g*(1 if not j else .514),0)
            if j>0:n(t+off+.022,'clock',50+j*4,.32,g*.614,-.396 if j==1 else .27)
        if beatset%2==0:
            n(t+2.08,'snap',50,.52,g*.517,-.294)
            n(t+.745,'wire',74,.43,g*.174,.43)
    def scene(self):
        n=self.n;r=self.r;i=self.index
        if i==1:
            for j,ch in enumerate('dddnnrerunn'):
                self.beds(j*2,ch,2,.45+.041*j,'vent',thin=1 if j<6 else 0)
            for j in range(4):
                a=1+21*j+(.49 if j==3 else 0)
                stop=[2,2,3,4][j]
                for z in range(stop):
                    s=a+z*3.364
                    n(s,'thump',26+z,1.17,.417+.046*j)
                    n(s+.047,'wire',[50,57,51,50][z],1.41,.641,.514-.312*z)
                    n(s+1.57,'clock',62-z,.513,.174,-.34)
                if j:
                    n(a+3.36,'bow',50-(j%2),10,.183,.412)
                    n(a+2.35,'chord',62+j%2,11,.148,-.51)
            for v,w in [(18,69),(52,63),(78,62)]:n(v,'glass',w,5,.214,-.18)
            for v in [18,39,57,71]:n(v,'slash',35,2.82,.258 if v<71 else .53,.23)
            n(75,'low',26,8,.446);n(77,'bow',51,7,.259)
        elif i==2:
            for j,ch in enumerate('ddunebdarngdnrsu'):
                self.beds(2*j,ch,2,[.7,.43,.618,.65,.75,.893,.782,.71][j%8],thin=[0,1,2,0][j%4])
                t=j*8
                for off,m,amp in [(0,38,.414),(1.5,45,.223),(3,50,.193),(5.021,45,.216),(6.583,39,.128)]:
                    if not(j in [4,7,12,15]and off>1.9):n(t+off,'snap',m,.52,amp,.347 if off==1.5 else-.218)
                if j%5 in [0,2,4] and j<15:n(t+.13,'thump',26,1.12,.313)
                if j%4==1:n(t-.573,'wire',62+j%3,1.83,.176,.48)
                if j in [3,9,10,14]:n(t-1.997,'slash',33,1.788,.182)
                if j in (1,10,14):self.phrase(j*2,0,'glass',.144,limit=2 if j==1 else 4)
                if j in (4,5,6,12):n(t+1.471,'brass',39 if j%2 else 38,5.5,.16,.39)
        elif i==3:
            for j,ch in enumerate('duuendbngnud'):
                self.beds(j*2,ch,2,[.76,.533,.482,.513][j%4],da='organ',bass='vent',thin=2 if j%3 else 1)
                t=j*8;pan0=.64*np.sin(j*1.54)
                if j not in (2,3,8):
                    n(t+.091,'glass',69 if j%3!=0 else 70,4.536,.231,pan0)
                    n(t+1.413,'glass',62,3.769,.113,-pan0)
                    n(t+1.51,'felt',50,4,.173)
                if j%3==1:n(t+3.5,'reed',62,7,.086,-.33)
                if j in(3,7,9):
                    n(t+4,'low',33,4.11,.151,-.11)
                    n(t+5.57,'felt',51,1,.235,.378)
                    n(t+6.33,'felt',50,1.38,.275,.151)
        elif i==4:
            for j,ch in enumerate('dnrrerebsrnnredd'):
                self.beds(j*2,ch,2,[.662,.813,.61,.512][j%4],'bow',thin=1 if j<10 else 0)
                t=j*8
                for z,l in enumerate([0,.537,1.41,2.76,3.98,4.536,6.237,7.057]):
                    pitch=[38,62,45,38,39,51,50,62][z]+(1 if j in(5,6,11,12)and z%2==0 else 0)
                    if j in [2,9,13]and z>3:break
                    n(t+l,'clock'if z in(0,1,4,7)else 'snap',pitch,.394,.318 if z in(0,4)else .177,(-1)**z*.34,r.uniform(-.009,.009))
                if j%4==0:n(t+.214,'wire',62,2.314,.29,.321)
                if j in [6,9,10,12]:
                    n(t+2.6,'brass',39,4.34,.176,-.347)
                    n(t+3.1,'bow',51,4.84,.157,.354)
                if j in [0,5,11,14]:n(t+1.,'thump',26,.813,.413)
        elif i==5:
            for j,ch in enumerate('dkbgdausdbfokgbasodgubdadu'):
                a=.63 if j<8 else .755 if j<18 else .522
                self.beds(j,ch,1,.44*a,'chord',thin=1+(j%3==1))
                if j not in (2,13,15,24):self.key(j,ch,a,(j+2)%4 if j<12 else 3)
            for j,m in enumerate([0,0,1,4,5,6,7,0,8,2,7,9]):
                self.phrase(2*j+.23,m,'box'if j not in (3,5,9,11)else 'felt',.378 if j<6 else .421,12 if j not in (3,5,9,11) else 0,.33 if j%4 else .117,limit=2 if j==0 else 3 if j==1 else 9)
                if j in [6,7,10]:self.phrase(2*j+.3,m,'viola',.087,-12,-.411)
            self.phrase(24.13,9,'glass',.216,12,limit=1)
        elif i==6:
            for j,ch in enumerate('nrdenrnnedregnrnru'):
                v=[.66,.521,.734,.681,.817,.35][j%6]
                t=j*8
                self.beds(j*2,ch,2,v,'bow',thin=1)
                for k in range(2):
                    if j%6==5 or j==3 and k==1:continue
                    self.beatgrid(j*2+k,v*(.633 if j%4==1 else .512),2 if not k else (0 if j%2 else 1))
                if j%3==0:
                    n(t,'brass',38,5.753,.246,-.11);n(t+.263,'bow',51,4.37,.158,.311)
                    n(t+5.26,'slash',29,2.389,.199,-.26)
                if j%4==3:
                    n(t+3.91,'hammer',62,3.13,.31,.534)
                    n(t+4.308,'hammer',63,2.897,.281,-.541)
                if j%6 in(0,2,4):
                    for z,d in enumerate([0,1.51,3,4,5.514,7.031]):
                        n(t+d,'wire',[38,50,45][z%3],.387,.182,.393 if z<3 else -.393)
                    n(t+1.386,'chord',56,9,.082)
        elif i==7:
            for j,ch in enumerate('dugkfbaduboeusdaboefgbsddnbgud'):
                self.beds(j,ch,1,.527,'chord',bass='low',thin=1)
                if j not in (0,3,4,9,21,28,29):self.key(j,ch,.573,3 if j%3==1 else 2,'felt',end=j%2==0)
                if j in [8,9,18,19,25,26]:
                    n(j*4+.122,'clock',49,.32,.182,-.48)
                    n(j*4+1.76,'clock',59,.343,.135,.58)
                    n(j*4+3,'snap',45,.72,.223,-.23)
            for j in [1,7,12,18,23]:
                self.phrase(j,[0,0,9,0,9][[1,7,12,18,23].index(j)],'box',.317,12,p=.352)
                self.phrase(j+.363,0,'felt',.355,0,p=-.242)
                if j in [12,18]:
                    self.phrase(j+.14,0,'pipe',.075,0,p=.227)
                    self.phrase(j+.5,0,'bow',.086,-12,p=-.43)
            self.phrase(26,7,'felt',.287)
            n(115,'glass',74,4,.212,.44)

        elif i==8:
            for j,ch in enumerate('ddnbguasgebodnuu'):
                t=j*8
                self.beds(j*2,ch,2,[.73,.837,.641,.566][j%4],thin=1)
                if j<14:
                    n(t+1.73,'thump',26,.71,.352 if j%3 else .524)
                    n(t+5.61,'thump',38,.71,.281 if j%3 else .34)
                if j in (1,4,7,9,14):n(t,'glass',69,4,.139,-.531)
                n(t+.142,'viola',[62,62,60,62,65,64,65,67,69,70,69,67,65,63,62,62][j],7.18,.121,.371)
                if j<14:n(t+.236,'bow',[38,39,38,41,43,45,45,46,50,51,52,53,56,57,57,62][j],7.68,.167,-.513)
                if 9<j<15:self.key(j*2,ch,.533,4,'felt')
            self.phrase(5,0,'felt',.35)
            self.phrase(24,9,'box',.253,12)
            self.phrase(28,9,'felt',.326,0)
        elif i==9:
            # 90 bars of 4/4 in ten blocks of 27 s, left window then right.
            for k,part in enumerate(['ddurunbdd','dnrugebbu','dnekogbed','nrengrsnd','ubgfoegds','kkbgoabud','dugbdfuos','dbogfbgsd','ufkbbfgud','gboaddduu']):
                for j,ch in enumerate(part):
                    bar=9*k+j;t=4*bar
                    if bar>=87:continue
                    amp=[.53,.55,.626,.821,.753,.667,.417,.544,.711,.434][k]
                    if j%2==0 and j<8:self.beds(bar,ch,2,amp,'chord',thin=1 if k in(5,6,7,9)else 0)
                    if k in(1,2,4,5,6,7,8,9):
                        self.key(bar,ch,amp*1.094,3 if k==1 or k==5 or k==9 else (j+2)%4,'felt',end=j!=8)
                    if k==3 and j<8:
                        self.beatgrid(bar,.276,2)
                        n(t+2.8,'bow',50+j%2,4.78,.145,-.221)
                    if k in (0,1,2,3,4)and j%3==0:
                        n(t+.12,'thump',26,1.3,.299)
                        n(t+.986,'glass',62,4.316,.117,-.59 if k<4 else .57)
                    if k in (6,7,8)and j in [1,2,5,6]:
                        n(t+.443,'snap',notes[ch][1],.731,.193,.433)
                b=9*k
                if k==0:
                    self.phrase(b+1,0,'glass',.195,0,-.44,1.51)
                    self.phrase(b+5,0,'bow',.153,-12,-.24,1.,2)
                if k==1:
                    self.phrase(b+.5,0,'viola',.119,0,-.37,1.78)
                    self.phrase(b+5,0,'box',.227,12,-.24,1.01,2)
                if k==2:
                    self.phrase(b+.47,0,'box',.372,12,-.41)
                    self.phrase(b+2.56,2,'viola',.136,-12,-.473)
                    self.phrase(b+5.32,0,'bow',.194,-12,-.116,1.38)
                if k==3:
                    self.phrase(b+1,0,'viola',.193,-12,-.271,1.43)
                    self.phrase(b+4,0,'reed',.133,0,.31,1.66)
                    n(4*b+25,'brass',38,10,.279,-.251)
                if k==4:
                    self.phrase(b+.04,4,'felt',.451,0,.41,1.18)
                    self.phrase(b+3.03,1,'viola',.138,0,.464)
                    self.phrase(b+5.33,3,'viola',.137,0,.364,1.218)
                if k==5:
                    self.phrase(b+.03,0,'viola',.126,-12,.314,1.393)
                    self.phrase(b+.25,0,'felt',.353,0,.314,1.393)
                    self.phrase(b+4,9,'box',.233,12,-.371,1.113)
                    self.phrase(b+4.25,9,'felt',.313,0,.241,1.114)
                    n(4*b+28.11,'low',38,6.4,.263)
                if k in (6,7,8):
                    for j,m in enumerate({6:[9,1,4,5],7:[9,2,6,7],8:[2,1,6,9]}[k]):
                        self.phrase(b+j*2+.26,m,'box'if k<8 else 'hammer',.347 if k<8 else .292,12 if k<8 else 0,.263)
                        if k in(7,8):self.phrase(b+j*2+.32,m,'viola',.126,-12,-.33)
                        if k==8:self.phrase(b+j*2+.27,m,'box',.184,12,.536)
                if k==9:
                    self.phrase(b+.122,7,'felt',.479,0,.186,1.19)
                    self.phrase(b+2.75,9,'box',.363,12,-.19,1.037)
                    self.phrase(b+3,9,'felt',.291,0,.186,1.037)
                    n(4*b+23.3,'glass',74,5.017,.204,.07)
        elif i in (10,12):
            guide=('durndbgu','defgbasu','dukrdgru','eggdnrus','dugbdoae','bnrdeggu','ufkbfgsu','dbod')
            for j,ch in enumerate(''.join(guide)):
                if j>=self.bars:break
                t=j*4
                block=j//8
                gain=([.653,.736,.778,.827,.686,.89,.82,.572][block]if i==10 else .596)
                self.beds(j,ch,1,gain,'chord',thin=1 if j%4==0 else 0)
                if i==12 or block in (0,1,4,6,7):self.key(j,ch,gain,([3,1,2,0][j%4]),'felt')
                if i==12 or block in (1,2,3,4,5,6)or j in(3,4,6,7):
                    if j%8!=7 or i==12:self.beatgrid(j,.294 if i==12 else gain*(.647 if block in(2,3,5)else .473),j%3)
                    for u,m in enumerate([0,1,3,1,2,1]):
                        n(t+[0,.764,1.52,2,2.76,3.499][u],'snap',notes[ch][m],.397,gain*(.367 if u%2==0 else .246),-.412+u*.164)
                    if i==10 and block in [2,3,5]:
                        n(t+.018,'bow',notes[ch][2],2.817,.202,-.418)
                        n(t+.227,'brass',notes[ch][0],3.501,.161,.219)
                        n(t+3,'wire',notes[ch][2]+12,.531,.271,.22)
                if j%8==7 and j<self.bars-1:n(t+.421,'slash',38,3.51,.243 if i==10 else .149,.251)
                if j%8==0:n(t,'thump',26,1.2,.442)
                if j%4==0:
                    m=[0,4,9,2,0,3,0,4,5,7,0,1,2,6,9][j//4]
                    self.phrase(j+.128,m,'box'if i==10 else 'glass',.309 if i==10 else .207,12 if block not in (2,3,5)else 0,.353)
                    if i==10:
                        self.phrase(j+2.053,[0,9,1,6,3,4,0,0,6,2,7,0,1,7,9][j//4],'viola',.112 if block==0 else .172, -12 if j%8==0 else 0,-.343)
                        if block in [1,5,6]:self.phrase(j+2.082,6 if block==6 else 7,'hammer',.214,0,.211)
                if i==10 and j in(0,6,12,24,32,40,48,56):n(t+.017,'wire',62,1.79,.371,-.23)
        else:
            for j,ch in enumerate('drrndeunbndd'):
                self.beds(j,ch,1,.829,'bow',thin=1)
                if j not in(0,3,11):
                    self.beatgrid(j,.451+.021*j,j%3)
                if j in(0,3,5,9):
                    n(j*4,'wire',50,1.91,.564,-.363)
                    n(j*4+.093,'thump',26,1.67,.671)
                if j in(1,4,7):n(j*4,'slash',38,3.66,.376,.13)
            self.phrase(0,0,'glass',.366,0)
            self.phrase(3,0,'reed',.177,-12)
            self.phrase(6,0,'hammer',.346,0)
            self.phrase(9,0,'box',.462,12)
        self.play.sort()
    def compose(self):
        self.scene()
        self.play.sort()
        out=np.zeros((self.length*rate,2),dtype='f')
        keys={};summ=[]
        for sec,inst,m,d,g,p,seed in self.play:
            # A small memo for repeated short articulations
            k=(inst,m,round(d,3),seed)
            if k not in keys:
                sound=note(*k)
                if len(sound)<96000:keys[k]=sound
            else:sound=keys[k]
            lay(out,sound,sec,g,p)
            summ.append([round(sec,4),inst,m,round(d,4),round(g,5),round(p,5)])
        keys.clear()
        # Delay a little of the other side before the chamber.
        width=.285 if self.index in(1,2,6,10,11,12)else .374
        ir=room(self.index,3.1 if self.index in(1,6,10,11,12)else 4.89)
        for j in [0,1]:
            echo=out[:,j]+np.roll(out[:,1-j],int(rate*(.029+j*.012)))*.19
            wet=S.oaconvolve(echo,ir[:,j])[:len(out)]
            out[:,j]+=width*wet
        out=band(out,31.,16100.,2)
        scale=1/max(1.38,peak(out)*.74)
        out=np.tanh(out*scale)
        out*=min(db(-19.3)/rms(out),db(-1.67)/peak(out))
        out=shape(out,.033 if self.index not in (2,3,6,7,8,9,12)else .517,1.94 if self.index!=9 else 4.)
        assert np.isfinite(out).all()and peak(out)<.861
        title=self.id+'  '+self.name
        folder=ST/'分谱';folder.mkdir(exist_ok=True)
        midi(folder/(self.label+'.mid'),self.play,self.bpm)
        csvfile(folder/(self.label+'.csv'),['起秒','声部','MIDI 音高','时值秒','振幅','声像'],summ)
        wwrite(sc/(self.id+'.wav'),rate,pcm(out))
        fileout(ST/(self.label+'.flac'),out,title)
        fileout(sc/(self.label+'.m4a'),out,title)
        report=[self.id,self.name,self.length,self.bars,round(self.bpm,4),len(summ),todb(peak(out)),todb(rms(out)),self.desc]
        savej(sc/(self.id+'.json'),report)
        print(report,flush=True)
def recap():
    allt=[['M00','留空','随段','','',0,'','',mov[0][-1]]]
    for code,*_ in mov[1:]:
        if (sc/(code+'.json')).is_file():allt.append(json.loads((sc/(code+'.json')).read_text()))
    csvfile(ST/'曲目表.csv',['号','曲名','秒','小节','四分音符 BPM','落音','峰值 dBFS','有效值 dBFS','配器'],allt)
if __name__=='__main__':
    import sys
    for i in list(map(int,sys.argv[1:]))or [5,1,10,9,2,3,4,6,7,8,11,12]:
        Song(i).compose()
    recap()
