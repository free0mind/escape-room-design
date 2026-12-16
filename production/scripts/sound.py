"""Original synthesized timbres and location foley. No imported sound or voices.
Stereo 48 kHz, floating point in production. The stage manager owns the real timing.
"""
import math,json,sys,subprocess,os,random,gc
import numpy as np
from scipy import signal as sig
from scipy.io import wavfile
from plan import BASE,BUILD,DEPT
from pathlib import Path
from score import table,rows,music,mm
HZ=48000;TAU=2*np.pi
A=BUILD/'audio';A.mkdir(parents=True,exist_ok=True)
out=DEPT['06']/'声音';out.mkdir(parents=True,exist_ok=True)
def run(args):subprocess.run(args,check=True)
def tms(seconds):return np.arange(round(seconds*HZ),dtype=np.float32)/np.float32(HZ)
def hz(m):return 440*2**((m-69)/12)
def peak(x):return max(float(abs(x).max()),1e-7)
def rms(x):return float(np.sqrt(np.mean(np.square(x))))+1e-8
def eqnoise(rng,n,lo,hi):
    key=sig.butter(2,[lo,hi],btype='bandpass',output='sos',fs=HZ)
    z=sig.sosfilt(key,rng.standard_normal(n,dtype=np.float32)).astype('f')
    return z/(rms(z)*3.4)
def env(t,a=.002,r=.05):
    return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/r)
def tone(t,f):return np.sin(t*(f*TAU))
def curves(t,pts):
    return np.interp(t,[x for x,y in pts],[y for x,y in pts]).astype('f')
def organic(t,frequency,drift=3):
    return TAU*frequency*t+.00041*frequency*(tone(t,drift)+.34*tone(t,drift*1.52))
def decay(t,l):return np.exp(-t/max(.001,l))
def instrument(t,f,kind,rng):
    if kind=='keys':
        wave=np.zeros_like(t)
        for ratio,level,tau in [(1,.68,1.51),(2.002,.28,.97),(2.999,.19,.59),(4.021,.09,.39),(7.223,.04,.14),(9,.016,.075)]:
            wave+=tone(t,f*ratio)*level*decay(t,tau)
        wave+=tone(t,f*.997)*decay(t,1.33)*.36
        wave+=eqnoise(rng,len(t),450,1890)*decay(t,.029)*.102
        return wave*env(t,.006,.4)
    if kind=='bow':
        x=organic(t,f,4.61)
        wave=np.zeros_like(t)
        for j,l in enumerate((1,.44,.23,.16,.083,.044,.025,.015)):
            wave+=np.sin((j+1)*x+rng.random()*2.1)*l
        rub=eqnoise(rng,len(t),910,1811)*.035*env(t,.07,.43)
        trem=.83+.17*tone(t,.33+rng.random()*.067)
        return ((.55*wave+.43*tone(t,1.0039*f))*trem+rub)*env(t,min(.83,t[-1]*.36),min(1.6,t[-1]*.46))
    if kind=='pulse':
        return (tone(t,f)+.26*tone(t,f*2.002)+.046*tone(t,f*5.01))*decay(t,.155)*env(t,.012,.08)
    if kind=='glass':
        return (tone(t,f)+.22*tone(t,f*2.754)+.19*tone(t,f*3.966))*env(t,.026,.4)*decay(t,1.83)
    if kind=='air':
        x=organic(t,f,1.1)
        return (.48*np.sin(x)+.24*np.sin(2*x)+.13*np.sin(x*.99)+.19*tone(t,f*1.011))*env(t,.60,1.68)
    if kind=='bass':
        x=organic(t,f,.63)
        return (.73*np.sin(x)+.3*np.sin(x*2)+.09*np.sin(x*3))*env(t,.25,.65)
    raise ValueError(kind)
class Sound:
    def __init__(self,dur,seed=12,buffer=None):
        self.dur=dur;self.data=np.zeros((round(dur*HZ),2),np.float32) if buffer is None else buffer
        self.rng=np.random.default_rng(seed)
    def add(self,start,x,vol=1,pan=0):
        lo=round(start*HZ);end=min(len(self.data),lo+len(x));a=max(0,lo)
        if end<=a:return
        x=x[a-lo:end-lo]
        if x.ndim==2:
            self.data[a:end]+=x*vol;return
        if isinstance(pan,tuple):
            pan=np.linspace(*pan,len(x),dtype=np.float32)
            l=np.sqrt((1-pan)*.5);r=np.sqrt((1+pan)*.5)
        else:
            l=math.sqrt((1-pan)*.5);r=math.sqrt((1+pan)*.5)
        self.data[a:end,0]+=x*(l*vol);self.data[a:end,1]+=x*(r*vol)
    def note(self,at,d,midi,vol,pan=0,inst='keys'):
        t=tms(d);self.add(at,instrument(t,hz(midi),inst,self.rng),vol,pan)
    def wind(self,at,d,vol=.18,pan=0,lo=57,hi=569,rate=.22,ar=None):
        t=tms(d)
        for q in (-1,1):
            phase=self.rng.random()*2
            zz=eqnoise(self.rng,len(t),lo,hi)
            zz*=.57+.29*np.sin(t*TAU*rate+phase)+.11*tone(t,rate*2.61)
            zz*=env(t,*(ar or (min(.59,d/3),min(.85,d/3))))
            self.add(at,zz,vol,pan if isinstance(pan,tuple) else .71*pan+.28*q)
    def strike(self,at,f=185,vol=.5,pan=0,kind='metal',d=1.56):
        t=tms(d)
        shapes={
          'metal':[(1,.39,.35),(1.527,.28,.14),(2.35,.19,.34),(4.13,.23,.15),(6.95,.15,.08),(9.27,.05,.043)],
          'bowl':[(1,.37,.23),(1.024,.15,.21),(1.866,.24,.16),(3.564,.2,.123),(4.31,.16,.114),(6.33,.07,.023)],
          'tin':[(1,.32,.34),(1.82,.40,.51),(2.14,.14,.34),(3.47,.11,.21),(4.1,.13,.22),(7.14,.1,.14)],
          'tap':[(1,.55,.028),(3.39,.26,.02),(4.2,.1,.047)],
          'bell':[(1,.64,.48),(1.008,.35,.62),(2.641,.126,.56),(3.86,.13,.49),(5.4,.07,.63)]}
        wave=np.zeros_like(t)
        for ratio,lev,ds in shapes[kind]:
            wave+=tone(t,f*ratio)*lev*decay(t,ds)
        wave+=eqnoise(self.rng,len(t),833,7140)*decay(t,.015)*.56
        self.add(at,wave*env(t,.0016,.097),vol,pan)
    def hit(self,at,vol=.7,pan=0,deep=53,width=1):
        t=tms(1.8*width)
        wave=np.sin(TAU*(t*deep+2*(1-decay(t,.043))))*decay(t,.237*width)
        wave+=eqnoise(self.rng,len(t),117,544)*decay(t,.119*width)*1.45+.19*tone(t,deep*2.91)*decay(t,.155*width)
        self.add(at,wave*env(t,.005,.153),vol,pan)
    def hum(self,at,d,f=48,vol=.12,pan=0,end=None,attack=.4,release=.36):
        t=tms(d);end=f if end is None else end
        # Analytically integrated linear sweep and a little motor wow.
        ph=TAU*(t*f+t*t*(end-f)/d*.5)+.036*tone(t,3.4)
        z=(.58*np.sin(ph)+.28*np.sin(2.007*ph)+.1*np.sin(5*ph)+.08*np.sin(8.05*ph)+.036*np.sin(12.97*ph))
        z*=.87+.082*tone(t,2.26)+.051*tone(t,11.13)
        z+=eqnoise(self.rng,len(t),430,790)*.16
        self.add(at,z*env(t,attack,release),vol,pan)
    def scrape(self,at,d,vol=.35,pan=0,f=290,dir=1):
        t=tms(d)
        ph=TAU*(f*t+(f*.137*dir)*t*t/d)+.46*tone(t,8.9)+.17*tone(t,3.43)
        z=(eqnoise(self.rng,len(t),158,2554)*.73+eqnoise(self.rng,len(t),100,587)*.44+.09*np.sin(ph)+.058*np.sin(ph*3.75))
        z*=.56+.21*tone(t,4.22)+.14*tone(t,12.1)+.078*tone(t,38)
        self.add(at,z*env(t,.092,.207),vol,pan)
    def radio(self,at,d,vol=.29,pan=-.3):
        self.strike(at,534,vol*.57,pan,'tap',.18)
        self.wind(at+.035,d,vol,pan,677,3740,.91,(.019,.04))
        t=tms(.126);self.add(at+d-.021,tone(t,1130)*env(t,.004,.03),vol*.29,pan)
        self.strike(at+d+.109,341,vol*.74,pan,'tap',.19)
    def breath(self,at,d,vol=.3,pan=0,helmet=False):
        t=tms(d);o=self.rng
        inhale=eqnoise(o,len(t),212 if helmet else 112,1340)
        inhale+=eqnoise(o,len(t),119,328)*.63
        if helmet:
            inhale+=.36*eqnoise(o,len(t),778,840)+.072*np.sin(organic(t,87,2.4))
        else:inhale+=.33*eqnoise(o,len(t),1730,3340)+.14*np.sin(organic(t,79,6.1))
        t0=t/d
        inhale*=curves(t0,[(0,0),(.08,.11),(.29,.88),(.38,.32),(.47,.01),(.52,.039),(.65,1),(.8,.62),(1,0)])
        inhale*=.87+.04*tone(t,19)+.09*tone(t,4.4)
        self.add(at,inhale,vol,pan)
    def rain(self,at,vol=.46,pan=.29,scale=1,answer=True,reverse=False):
        # Two sparse taps, three in quick succession, a run of drops. The palm lands late.
        times=(0,.468,1.116,1.315,1.477,1.98,2.123,2.274,2.381,2.488,2.645)
        for i,p in enumerate(times):
            v=[.91,.75,.93,.79,.68,.65,.71,.8,.59,.61,.48][i]
            fr=483 if i%3 else 507
            self.strike(at+p*scale,fr*(.933 if reverse else 1)+self.rng.uniform(-7,7),vol*v,pan,'bowl',.81)
        if answer:self.thunder(at+scale*3.845,vol*1.36,-pan)
    def thunder(self,at,vol=.69,pan=-.17):
        self.strike(at,179,vol*.61,pan,'bowl',1.19)
        self.hit(at+.036,vol*.76,pan,72,.83)
        self.wind(at+.047,.98,vol*.72,pan,82,229,.44,(.029,.62))
    def sand(self,at,d,vol=.28,count=45):
        for j in range(count):
            t=tms(.13);fr=self.rng.uniform(520,2709)
            q=eqnoise(self.rng,len(t),564,6924)*.63+.3*tone(t,fr)
            self.add(at+self.rng.uniform(.03,d-.15),q*decay(t,self.rng.uniform(.004,.012))*env(t,.00075,.021),self.rng.uniform(.081,1)*vol,self.rng.uniform(-.84,.81))
    def room(self,strength=.26,dec=.41):
        # Early wall returns, then a band-limited diffuse impulse. Kept stereo.
        a=self.data
        for ch in [1,0]:
            t=tms(dec*2.28)
            ir=eqnoise(self.rng,len(t),101,4490)*decay(t,dec*.47)*env(t,.031,.043)
            ir=ir/(math.sqrt((ir**2).sum())+1e-7)
            for i,j in ((.0121,.34),(.029,.28),(.0348,.24),(.071,.13),(.114,-.114),(.194,.085)):
                n=round((i+.0008*ch)*HZ)
                if n<len(ir):ir[n]=j
            y=sig.oaconvolve(a[:,ch],ir,mode='full')[:len(a)]
            a[:,ch]+=y*strength
    def taper(self,a=.027,r=.26):
        for j,d in enumerate([a,r]):
            n=min(len(self.data),int(d*HZ))
            if n:
                seg=self.data[:n] if j==0 else self.data[-n:][::-1]
                seg*=np.linspace(0,1,n,dtype='f')[:,None]
    def clean(self):
        self.data=sig.sosfilt(sig.butter(2,33,'highpass',fs=HZ,output='sos'),self.data,axis=0).astype('f')
    def limit(self,db=-23,p=.89):
        x=self.data;gain=min(10**(db/20)/rms(x),2.1/peak(x))
        x*=gain;np.tanh(x/p,out=x);x*=p
    def write(self,file):
        wavfile.write(str(file),HZ,np.int16(np.clip(self.data,-.998,.998)*32760))
def audio_encode(path,target,rate='192k'):
    run(['ffmpeg','-hide_banner','-y','-loglevel','error','-i',str(path),'-vn','-c:a','aac','-b:a',rate,'-movflags','+faststart',str(target)])
def loadwav(path):
    sr,q=wavfile.read(str(path));assert sr==HZ
    return q.astype('f')/32768
def make_clip(n):
    h=Sound(10,1200+n);w=h.wind;hit=h.hit;cl=h.strike;hum=h.hum
    w(0,10,.17,-.05,47,237,.235,(.018,.21))
    w(0,10,.057,0,210,2212,.192,(.018,.16))
    if n==1:
        w(0,7.4,.25,(-.85,.14),102,549,.34)
        h.sand(.1,3.7,.103,22);h.radio(.34,.43,.16,-.77)
        h.breath(.85,2.39,.28,.28);h.scrape(2.41,1.73,.24,(.65,.25),466,-1)
        cl(3.89,189,.21,.16,'tin');h.breath(3.59,1.35,.45,(.68,.08))
        hit(4.535,.64,.05,61);h.scrape(4.56,1.16,.55,(.04,.82),248,1)
        cl(4.97,148,.69,.36);hit(5.59,.88,.7,55,1.38)
        cl(5.74,196,.42,.62,'metal');h.sand(5.55,1.91,.15)
        hit(7.64,.46,.86,82);cl(7.72,237,.33,.88,'tap')
        h.breath(7.68,2.29,.22,-.44)
    if n==2:
        hum(0,9.84,49,.27,(-.21,.44),84);w(.42,9.42,.26,0,117,2116,.19)
        for j in range(12):
            tt=.25+j*.79;cl(tt,132,.19,(-1)**j*.44,'metal',.72);cl(tt+.14,164,.153,-.23,'tap',.28)
        for at,pan in [(2.57,-.65),(4.49,.72),(6.40,-.44),(8.54,.045)]:
            h.scrape(at-.31,.65,.44,pan,315,-1);hit(at,.56,pan,68,.64)
        h.sand(5,3.21,.235,32);hum(8.48,1.503,138,.129,.1,61,.031,.25)
    if n==3:
        h.radio(.27,.48,.27,.57);hum(.49,2.87,54,.19,-.21,63)
        h.breath(.19,4,.23,-.6,True)
        h.scrape(2.13,1.68,.32,(.65,-.71),192);cl(3.61,189,.34,.21)
        hit(3.83,.51,.39,64);cl(4.17,293,.34,-.18,'tin')
        h.breath(3.61,3.67,.54,(.39,-.21),True);hit(5.62,.42,.1,83)
        cl(6.22,246,.66,-.12,'tin');h.scrape(6.87,.87,.32,-.4,460)
        hum(7.74,1.65,87,.23,.22,58);h.scrape(8.26,1.21,.41,(-.67,.61),173,-1)
        cl(9.51,171,.41,.09)
    if n==4:
        hum(0,3.63,99,.081,-.48,100);h.rain(.61,.36,-.61,1.102,False)
        h.breath(1.54,2.67,.17,-.29);h.scrape(2.92,1.7,.127,.06,657)
        h.thunder(5.826,.63,.15);h.radio(6.09,.22,.13,.82)
        h.breath(6.31,3.62,.25,(.15,.45));hit(8.81,.3,.7,68)
    if n==5:
        hum(0,5.34,46,.29,.09,121);w(.52,4.19,.32,.15,117,1440,.33)
        for i in range(10):cl(.31+.47*i,179,.17+.011*i,.33,'tap',.17)
        h.scrape(3.81,1.025,.27,(.71,-.43),224)
        hit(4.52,.41,-.19,75,.73);cl(4.606,148,.31,-.04,'tin')
        w(5.21,1.31,.6,(-.48,.28),98,1493,.38,(.09,.23));hum(5.31,1.2,133,.24,.3,52,.021,.16)
        hit(6.43,.99,.03,52,1.19);cl(6.50,165,.54,-.21);cl(6.64,343,.36,.26)
        hit(7.59,.325,.24,69);h.scrape(7.94,1.27,.35,.54,166,-1);cl(9.08,131,.31,.151)
    if n==6:
        h.breath(0,3.77,.43,-.58,True);h.breath(.37,3.15,.36,.67)
        cl(.78,263,.37,-.56,'tin');h.scrape(1.18,2.08,.24,(.58,.01),193)
        hit(3.06,.36,-.35,61);w(3.74,1.69,.48,(.74,-.48),118,704,.41)
        hit(5.16,.85,-.17,57);cl(5.22,241,.59,-.47,'tin')
        h.scrape(5.35,1.27,.56,(-.3,-.91),298,-1)
        h.breath(5.91,2.62,.35,(-.32,-.86),True);cl(6.12,267,.41,-.75,'tin')
        hit(6.84,.44,-.8,74);h.breath(7.17,2.74,.22,.33)
    if n==7:
        h.radio(.15,.89,.29,.64);cl(1.42,112,.37,-.19,'metal')
        h.breath(1.44,3.51,.34,(-.94,-.27));h.scrape(2.81,2.35,.143,-.81,244)
        cl(3.64,164,.33,.15,'tap');h.radio(4.11,1.4,.12,.55)
        hit(5.508,.79,-.13,61,.91);h.scrape(5.42,.582,.42,(-.31,.39),320)
        cl(6.14,278,.62,.32,'metal',.61);cl(6.37,565,.39,.36,'tap',.42)
        cl(6.72,233,.28,.43,'tap',.41);h.radio(7.28,.51,.205,.54)
        h.wind(8.13,1.56,.086,.67,205,1405,.38)
    if n==8:
        h.rain(.026,.265,-.54,.86,False);h.breath(.46,2.9,.231,.08)
        h.thunder(4.125,.53,.12);h.scrape(4.59,1.23,.193,(.13,.76),341,-1)
        hit(5.883,.421,.67,73,.51);hum(5.98,3.53,55,.269,(-.55,.07),137,.22,.23)
        for j in (-1,1):
            h.scrape(6.22+j*.067,2.97,.374,(j*.89,j*.06),162+j*12)
        cl(8.61,172,.28,-.53);hit(9.33,.79,.01,57,1.15);cl(9.44,174,.43,.12,'metal')
    h.room(.25 if n!=4 else .32,.43 if n!=4 else .31)
    h.clean();h.taper(.14,.24 if n!=8 else .125);h.limit(-21.7,.859)
    h.write(A/('pov%02d.wav'%n))
    print('FOLEY',n,'rms',round(20*math.log10(rms(h.data)),2),'peak',round(peak(h.data),3),flush=True)


# Station 12 leitmotif. Keep semitone pressure in low strings, reserve the high two-three rain pattern.
def music_preview(k):
    h=Sound(30,309+k)
    note=h.note
    h.wind(-.2,30.16,.074,0,84,590,.082)
    form=[[(26,33,53),(25,38,51),(26,36,50),(26,33,45)],[(26,38,45),(22,34,46),(26,38,45),(27,39,44)],
          [(28,35,47),(28,35,46),(29,36,48),(28,36,48)],[(24,31,50),(24,34,50),(22,29,48),(26,33,45)],
          [(26,33,45),(24,36,44),(25,37,46),(26,38,45)],[(26,33,41),(22,29,45),(29,36,48),(26,33,50)]][k-1]
    for i,(root,body,wing) in enumerate(form):
        start=i*7.5
        note(start-.1,8.43,root,.131,0,'bass')
        note(start+.3,7.42,body,.089,(-1)**i*.42,'bow')
        note(start+.77,6.88,wing,.105,(-1)**(i+1)*.46,'air')
        if k in (1,4):note(start+2.45,4.27,wing+1,.041,.67,'bow')
        if k==1:h.wind(start,6,.109,(-.61,.36),129,1234,.224)
        if k in (2,3,5):
            for j in ([0,1,3,4.5,5,7,9] if k!=3 else [0,1.5,3.5,5,8,8.5]):
                note(start+j*.75,.49,root+12 if j%2==0 else root+19,.096 if j in [0,3,5] else .052,math.sin(j)*.43,'pulse')
                if k==3:h.strike(start+j*.75,330+j*.78,.043,math.cos(j)*.56,'tap',.163)
            if k==5:h.scrape(start+3.27,1.72,.08,(-.6,.76),217,1)
            if k==2:h.hum(start+1,4.83,47,.048,.21,64)
        if k==6:
            for offset,m in [(0,62),(1.5,69),(2.25,65),(4.5,64)]:
                note(start+offset,3.95,m+(0,-2,3,0)[i],.086,.41 if m%2 else -.26,'keys')
    if k==6:h.rain(23.16,.114,-.5,1.08,True)
    h.room(.34,1.034);h.clean();h.taper(1.2,2.49);h.limit(-25.1,.83)
    f=A/('M%02d.wav'%k);h.write(f)
    audio_encode(f,out/('M%02d_%s.m4a'%(k,['逆风','下井','接线','两岸','回升','北闸'][k-1])))
    return f

def make_theme():
    '''60 bars, 80 bpm. 0–90 survey, 90–170 action, 170–180 tail.'''
    h=Sound(180,8012);note=h.note;wind=h.wind;cl=h.strike;hit=h.hit
    chords=[(26,33,41,45,52),(22,29,38,41,48),(24,31,40,43,50),(21,28,37,43,46),
            (26,33,38,41,52),(29,36,41,48,55),(24,31,36,40,48),(22,29,38,45,52)]
    # The long sound of a pressure front leading to the first contact.
    wind(0,20.93,.158,(-.88,.42),67,1486,.126,(.61,2.55))
    h.sand(.4,8.4,.109,84)
    cl(1.02,238,.21,-.41,'tin');cl(2.6,239,.12,.68,'tin')
    hit(3.19,.27,.15,50,1.51)
    note(.15,10.362,26,.247,-.058,'bass');note(1,9.07,38,.176,-.52,'bow')
    note(1.45,6.8,39,.075,.61,'air')
    for st,nn in [(3.09,62),(4.57,69),(5.34,65),(7.64,64),(10.18,57),(13.52,63),(15.18,62),(18.04,50)]:
        note(st,3.48,nn,.17,math.sin(st)*.37,'keys')
    for st,m in [(6,22),(12,24),(18,21)]:note(st-.4,6.93,m,.22,.19,'bass');note(st,.705,m+12,.16,.16,'pulse')
    note(9,6.88,45,.13,.41,'bow');note(15,5.99,46,.161,-.49,'bow')
    h.rain(15.72,.104,-.35,.72,True)
    # Walkthrough. Bass ostinato is only heard at the edges of the cut.
    for i in range(23):
        st=21+3*i
        r,b,c,d,e=chords[(i//2+(1 if i>11 else 0))%8]
        if i%2==0:
            note(st-.19,6.694,r,.225,.012,'bass')
            note(st+.17,5.82,b,.123,-.55,'bow')
            note(st+.49,6.15,e,.108,.51,'air')
            note(st+.033,3.43,r+24,.057,.27,'glass')
        seq=[(0,12,.176),(.75,19,.057),(1.5,24,.121),(2.25,19,.083)]
        if i in (3,7,11,14,21,22):seq=seq[:2]
        for j,nn,v in seq:note(st+j,.642,r+nn,v,.28*math.sin(i+j),'pulse')
        if i in (1,4,9,12,17,20):hit(st,.149,-.11,54,.61)
        if i<12:
            for off,m in [(0,d+12),(1.12,e+12),(2.25,c+12)]:
                if (off==0 or i%4!=3) and i%3!=2:note(st+off+.022,3.5,m,.115,.39*(-1)**i,'keys')
        else:
            for j in (.0,.48,1.61,2.01,2.68):
                cl(st+j,266+24*j,.042,.47*math.cos(j+i),'tap',.29)
            if i%3==0:h.scrape(st+1.56,1.47,.063,(-.62,.44),233,1)
            if i%2:note(st-.57,4.974,c,.16,.53,'bow')
    for st,p in [(22.84,.19),(32.93,-.3),(56.94,.22),(63.95,-.45),(76.73,.14),(83.98,-.37)]:
        cl(st,146,.117,p,'metal');wind(st-.59,.683,.13,(-p,p),154,2313,.42,(.59,.065))
    h.radio(57.12,.28,.076,.52)
    for st,nn in [(65.16,62),(66.69,69),(67.48,65),(69.61,64),(71.18,62),(74.20,51),(79.61,50),(81.07,45),(85.45,57),(86.24,56)]:
        note(st,4.15,nn,.127,.42*math.sin(nn),'keys')
    # Through the window. A sparser, more angular score leaves room for stereo foley.
    for j in range(12):
        st=90+j*6
        r=[26,26,25,24,22,26,24,22,21,25,26,25][j]
        note(st-.27,6.80,r,.146,.02,'bass')
        note(st+.13,6.12,r+12,.096,-.47,'bow')
        if j not in (5,10,11):
            note(st+2.33,3.93,r+25,.069,.55,'air')
            note(st+.72,4.53,r+31,.059,.19,'bow')
        if j in (1,2,3,7,8,9):
            for off in (0,1.5,2.625,3.0,4.125,5.25):
                note(st+off,.515,r+(19 if off%1 else 12),.081,.2*math.sin(st),'pulse')
        if j in (0,3,5):note(st+.163,4.23,r+36,.091,-.4,'keys')
    h.wind(146.96,8.13,.136,(.56,-.71),61,263,.48)
    # Return of the sisters' theme. Mournful third in place of the early semitone.
    note(160.13,10.33,26,.133,-.11,'bass')
    note(161.13,8.34,33,.103,.42,'bow')
    note(168.30,10.70,38,.157,-.05,'air')
    note(169.30,9.52,45,.104,-.44,'bow')
    for t,m,v in [(163.3,57,.083),(164.9,62,.091),(166.49,65,.074),(170.19,62,.194),(171.61,69,.158),(172.41,65,.164),(174.76,64,.144),(176.17,62,.163),(176.26,50,.069)]:
        note(t,3.73,m,v,.37*math.sin(m),'keys')
    h.rain(172.70,.095,.29,.894,True,True)
    wind(169.78,9.5,.162,(.47,-.41),170,1467,.271)
    h.room(.315,.94);h.clean();h.taper(.22,2.33);h.limit(-21.5,.888)
    print('THEME',h.data.shape,'RMS',rms(h.data),'MAX',peak(h.data),flush=True)
    h.write(A/'soundtrack.wav')
    audio_encode(A/'soundtrack.wav',out/'ST12_沙暴里有人听见了雨.m4a','256k')
    return h

def mix_film():
    z=Sound(180,34,loadwav(A/'soundtrack.wav'))
    # envelope ducking around diegetic sound and the cut to the police hat
    t=tms(180);z.data*=curves(t,[(0,1),(88,1.00),(90,.65),(119,.60),(120,.41),(127,.41),(130,.66),(149,.68),(154,.52),(155.5,.1),(159,.08),(160,.53),(167,.54),(169.9,.68),(172,1),(180,1)])[:,None]
    for k in range(8):
        track=loadwav(A/('pov%02d.wav'%(k+1)))
        z.add(90+10*k,track,[.90,.78,.85,.92,.79,.88,.99,.94][k])
    z.radio(2.2,.632,.033,.35)
    z.hum(23,9.61,41,.015,.11,63);z.wind(31.37,2.65,.027,(-.43,.73),160,482,.29)
    z.wind(33,21.45,.017,.15,199,990,.40)
    for tt,f,pan in [(33.42,436,-.52),(37.18,126,.66),(41.34,374,-.28),(45.11,508,.36),(49.18,237,.57),(53.88,263,.14),(71.34,331,.12)]:z.strike(tt,f,.024,pan,'metal')
    z.taper(.052,1.14);z.limit(-20.1,.918);z.write(A/'film.wav')
    print('FILM',z.data.shape,'RMS',rms(z.data),'MAX',peak(z.data),flush=True)
if __name__=='__main__':
    tasks=sys.argv[1:] or ['fx','sample','theme','mix']
    if 'fx' in tasks:
        for i in range(1,9):make_clip(i)
    if 'sample' in tasks:
        for i in range(1,7):make_music=music_preview(i)
    if 'theme' in tasks:make_theme();gc.collect()
    if 'mix' in tasks:mix_film()

