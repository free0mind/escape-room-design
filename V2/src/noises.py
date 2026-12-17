
"""A cue cabinet, all synthesized for the play in physical/modal layers.
No sample packs, speech services or internet calls. 48 kHz. Nonstationary
air, belt noise and knocks respond differently to every cue occurrence."""
from pathlib import Path
from book import *
import numpy as np, itertools, subprocess as sp
from scipy import signal as S
from scipy.io.wavfile import read as wread,write as wwrite
from functools import lru_cache
import os
rate=48000;pi=np.pi;tau=2*np.pi
sc=TEMP/'sound';sc.mkdir(parents=True,exist_ok=True)
FX=D['06']/'拟音';FX.mkdir(parents=True,exist_ok=True)
ST=D['06']/'配乐';ST.mkdir(parents=True,exist_ok=True)
HA=D['06']/'声场';HA.mkdir(parents=True,exist_ok=True)
def time(d,sr=rate):return np.arange(round(d*sr),dtype='f')/sr
def db(g):return 10.**(g/20)
def peak(u):return float(np.max(np.abs(u),initial=1e-9))
def rms(u):return float(np.sqrt(np.mean(u*u,dtype='d')+1.e-17))
def setr(u,v=1.):return (v/max(1e-7,rms(u)))*u
def tone(f):return 440*2**((f-69)/12)
def rise(t,x,d):return np.clip((t-x)/max(.00005,d),0,1)
def sstep(t,x,d):
    u=rise(t,x,d)
    return u*u*(3.-2*u)
def window(t,a,b,l=.012,r=.18):
    return sstep(t,a,l)*(1-sstep(t,b-r,r))
def shape(x,attack=.004,release=.162):
    y=x.copy()
    for n,a,up in [(min(len(x),int(rate*attack)),0,1),(min(len(x),int(rate*release)),1,0)]:
        if n<1:continue
        z=y[-n:]if a else y[:n]
        v=np.sin(np.linspace(a*pi/2,up*pi/2,n,dtype='f'))**2
        z*=v if x.ndim==1 else v[:,None]
    return y
@lru_cache(240)
def filt(low,high,order=3,fs=rate):
    if low<=0:return S.butter(order,min(high,.49*fs),'low',fs=fs,output='sos')
    if high>=.49*fs:return S.butter(order,low,'high',fs=fs,output='sos')
    return S.butter(order,[low,high],fs=fs,btype='band',output='sos')
def band(x,lo,hi,order=3):return S.sosfilt(filt(lo,hi,order),x,axis=0).astype('f')
def air(t,lo,hi,r,order=3):
    w=r.standard_normal(len(t),dtype='f')
    return setr(band(w,lo,hi,order))
def curve(t,f,r,lo=.18,hi=1):
    n=int(t[-1]*f)+4
    return np.interp(np.array(t),np.linspace(-.05,t[-1]+.05,n),r.uniform(lo,hi,n)).astype('f')
def freq(t,f):return np.sin(t*tau*f)
def osc(t,f,phase=0):return np.sin(tau*f*t+phase)if isinstance(f,(float,int))else np.sin((tau/rate)*np.cumsum(f,dtype='d')+phase).astype('f')
def wave(t,ratio=1):return np.sin(t*tau*ratio)
def pan(x,p):
    z=(min(1,max(-1,p))+1)*pi/4
    return np.stack([x*np.cos(z),x*np.sin(z)],axis=1).astype('f')
def lay(dest,sound,sec,gain=1,p=0,fs=rate):
    n=int(round(sec*fs))
    i=max(0,-n);j=min(len(dest)-n,len(sound))
    if j<=i:return
    buf=sound[i:j]
    if buf.ndim==1 and dest.ndim==2:buf=pan(buf,p)
    dest[n+i:n+j]+=buf*gain
def rep(t,partials,offset=0):
    a=np.zeros_like(t)
    for tup in partials:
        f,r,d,*xx=tup
        a+=np.sin(tau*f*t+(xx[0]if xx else offset))*(r*np.exp(-t/d))
    return a
def impact(d,base,decay,r,tint=0.21,hard=.157,tone=.73):
    t=time(d);g=air(t,145,2040+3060*hard,r)*np.exp(-t/(.006+.013*hard))
    for j,f in enumerate([1,1.604,2.48,3.82,5.07,6.758,9.87,13.235]):
        a=base*(f+tint*.068*r.normal())
        ph=r.uniform(-pi,pi)*.53
        delta=(1+hard*np.exp(-t/.059))*a
        g+=np.sin(tau*a*(t-.004*hard*np.exp(-t/.004))+ph)*np.exp(-t/((.516+.352*r.random())*decay/(1+.31*j)))*tone/(1+j*.37)
    return shape(g,.00073,.058)
def rub(t,base,end,r,fx=.237):
    n=air(t,base,end,r,3)*curve(t,42,r,.015,1.3)
    n+=fx*air(t,base*1.01,end*.65,r)*np.maximum(0.,wave(t,9.11)+.273*wave(t,36.51))
    return n
def handle(t,hz,decay,r):
    t=np.maximum(t,0)
    return np.sin(hz*t*tau+.043*wave(t,73))*np.exp(-t/decay)
def breath(d,r):
    t=time(d)
    a=air(t,511,1890,r)*.31+air(t,125,433,r)*.38+air(t,1880,3350,r)*.094
    a=a*curve(t,52,r,.62,1.1)
    b=osc(t,169+np.sin(19*t)*3.1+32*rise(t,0,.26)-75*rise(t,.51,1.31))
    a+=.21*b*window(t,.744,1.552,.297,.364)
    return a*(.32*window(t,0,.306,.091,.167)+.96*window(t,.243,d,.419,.7))
durations=[0,18,2.20,1.236,4.266,11.99,4.43,15,.862,2.977,2.23,13,4.556,3.71,1.121,4.11,3.18,2.213,3.472,2.41,6.76,.838,6.91,1.762,8.21,1.084,1.427,3.24,4.964,3.38,2.63,4.32,2.73,1.311,3.052,1.778,3.082,1.42,1.213,2.15,3.81]
materials=[
'',
'两股风噪分开起伏，留一条忽近忽远的窗缝尖音。','撞点后有两次逐渐偏低的薄板回弹。','棘爪越来越紧，末尾一记短金属止动。','高低两只碗形铃，第二声略暗。','先拉紧绳股，再听出齿轮和轮缘的周期。','两段机电电话催铃，空隙留给人的反应。','低速风轮和宽风道，两头软起落。','先鞋跟后鞋掌，几粒沙在下面响。',
'近处剥离分成很多细小的断点。','闭塞、停住、放气。只给节拍，换真人后调低。','旧磁带机，接地细声和一条会漂移的转轴。','空气下压，末尾放掉高频边。','滚动距离先密后疏，槽轮末端碰块。','先搭扣后弹簧，回钩变轻。','第一下压实，弹簧回程拖出布纹。','薄盖碰底，口沿连续跳两次才停。',
'两片外衣逆着擦过。','低闷一记，隔了墙只剩余震。','短水珠加一次较高的盆壁反弹。','砂砾扫玻璃，颗粒从疏到密再散。','断口短响后剩一团高频底。','接触器、起转、稳速，最后只留电声。','掌根短促，湿掌和玻璃之间有一声轻响。','压片器在转，偏轮每隔一圈碰到边。',
'前帘、后帘和一小截刚松的弹簧。','粗环滑出一道小齿，带尾擦过扣眼。','网面被牵出几组互不整齐的金属音。','小轮偏心，每一圈都要慢下来。','一只脚用力拖过湿地。','木板弯下和回平的两组音。','铝筒边在窄门上缓慢刮过去。','多枚弹簧夹，传动由一侧荡到另一侧。',
'软掌心接住金属，只有钥匙自己又响一下。','一长两短的气声拟声，代记姐妹笑声的时间。','隔墙应答，闷和亮两下，音量在第二下回收。','柜脚压木，在移动中卡住两次。','一个插口、两层嗡鸣。','短促的收带尾音，同时在主轨切断混响。','鬃毛贴着沙，刷回一半时力度骤停。','先加速再减速的带仓，末尾刹一下。']
def build(i,seed=1):
    r=np.random.default_rng(16661+seed*373+i*17)
    d=durations[i];t=time(d)
    y=np.zeros_like(t)
    def at(sig,u,v=1):lay(y,sig,u,v)
    def hit(u,base,q=.14,g=1.,h=.474,m=.08):
        if d<=u:return
        at(impact(min(4.81*q,d-u),base*(.976+r.random()*.043),q,r,m,h),u,g)
    def swipe(u,l,lo,hi,g,edge=.068):
        a=time(l);at(rub(a,lo,hi,r)*g*window(a,0,l,edge,min(.58*l,l-.005)),u)
    def rain(u,l,n,lo,hi,g):
        for k in range(n):
            a=u+r.random()*l
            scale=r.uniform(.4,1)*sinphase((a-u)/l)
            b=time(r.uniform(.002,.047));pt=r.uniform(lo,hi)
            at(osc(b,pt)*np.exp(-b/r.uniform(.001,.007))*scale*g,a)
    def sinphase(x):return np.sin(pi*x)**.64
    if i in (1,7):
        f=i==1
        y+=air(t,33,135 if f else 103,r)*curve(t,.63,r,.15,.77)
        y+=air(t,121,463 if f else 312,r)*curve(t,1.31,r,.121,.43)
        y+=air(t,577,2460 if f else 1861,r)*curve(t,1.67,r,.031,.13)
        y+=osc(t,(217 if f else 132)+19*curve(t,.41,r))*curve(t,.71,r,0,.091)
        if not f:y+=.381*osc(t,65.14+2.12*curve(t,.351,r))+.18*freq(t,99.3)+.054*freq(t,524.13)
        else:
            y+=window(t,.871,d*.496,.88,2.411)*air(t,598,672,r)*.077
            y*=.77+.183*freq(t,.127)+.17*freq(t,.39)
    elif i==2:
        for u,a in [(0,1),(.131,.43),(.407,.21),(.64,.07)]:hit(u,83,.481,a,.74)
        y+=rep(t,[(172,.369,.39),(212,.48,.384),(454,.38,.98),(905,.26,.38),(1631,.16,.46),(1895,.21,.23)])
    elif i==3:
        for k in range(12):
            u=k*.033+.002*k*k
            hit(u,725+25*k,.018,.233+k*.036,.45)
            hit(u+.006,1642+44*k,.012,.145,.34)
        hit(.721,224,.068,.917);hit(.816,1304,.046,.654)
    elif i==4 or i==6:
        if i==4:
            for j,u in enumerate([.009,.872]):
                a=time(d-u);f=683-156*j
                at(rep(a,[(f,.82,.689),(f*1.007,.36,.435),(f*1.429,.251,.558),(f*2.763,.451,.34),(f*3.88,.4,.31),(f*4.178,.149,.29)])*(1-.167*j),u)
                hit(u,783,.047,.545)
        else:
            for o in [.055,1.88]:
                for k in range(17):
                    u=o+k*.046+(.002 if k%2 else 0)
                    a=time(.632);f=(1006 if k%2 else 856)*(1+.0014*r.normal())
                    at(rep(a,[(f,.46,.137),(f*1.313,.209,.223),(f*2.78,.28,.085),(f*3.918,.134,.088),(f*4.74,.084,.04)]),u)
                    hit(u,173,.029,.081)
    elif i in(5,22):
        q=sstep(t,.56,1.892 if i==5 else 1.12)*(1-sstep(t,d-2.32,2.041))
        f=(9.342 if i==5 else 22.79)*(.1+.9*q)*(1+.043*freq(t,.591))
        p=np.cumsum(f,dtype='d')*tau/rate
        y+=(.1+.58*q)*np.sin(p*4.1)
        y+=q*(np.sin(p*7.4)*.42+.27*np.sin(p*19.41)+.1*np.sin(p*43.9)+.063*np.sin(p*85.46))
        y+=.127*air(t,56,714,r)*(np.sin(p)**12)*q
        y+=air(t,141,1760,r)*(.021+.056*q)
        y+=.131*freq(t,50.112)*window(t,.23,d-.51,.078,.48)
        hit(.012,107,.192,.771);hit(.24,323,.047,.48);hit(d-.697,142,.156,.491)
        if i==5:
            for k in range(19):hit(k*.473+1.475,336,.055,.183)
    elif i in (8,29):
        hit(.015,109,.097,1,.084);hit(.096,173,.054,.413)
        swipe(.002,.282,572,3162,.13,.013)
        if i==29:
            swipe(.23,2.678,213,1226,.34,.49);swipe(.2,1.983,70,178,.42,.39)
            for j in [.71,1.528,1.916]:hit(j,92,.154,.29)
    elif i==9:
        swipe(.121,1.498,106,856,.29,.592);swipe(.021,2.593,772,2883,.09,.233)
        for k in range(68):
            u=.318+1.581*(r.random()**1.66)
            a=time(.063);f=r.uniform(240,730)
            at(osc(a,f*(1.41-.73*np.exp(-a/.018)))*np.exp(-a/.013),u,r.uniform(.063,.296))
        hit(1.748,141,.099,.183)
    elif i==10:y+=breath(d,r)
    elif i==11:
        y+=air(t,352,7364,r)*.034+air(t,102,431,r)*.047
        y+=.128*freq(t,50.143)+.053*freq(t,100.312)+.056*osc(t,168.+1.322*freq(t,1.82))
        rain(.3,d-.5,238,1180,3373,.103)
        y*=.428+.571*curve(t,1.34,r)
    elif i==12:
        e=window(t,0,d,.381,2.47)
        y+=e*(osc(t,38.46+14.4*np.exp(-t/.786))+.34*freq(t,72.84)+.23*air(t,34,102,r))
        y+=.274*window(t,.5,3.79,1.17,1.44)*osc(t,137.7-29*rise(t,.19,2.8))
    elif i in (13,28):
        l=13 if i==13 else 15
        for j in range(l):
            a=j/l;u=(d-.84)*a**1.34
            hit(u,168,.073,.11+.17*(i==28 and j%3==0))
            swipe(u,.116,450,1135,.037,.018)
        y+=.13*window(t,.0,d,.286,.863)*osc(t,139+26*np.sin(t*26)/(1+t)+9*freq(t,2))
        y+=.14*window(t,.219,d-.657,.74,.821)*air(t,71,258,r)
        hit(d-.729,109,.14,.391)
    elif i in(14,26,33):
        if i==14:
            hit(0,331,.126,.734);hit(.084,145,.151);hit(.172,746,.06,.427);swipe(.04,.149,220,2816,.11,.011)
        elif i==26:
            swipe(0,.361,1231,6530,.182,.022);hit(.14,733,.144,.53)
            hit(.385,1243,.173,.576);hit(.452,357,.079,.583);swipe(.596,.53,247,1843,.141,.09)
        else:
            swipe(0,.573,270,2300,.098,.08)
            hit(.035,1251,.123,.47);hit(.055,1507,.144,.221);hit(.075,586,.097,.269)
            hit(.312,1154,.192,.233);hit(.384,2523,.108,.097)
    elif i==15:
        # Sticking upholstery, individual spring coils at slightly offset
        # tensions. Soft cotton takes most of the attack out of the resonance.
        for start,count,steep in [(0.,12,1.),(1.176,7,.47),(2.073,3,.31)]:
            for j in range(count):
                v=r.uniform(.43,1.)*steep
                u=start+(.486 if not start else .365)*(j/count)**.82+r.uniform(0.,.036)
                a=time(.51);f=r.uniform(172,359) if j%2 else r.uniform(451,721)
                e=np.exp(-a/r.uniform(.052,.135))
                at((osc(a,f*(1.+.064*np.exp(-a/.038)))+.53*osc(a,f*2.146))*.064*e,u,v)
                at(.173*air(a,253,1389,r)*e*curve(a,132,r,.2,1.436),u,v)
            swipe(start,.85,427,2357,.176*steep,.192)
            swipe(start,.67,132,479,.202*steep,.232)
        hit(.101,61,.157,.309,.062);hit(.41,99,.067,.17,.072)
        swipe(.293,1.33,77,254,.307,.472);swipe(1.61,1.64,166,923,.11,.512)
        for j in range(9):hit(1.184+.033*j,182-r.uniform(0,113),.083,.052,.149)
        for u,lo,hi,l,vol in [(.193,442,661,.58,.214),(.346,381,451,.347,.146),(1.213,684,393,.431,.197),(2.143,372,426,.27,.118)]:
            a=time(l)
            f=lo+(hi-lo)*sstep(a,.01,l*.67)+curve(a,42,r,-24,19)
            at((.42*osc(a,1.97*f)+osc(a,f))*curve(a,82,r,.061,1.221)*window(a,0,l,.043,.172),u,vol)
    elif i==16:
        for j,u in enumerate([0,.235,.415,.536,.639,.712,.774,.821]):
            q=time(d-u);f=371+j*5.8
            at(rep(q,[(f,.71,.62),(f*1.693,.601,.817),(f*2.13,.34,.371),(f*3.619,.304,.237),(f*4.727,.217,.147),(f*7.57,.113,.131)]),u,.68**j)
            hit(u,731,.047,.57*(.76**j))
    elif i in (17,39):
        if i==17:
            for u,span,lo,hi,g in [(.04,.618,271,2681,.272),(.328,.463,836,5534,.064),(.883,.471,147,986,.211),(1.14,.697,391,2451,.067)]:
                a=time(span);e=window(a,0,span,span*.384,span*.606)
                n=air(a,lo,hi,r)*e*curve(a,26,r,.216,1.04)
                at(n,u,g*r.uniform(.786,1.))
            for j in range(12):
                u=.12+r.random()**1.93*1.256
                swipe(u,r.uniform(.047,.216),371,1396,r.uniform(.026,.103),.026)
        if i==39:
            swipe(.02,.84,1306,8159,.264,.096);swipe(.272,.74,338,1889,.113,.092)
            rain(.2,.894,146,312,3600,.167)
            swipe(1.153,.773,678,3872,.162,.218)
    elif i in(18,35):
        if i==18:
            hit(.0,63,.434,1.17,.1);hit(.078,112,.521,.76,.081);hit(.34,185,.28,.18)
            swipe(.03,.74,56,367,.13,.075);swipe(.214,1.089,587,2610,.038,.197)
            y=band(y,25,839)
        else:
            hit(.0,117,.211,.742,.21);hit(.124,273,.114,.21);hit(.567,226,.248,.61,.47)
    elif i==19:
        a=time(.776)
        at(osc(a,682+1088*(1-np.exp(-a/.021)))*np.exp(-a/.043),.002)
        hit(.026,862,.165,.133);hit(.21,1589,.356,.057)
        swipe(0,.205,1245,4701,.091,.011)
    elif i==20:
        swipe(.032,d-.099,417,3712,.091,.72);swipe(.713,3.31,1897,7177,.089,.741)
        rain(.01,d-.27,1017,423,7336,.261)
        rain(.098,d-.91,151,213,1947,.381)
    elif i==21:
        hit(0,293,.016,.642);hit(.027,1631,.009,.202)
        y+=.133*air(t,1620,6279,r)*window(t,0,.183,.004,.119)
        y+=.17*freq(t,100.42)*window(t,0,.177,.034,.093)
    elif i==23:
        hit(.0,122,.058,.31,.091);hit(.035,314,.069,.099,.083)
        swipe(0,.32,738,3282,.128,.027)
        y+=.023*osc(t,514-347*sstep(t,.19,.209))*window(t,.123,.385,.079,.21)
        y+=.32*air(t,181,1474,r)*np.exp(-t/.077)
        y+=.33*air(t,61,176,r)*np.exp(-t/.112)
        y+=rep(t,[(181,.122,.213),(784,.047,.16),(1183,.016,.105)])
    elif i==24:
        for j in range(133):
            u=.014+j*.0561+.002*sinphase((j%8)/8)+.002*r.random()
            hit(u,423,.017,.23+.33*(j%9==0),.43)
            hit(u+.016,790,.013,.157,.38)
        y+=.105*air(t,83,612,r)+.093*osc(t,48.63+1.741*freq(t,.914))
    elif i==25:
        hit(.001,743,.028,.71);hit(.012,296,.051,.673);hit(.047,576,.021,.418)
        swipe(.0,.097,927,6419,.124,.009)
        hit(.125,391,.073,.851);hit(.172,1356,.046,.343);hit(.266,879,.042,.165)
    elif i==27:
        for z in range(8):
            hit(.045*z+r.uniform(0,.51),136+r.uniform(-32,173),.24,.403/(1+.18*z))
            hit(1.232+r.uniform(0,.683),398+r.uniform(-131,86),.28,.193/(1+.141*z))
        swipe(.071,1.921,135,1201,.316,.414)
    elif i in(30,36):
        for u,f,v in [(0,108,.611),(.344,197,.38),(.683,143,.441),(.943,97,.201)]:
            q=time(.766);at(osc(q,f*(.673+.389*sstep(q,.02,.359)+.023*freq(q,13)))*np.exp(-q/.189),u,v)
            hit(u,f,.079,v*.781,.141)
        swipe(.324,1.716,130,581,.124,.321)
        if i==36:
            swipe(.074,2.901,131,719,.453,.38);swipe(.081,2.614,802,1783,.113,.676);hit(1.51,103,.113,.72);hit(2.635,109,.31,.81)
    elif i==31:
        e=window(t,.037,d-.442,.173,.744)
        f=471+141*curve(t,.81,r)+36*freq(t,5.19)
        y+=e*(osc(t,f)+.22*osc(t,f*2.78)+.188*osc(t,f*3.37)+.473*rub(t,631,3155,r))*curve(t,12.4,r,.056,1.17)
        hit(0,181,.261,.661);hit(3.349,149,.271,.31)
    elif i==32:
        for j in range(26):hit(.03+r.random()*1.76,r.uniform(661,1985),r.uniform(.023,.153),r.uniform(.03,.22))
    elif i==34:
        # not a voice. Airy, voice-like once-only rhythmic marker.
        for j,(u,f)in enumerate([(.053,398),(.363,347),(.558,296),(1.064,373),(1.233,288),(1.48,242)]):
            a=time(.417);pulse=window(a,0,.331 if j==0 else .209,.038,.213 if j==0 else .139)
            source=osc(a,f*(1+.16*freq(a,4)+.019*freq(a,14)))*(.71+air(a,310,1001,r)*.142)
            at((source+air(a,687,1897,r)*.51)*pulse,u,.36/(1+.12*j))
    elif i==37:
        hit(.016,154,.061,.61);hit(.106,855,.028,.33);hit(.214,237,.039,.477)
        y+=window(t,.15,d,.032,.265)*(.23*freq(t,101.214)+.163*freq(t,52.816)+.104*air(t,102,276,r))
    elif i==38:
        y+=window(t,.004,.124,.014,.013)*(.235*air(t,361,2205,r)+.273*freq(t,481.14)+.281*freq(t,66.412))
        hit(.107,372,.021,.4)
    elif i==40:
        f=324+423*sstep(t,0,1.076)-586*sstep(t,d-.932,.862)
        y+=window(t,.008,d-.27,.058,.234)*(osc(t,f)*.841+osc(t,f*1.37)*.218+.138*osc(t,2.642*f)+.273*air(t,914,3776,r))
        hit(.212,314,.082,.83);hit(d-.522,182,.113,.684)
    assert peak(y)>.02,i
    y=band(y,31,11200,2)
    y=np.tanh(y/max(np.quantile(abs(y),.997)*1.32,peak(y)*.317)).astype('f')
    y=shape(y,.0013 if i not in [1,5,7,11,12,20,24]else .104,.341 if d>3 else.077)
    return y*db(-6.21)/peak(y)
def mono(k,seed=1):
    a=FX/('F%02d_'%k+SFX['%02d'%k]+'.wav')
    if seed==1 and a.is_file():return wread(a)[1].astype('f')/32768
    p=sc/f'F{k:02}-{seed}.wav'
    if p.is_file():return wread(p)[1].astype('f')/32768
    return build(k,seed)
def pcm(y):return (np.round(y*32767).clip(-32768,32767)).astype('<i2')
def todb(a):return round(20*np.log10(abs(a)+1.e-9),2)
def emit(seeds=1):
    rows=[]
    h=get()['cues']
    for k in range(1,41):
        name=SFX['%02d'%k]
        for j in range(1,seeds+1):
            data=build(k,j)
            p=FX/('F%02d_'%k+name+'.wav')if j==1 else sc/f'F{k:02}-{j}.wav'
            wwrite(p,rate,pcm(data))
            if j==1:
                id='F%02d'%k
                ct=sum(f['id']==id for q in h for f in q['sounds'])
                rows.append([id,name,round(len(data)/rate,4),ct,todb(peak(data)),todb(rms(data)),materials[k],p.name])
                print(k,name,todb(rms(data)),ct,flush=True)
    csvfile(FX/'拟音表.csv',['编号','名称','秒','全表调用','峰值 dBFS','有效值 dBFS','设计','素材'],rows)
if __name__=='__main__':emit(4)
