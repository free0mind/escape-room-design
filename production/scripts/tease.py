"""ST12 · The test signal. Original 30 s, 9:16, no narrative reveal.
Run inserts.py -- portrait in Blender first, render.py 1-624 with W=1080 H=1920.
tease.py boards renders type tests from proof images, 'cut' requires all full frames.
"""
import cv2 as cv
import numpy as np
import math,sys,functools
from plan import DEPT,BUILD
from video import subs,check,encode
from trailer import rgb,soft,pulse,word,lettering,patch,logo,inkline,RED,SALT,TEA
from sound import Sound,peak,rms

W,H=1080,1920
T=DEPT['07']/'十二号站_无剧透预告.mp4'
work=BUILD/'spot';work.mkdir(exist_ok=True,parents=True)
audio=work/'signal.wav'
raw=BUILD/'vertical'
titles=[
    (.51,3.62,'2000.04.18　咸海东岸'),
    (4.25,7.76,'明早，他们就要封井。'),
    (8.29,11.78,'都说井下早就没人了。'),
    (13.38,17.64,'昨夜的雨，是谁敲的？'),
    (26.24,29.91,'十二号站　СТАНЦИЯ 12\n沉浸式电影密室　70 分钟　4–7 人　无解谜')]
first_drop=12+2.7-44/24   # frame 357 of the insert / frame 289 of the portrait
def mix():
    z=Sound(30,172012)
    z.sand(0,8.9,.044,54);z.wind(.1,6.28,.19,(-.4,.49),71,463,.33)
    z.hum(.043,3.98,59,.21,-.24,71,.061,.336)
    z.radio(.164,2.04,.076,-.43)
    z.strike(.38,181,.157,-.21,'tap');z.strike(.55,223,.169,.02,'tap')
    z.scrape(.51,3.59,.057,(-.41,.57),118,1)
    z.hum(.537,3.64,422,.032,.2,458,.44,.36)
    for i in range(15):
        t=.49+i*(math.pi*2*.24656/.47/12)
        z.strike(t,632+6*i,.077 if i%3==0 else .035,-.45+i*.049,'tap',.229)
    z.note(.7,5.7,38,.133,-.23,'bow');z.note(2.83,5,45,.102,.41,'air')
    z.hit(3.943,.46,.06,67,.73);z.strike(4.037,764,.173,.22,'metal')
    z.strike(4.129,918,.146,-.04,'metal');z.strike(4.318,1540,.078,.2,'tap')
    for t,m,v,p in [(4.03,62,.141,-.09),(4.51,69,.112,.36),(6.317,68,.093,.153),(6.91,57,.096,-.3),(7.993,50,.177,.04)]:
        z.note(t,3.11,m,v,p,'keys')
    z.note(5.32,6.37,49,.128,-.42,'bow');z.note(7.238,4.78,50,.086,.39,'bow')
    z.wind(6.89,4.93,.096,(-.36,.467),211,1448,.66)
    z.hum(8.009,3.405,48.8,.133,.23,47.31,.093,.183)
    z.strike(8.77,586,.23,-.18,'bell',2.12)
    z.scrape(9.83,1.153,.136,(-.31,.53),394,-1)
    z.strike(11.113,352,.207,.51,'tin');z.strike(11.576,135,.214,-.16,'tap')
    # Keep the empty half second and the reply clear of the strings.
    z.wind(11.346,6.56,.059,(-.57,.37),358,1265,.19)
    z.rain(first_drop,.295,.19,.894,True,True)
    echo=first_drop+.894*3.845
    z.note(echo,3.58,38,.15,.072,'bass')
    z.wind(echo+.12,2.25,.197,(.38,-.54),52,428,.65)
    z.breath(17.36,3.49,.347,-.18,True)
    z.hum(18.254,7.035,47,.138,.19,64,.756,.15)
    z.scrape(18.592,1.856,.123,(-.47,.31),135,1)
    for t,m,d,v,p in [(18.481,37,4.26,.127,-.44),(19.623,45,4.27,.127,.45),(21.217,38,4.46,.198,.19),(21.82,58,3.65,.105,.51),(22.713,57,2.63,.133,-.53),(23.117,70,2.216,.065,.213)]:
        z.note(t,d,m,v,p,'bow')
    z.strike(21.881,263,.264,-.21,'tin',2.24);z.hit(22.04,.39,.024,61)
    z.breath(21.93,3.64,.326,.074,True)
    z.wind(22.31,3.14,.114,.4,167,1341,.521)
    for i,at in enumerate([22.572,23.193,23.752,24.235,24.632,24.913,25.11]):
        z.note(at,.65,38+i*.044,.27+i*.016,.17-i*.056,'pulse')
    z.strike(24.63,178,.249,.031,'metal');z.hit(24.719,.51,.237,48)
    z.scrape(24.605,.96,.21,(.35,-.12),495,-1)
    z.hit(26.171,.592,.026,56,1.07)
    z.strike(26.21,208,.311,-.169,'tin',2.49)
    z.note(26.035,3.17,38,.173,.257,'bass')
    z.note(26.34,2.76,62,.13,-.16,'glass')
    z.wind(26.094,3.47,.084,(.45,-.47),194,654,.4)
    z.strike(28.919,505,.15,.089,'bowl',.96)
    z.room(.197,.46);z.clean();z.taper(.061,.384);z.limit(-21.8,.873)
    z.write(audio)
    print('SPOT / RMS',rms(z.data),'peak',peak(z.data),'reply',echo)
    return audio

def layers():
    X=(np.arange(W,dtype='f')-W*.5)/(W*.75)
    Y=(np.arange(H,dtype='f')-H*.5)/(H*.82)
    mag=X[None,:]**2+Y[:,None]**2
    vig=np.clip(1.039-mag**2*.152,.7,1.)
    bottom=np.exp(-(((np.arange(H,dtype='f')-1426)/229)**2))[:,None]
    return vig,bottom
vig,bottom=layers()
def grad(im,m):
    cv.multiply(im,cv.merge((m,m,m)),dst=im,dtype=cv.CV_8U)
def card(i,t):
    # Dry-transfer main title over the sound of sand. Fine wind streaks run across the lens.
    rand=np.random.default_rng(i+1938)
    x,y=np.meshgrid(np.arange(W,dtype='f')[::5]/W,np.arange(H,dtype='f')[::5]/H)
    glow=np.exp(-(((x-.28)/.73)**2+((y-.38)/.35)**2))*.44
    signal=np.exp(-(((x-.55)/.451)**2+((y-.467)/.3)**2))
    steel=np.array([29,30,24],dtype='f')
    bg=(np.array([7,9,8],dtype='f')+steel*glow[:,:,None]+np.array([4,5,5],dtype='f')*signal[:,:,None])
    im=cv.resize(bg.astype('uint8'),(W,H))
    rd=np.random.default_rng(638)
    for j in range(920):
        p=rd.uniform(0,W+900);q=rd.uniform(0,H)
        s=rd.uniform(.29,1.1)**2
        x=p-s*176*(t-26);y=q+(t-26)*s*47
        cv.line(im,(int(x),int(y)),(int(x+17*s),int(y-3*s)),tuple(int(k*s) for k in [43,55,69]),2 if j%31==0 else 1,cv.LINE_AA)
    im=cv.GaussianBlur(im,(5,5),1.01)
    k=soft((t-26.138)/.192)
    z=logo(794)
    M=np.float32([[1,-.119,round(z.shape[0]*.119)],[0,1,0]])
    z=cv.warpAffine(z,M,(z.shape[1]+round(z.shape[0]*.119),z.shape[0]))
    wordy=766
    # One imperfect shutter registration only on the impact.
    if 26.185<t<26.304:
        z[:55]=np.roll(z[:55],13,axis=1);z[110:132]=np.roll(z[110:132],-11,axis=1)
    patch(im,z,(W-z.shape[1])//2,wordy,k)
    c=soft((t-26.26)/.428)
    word(im,540,wordy+249,'СТАНЦИЯ 12',40,SALT,'sans','c',c,14)
    if c>0:
        inkline(im,140,wordy+249,140+151*c,wordy+249,RED,4)
        inkline(im,940-151*c,wordy+249,940,wordy+249,RED,4)
    word(im,540,wordy-102,'沉浸式电影密室',36,SALT,'cn','c',c,15)
    a=soft((t-26.682)/.473)
    word(im,540,1252,'70 分钟    /    4–7 人    /    无解谜',39,SALT,'cn','c',a,2)
    grad(im,vig*min(soft((t-26.)/.21),soft((30-t)/.263)))
    return im

def edit(i,proof=False):
    t=(i-1)/24
    if i>624:im=card(i,t)
    else:
        f=raw/('%04d.jpg'%i)
        if proof and not f.exists():
            source=min((p for p in (BUILD/'pqc').glob('*.jpg')),key=lambda x:abs(int(x.stem)-i))
            im=cv.resize(cv.imread(str(source)),(W,H))
        else:
            im=cv.imread(str(f));assert im is not None and im.shape==(H,W,3),i
        c=next((j for j,(a,b,txt) in enumerate(titles[:-1]) if a<=t<=b),None)
        k=0
        if c is not None:
            a,z,caption=titles[c];k=pulse(t,a,z,.228)
        power=1. if i<289 or i>432 else .81
        power*=min(soft(t/.36),soft((25.91-t)/.402))
        if 11.43<t<12.18:power*=.16+.84*abs((t-11.887)/(.457 if t<11.887 else .293))**1.02
        if 17.586<t<18.09:power*=.12+.88*abs((t-17.954)/(.368 if t<17.954 else .136))**.751
        grad(im,vig*(1-bottom*k*.694)*power)
        if c==0:
            word(im,540,1347,'2000.04.18',41,TEA,'bold','c',k,6)
            word(im,540,1444,'咸海东岸',62,SALT,'cn','c',k,14)
        elif c is not None:
            # Optical centering leaves the hanging Chinese punctuation beyond the line.
            half=540+28
            word(im,half+2,1428,caption,54,rgb('0c0f10'),'cn','c',.96*k,5)
            word(im,half,1425,caption,54,SALT,'cn','c',k,5)
    rng=np.random.default_rng(i)
    grain=rng.integers(-3,4,(H,W),dtype=np.int8)
    if 5<i<717:cv.add(im,cv.merge((grain,grain,grain)),im,dtype=cv.CV_8U)
    return im
def main():
    subs(T.with_suffix('.srt'),titles)
    if 'mix' in sys.argv or 'cut' in sys.argv:mix()
    if 'boards' in sys.argv:
        for i in [32,128,224,333,481,595,634,676]:
            cv.imwrite(str(work/('%04d.jpg'%i)),edit(i,True))
    if 'cut' in sys.argv:
        assert all((raw/('%04d.jpg'%f)).is_file() for f in range(1,625))
        job=encode(T,30,['-i',audio],'',size=(W,H),crf=16,maxrate='11800k',title='十二号站  /  试音  /  Без спойлеров',input_pipe=True)
        try:
            for i in range(1,721):
                job.stdin.write(edit(i).tobytes())
                if i%96==0:print(i,flush=True)
        finally:job.stdin.close()
        assert job.wait()==0
        check(T,30,24,W,H,True)
if __name__=='__main__':main()

