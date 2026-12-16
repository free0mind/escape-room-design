"""Original score, foley and lossless timing conform for the partner presentation.
All times are part of the same 48 kHz production. No speech generation.
"""
from reelplan import *
import sys,subprocess as sp,math
sys.path.insert(0,str(ROOT/'production/scripts'))
from sound import Sound,HZ,rms,peak,eqnoise,tms,env,decay,hz,tone
import numpy as np
from scipy.io import wavfile
S=WORK/'sound'
def n(t):return round(t*HZ)
def segment(path,at,d):
    # Decode from zero. Seeking into long AAC stems can change their first sample.
    p=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-af',f'atrim=start_sample={n(at)}:end_sample={n(at+d)}','-ac','2','-ar','48000','-f','f32le','-'])
    x=np.frombuffer(p,'<f4').reshape(-1,2).copy()
    if len(x)<n(d) and n(d)-len(x)<1024:x=np.pad(x,((0,n(d)-len(x)),(0,0)))
    assert len(x)==n(d),(path,len(x),n(d))
    return x
def taper(x,left=.015,right=.035):
    for s,t in [(x,left),(x[::-1],right)]:
        m=n(t);s[:m]*=np.linspace(0,1,m,dtype='f')[:,None]
    return x
def lufs(x):
    # Meter only. No recoding, sub-frame time shifts or dynamics processing here.
    p=sp.run(['ffmpeg','-v','info','-nostats','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=np.ascontiguousarray(x,dtype='f').tobytes(),capture_output=True,check=True)
    c=p.stderr.decode().rsplit('Summary:',1)[-1]
    return [float(re.search(t+r':\s+([-.\d]+)',c).group(1)) for t in ['I','Peak','LRA']]
def setlevel(x,tgt):
    L,P,_=lufs(x)
    x*=10**(min(tgt-L,-2.4-P)/20)
    return x
def ink(h,at,g=.13,p=0):
    h.strike(at,395,g,p,'tap',.105)
    h.strike(at+.042,625,.42*g,p,'tap',.083)
def air(h,at,d=.56,v=.12,pan=(-.44,.53)):
    t=tms(d)
    noise=eqnoise(h.rng,len(t),112,987)+eqnoise(h.rng,len(t),1267,4100)*.31
    h.add(at,noise*env(t,d*.72,d*.28),v,pan)
def shutter(h,at,power=.8):
    air(h,at-.43,.53,.143*power)
    h.scrape(at-.273,.37,.118*power,(-.36,.26),305,-1)
    for j in range(3):h.strike(at-.149+.048*j,490-49*j,.092*power,-.5+j*.39,'metal',.42)
    h.hit(at,.38*power,.02,55,.71)
# Common theme in D. A rising fifth, then a deliberately late last note.
HARM=[(26,33,41,52,57), (22,29,41,50,57), (24,31,38,52,55), (21,28,40,49,55),
      (26,33,41,50,57), (29,36,45,52,60), (24,31,43,52,55), (22,29,38,48,53)]
def phrase(h,at,ch,d=4,v=.73,mel=0,beat=0):
    low,root,body,top,shine=HARM[ch%8]
    h.note(at-.16,d+.78,low,.119*v,.03,'bass')
    h.note(at+.06,d+.81,body,.094*v,-.36 if ch%2 else .33,'bow')
    h.note(at+.37,d+.39,top,.078*v,.41 if ch%2 else -.5,'air')
    if ch%3!=0:h.note(at+.74,d-.35,root,.057*v,.2 if ch%2 else -.21,'bow')
    if beat:
        for i,step in enumerate(([0,3,6,8,11,14] if beat==1 else [0,2,3,5,6,8,10,11,14,15])):
            sub=at+d*step/16
            volume=v*(.092 if step%4==0 else .061)*(1 if beat==1 else .88)
            h.note(sub,.57,(root,low+12,body,body+7,body,root+12)[i%6],volume,(i%3-1)*.32,'pulse')
            if i%2:h.strike(sub,350+17*step,.018*v,.41*(-1)**i,'tap',.173)
        h.hit(at,.17*v,0,52,.47)
        h.hit(at+.5*d,.071*v,0,62,.35)
    if mel:
        melody=[(),((0,top+12),(6,shine+12),(10,body+24),(15,top+12)),((1,top+12),(10,shine+12)),
                ((0,62),(6,69),(9,65),(14,64)),((0,62),(2,57),(8,53),(15,52))][mel]
        for j,(step,p)in enumerate(melody):
            start=at+step*d/16
            h.note(start,3.34,p,(.111 if not j else .079)*v,(-1)**j*.24,'keys')
            h.note(start+.04,2.48,p+12,.021*v,(-1)**(j+1)*.48,'glass')
def buttons(h,origin):
    for key in CAPTURES:
        for j,meta in enumerate(take(key)):
            if meta.get('pulse')!=0:continue
            start=F[key]/FPS-origin+j/FPS
            if -.01<=start<=h.dur-.1:
                x=meta['cursor'][0]/1440
                ink(h,start,.07 if key!='desk' else .099,x*.84-.42)
def overture():
    h=Sound(24,603)
    h.wind(-.4,10.3,.116,(-.85,.59),74,1754,.179)
    h.wind(7.48,15.32,.063,(.61,-.38),89,706,.098)
    h.sand(.08,5.38,.061,56)
    h.hit(.094,.365,0,46,.93)
    h.rain(.39,.13,-.46,.965,True)
    h.strike(.69,294,.191,.32,'bell',2.91)
    phrase(h,.2,0,5.82,.9,3)
    # Technical drawings, then the view from the other side of the shutter.
    for j,q in enumerate([6,10,14,18]):phrase(h,q,[1,2,4,5][j],4,.99,[1,0,3,2][j],1 if j<2 else 2)
    for a in (6,14,21.5):shutter(h,a,.96)
    for a in (8.45,10.91,15.64,17.48,19.36):
        ink(h,a,.122,math.sin(a)*.32);air(h,a-.236,.329,.044)
    h.strike(11.29,182,.117,.42,'tin',1.7)
    h.note(21.56,2.47,38,.13,0,'bow');h.note(21.57,2.35,62,.088,.23,'glass')
    h.wind(21.12,2.92,.132,(-.23,.39),66,862,.318)
    h.clean();h.room(.27,.635);h.taper(.124,.583);h.limit(-21.5,.79)
    return setlevel(h.data,-19.9)
def entry():
    h=Sound(27,125)
    h.wind(0,26.8,.068,(-.36,.19),143,1304,.18)
    h.rain(.15,.135,-.37,.74,True);h.hit(.071,.212,0,54,.62)
    for i in range(6):
        phrase(h,4*i,[0,4,1,2,3,6][i],4,.81,[3,2,0,1,2,0][i],[0,1,1,1,2,2][i])
    for a in (19.5,22,24):air(h,a-.13,.31,.047)
    h.note(24,2.92,38,.13,.17,'bow');h.note(24.05,2.65,52,.12,-.21,'keys')
    h.strike(24.43,179,.114,.36,'tin',1.03)
    shutter(h,4,.47);buttons(h,204)
    h.clean();h.room(.23,.49);h.taper(.079,.517);h.limit(-22.4,.79)
    return setlevel(h.data,-22.2)
def walkthrough():
    h=Sound(64.5,346)
    seq=[0,1,5,2,0,4,1,3,2,6,0,1,3,4,2,3]
    for i,ch in enumerate(seq):
        at=i*4
        phrase(h,at,ch,4,.83,[3,0,1,2,3,1,0,2,1,3,1,2,0,2,0,4][i],[2,2,1,1,1,0,1,1,1,2,2,1,1,1,2,1][i])
    for i in range(4):h.wind(16*i-.1,16.74,.052,(-.36,.36),94,849,.19)
    for t in (245.69,247.31,249.14,250.77,266.9,268.98,271.86,273.19,277.08,286,288.5):
        air(h,t-245-.188,.416,.048)
    # A subtle drive texture under the two interactive cutaways.
    for a,d in [(296,4.8),(302.75,4.25)]:
        h.hum(a-245,d,83,.029,(-.32,.32),139)
        h.scrape(a-245+.081,.571,.045,(-.2,.35),183,-1)
        for j in range(4):h.strike(a-245+j*.37,232-12*j,.027,.16,'tap',.091)
    buttons(h,245)
    h.clean();h.room(.23,.449);h.taper(.19,.64);h.limit(-22.5,.8)
    return setlevel(h.data,-22.45)
def library():
    h=Sound(40,1142)
    h.wind(-.2,19.78,.065,(-.5,.38),101,998,.14)
    h.wind(18.9,21.16,.073,(.53,-.24),72,1267,.185)
    for i,ch in enumerate((4,1,2,0,5,2,3,1,2,0)):
        phrase(h,i*4,ch,4,.91,[0,1,2,3,1,0,2,3,1,0][i],[1,1,1,2,2,2,2,1,1,0][i])
    h.hit(.03,.28,0,46,.83)
    for a in range(2,13,2):
        air(h,a-.161,.29,.051);ink(h,a,.127,.29*(-1)**(a//2))
    shutter(h,14,.52)
    h.rain(30.96,.126,-.28,1.045,True)
    shutter(h,35,.92)
    h.note(35.05,4.41,38,.19,-.12,'bow')
    for i,(dt,pitch) in enumerate([(0,62),(.81,69),(1.37,65),(2.0,64),(2.84,62)]):
        h.note(35+dt,3.11,pitch,.123,[.32,-.43][i%2],'keys')
    h.clean();h.room(.28,.72);h.taper(.068,1.21);h.limit(-22,.802)
    return setlevel(h.data,-20.4)
def mix():
    x=np.zeros((n(360),2),np.float32);report=[]
    def drop(a,b,z,key):
        assert len(z)==n(b-a),(a,b,len(z))
        x[n(a):n(b)]=z
        value=lufs(z)
        print(f'{a}–{b}',key, value,flush=True)
        report.append(dict(start=a,stop=b,id=key,LUFS=value[0],peak_dBTP=value[1],LRA=value[2]))
    drop(0,24,overture(),'overture')
    drop(24,204,segment(FILM,0,180),'original')
    drop(204,231,entry(),'home')
    # A is continuously live for 14 s across three independent user interfaces.
    a=segment(SITE/'06_素材/排演声场/A.m4a',191,14)
    g=np.interp(np.arange(n(14))/HZ,[0,.37,.95,8.3,8.91,14],[5,5,10,10,3.55,3.55])
    a*=10**(g[:,None]/20)
    drop(231,245,taper(a,.018,.064),'A_191.000')
    drop(245,309.5,walkthrough(),'tour')
    for k,at,src in [('M03',309.5,7.5),('M06',314.75,22.5)]:
        u=segment(next((SITE/'06_素材/声音').glob(k+'*.m4a')),src,5.25)
        drop(at,at+5.25,setlevel(taper(u,.018,.057),-20.25),k)
    drop(320,360,library(),'files')
    assert np.max(abs(x))<.89
    (S/'levels.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    wavfile.write(S/'partner.wav',HZ,x)
if __name__=='__main__':mix()
