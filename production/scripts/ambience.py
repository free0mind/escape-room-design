"""Original 70-minute A/B rehearsal sound paths. No spoken words and no live show control."""
from sound import *
from score import rows,table,stamp
root=DEPT['06']/'排演声场';root.mkdir(exist_ok=True)
from foley import sonic,titles,chapters
assert set(sonic)=={r['id'] for r in rows}
def bed(h,r,i,d):
    k=int(r['music'][1:]);rng=h.rng
    nt=[26,26,28,24,26,26][k-1]
    key=nt+int(rng.choice([0,0,0,0,-2,3,-5]))
    soft=r['level'].startswith('让')
    layer=.61 if soft else 1
    # two partly overlapping room beds. No automatic volume compensation: silence carries information.
    h.wind(-.3,d+3.53,[.087,.043,.021,.027,.043,.052][k-1],-.12,46,384,.036+.01*(i%4),(2.8,3.1))
    h.wind(-.1,d+3.74,[.031,.017,.013,.011,.018,.019][k-1],.31,251,1380,.077+.017*(i%3),(3.3,3.61))
    if k!=1 and r['from_s']<4080:
        h.hum(.05,d+3.12,49.9+.022*i,.0107,(-1)**i*.24,49.98,.94,2.1)
    if r['from_s']>=4040:return
    for j in range(0,d,10):
        if j>=d-4:break
        dur=min(12,d-j+2.22)
        if j==0 or rng.random()<.73:
            h.note(j,dur,nt+(7 if rng.random()<.16 else 0),layer*.025,.12,'bass')
        if rng.random()>.33:h.note(j+.6,dur-1,key+int(rng.choice([7,12,19])),layer*.021,(-1)**j*.44,'bow')
        if rng.random()>.54:h.note(j+2,dur-2,nt+int(rng.choice([24,25,27,31])),layer*.017,rng.uniform(-.7,.7),'air')
        if k in [2,3,5] and not soft and rng.random()>.4:
            for nn in (0,1.4,2.1,4.2,5.6):
                h.note(j+nn+.17,.49,key+int(rng.choice([12,19])),.016,rng.uniform(-.48,.48),'pulse')
        if k==6 and rng.random()>.67 and r['from_s']>3500:
            for nn,note in [(0,62),(2.25,69),(3.02,65)]:h.note(j+nn+.27,4.5,note,.014,-.3,'keys')
def event(h,at,k,p,v):
    def cl(off,f,vol=.16,kind='metal',d=1.1):h.strike(at+off,f,vol*v,p,kind,d)
    def hit(off,vol=.25,f=59,w=.78):h.hit(at+off,v*vol,p,f,w)
    def gust(off,d=3,vol=.17,lo=116,hi=1156,ar=None):h.wind(at+off,d,v*vol,p,lo,hi,.194,ar)
    def hum(off,dur,f,f2,vol=.09):h.hum(at+off,dur,f,vol*v,p,f2,.23,.31)
    if k.startswith('pov'):
        h.add(at,loadwav(A/f'pov{int(k[3:]):02d}.wav'),v*.576);return
    if k=='storm':gust(0,13,.26,82,922);h.sand(at+.1,11,.098*v,118)
    elif k=='gust':gust(0,5.1,.22,57,932)
    elif k=='sand':h.sand(at,4.6,.126*v,77);gust(0,4.2,.074,671,4602)
    elif k=='horn':
        t=tms(2.04)
        pair=(tone(t,329.4)+.86*tone(t,409.3)+.26*tone(t,654.9)+.21*tone(t,816.85))
        amp=curves(t,[(0,0),(.17,1),(.79,.84),(.86,.04),(1.02,0),(1.09,.72),(1.48,.63),(1.71,0)])
        h.add(at,pair*amp,.035*v,p)
    elif k=='seal':h.scrape(at,.86,.151*v,p,223,-1);hit(.85,.24,67);cl(.92,123,.158)
    elif k=='whistle':gust(0,6.4,.17,171,1017);hum(1,3.3,363,421,.024)
    elif k=='static':h.radio(at,.387,.12*v,p);gust(.53,2.42,.038,710,2556)
    elif k=='key':
        for j in range(3):cl(j*.079,925+113*j,.079,'tin',.363)
    elif k=='foot':
        for j in range(6):
            gap=j*.504+.055*h.rng.random();hit(gap,.088,81+j,.35);cl(gap+.03,181+j*3,.033,'tap',.22)
    elif k=='step':hit(0,.189,62,.72);cl(.047,201,.081,'tap',.32)
    elif k=='rattle':
        for j in range(3):cl(j*.123,179+j*9,.12-j*.022)
    elif k=='cloth':gust(0,1.1,.168,168,1079,(.17,.65));gust(.76,.99,.074,390,3551)
    elif k=='bang':hit(0,.372,55,1.11);cl(.061,113,.17);gust(.081,.691,.165,65,224)
    elif k=='switch':cl(0,293,.127,'tap');cl(.108,188,.11);hit(.121,.084,77,.3)
    elif k=='electric':hum(0,3.77,48,64,.074);cl(.21,338,.113,'tap');cl(.44,171,.12)
    elif k=='hiss':gust(0,2.85,.056,770,3766)
    elif k=='knock':cl(0,208,.16,'bowl');hit(.021,.094,102,.28)
    elif k=='tap':cl(0,501,.127,'tap')
    elif k=='scrape':h.scrape(at,2.76,.173*v,p,381,-1)
    elif k=='arm':h.scrape(at,1.42,.128*v,p,177,1);gust(.54,1.25,.14,167,921)
    elif k=='breath':h.breath(at,3.5,.268*v,p)
    elif k=='tear':h.scrape(at,.67,.302*v,p,273,1);gust(.33,.771,.149,370,3614)
    elif k=='tin':cl(0,253,.24,'tin',1.7)
    elif k=='motor':hum(0,5.05,48,72,.092)
    elif k=='ratchet':
        for j in range(8):cl(.138*j-.003*j*j,176+2*j,.1,'tap',.099)
    elif k=='bell':cl(0,521,.121,'bell',2.1)
    elif k=='buzz':hum(0,2.94,88,93,.045)
    elif k=='grind':h.scrape(at,3.47,.13*v,p,153,-1);hum(0,3.47,99,50,.059)
    elif k=='wheel':
        hum(0,7.97,51,86,.087);gust(.52,6.56,.093,65,822)
        for j in range(9):cl(.296+j*.784,168,.073,'tap',.3)
    elif k=='rub':h.scrape(at,1.33,.12*v,p,223,1)
    elif k=='valve':gust(0,2.91,.166,239,2296,(.12,1.49));cl(.18,281,.092,'tap')
    elif k=='brake':hum(0,1.42,136,45,.09);h.scrape(at,1.349,.171*v,p,521,-1);hit(1.271,.14)
    elif k=='thunder':h.thunder(at,.382*v,p)
    elif k=='cart':
        hum(.19,3.25,224,186,.029);h.scrape(at+.19,3.6,.13*v,p,417,-1)
        for j in range(6):cl(j*.54,296,.07,'tap',.15)
        hit(3.57,.147)
    elif k=='ward':cl(0,674,.077,'bell');cl(.451,669,.091,'bell')
    elif k=='blind':h.scrape(at,1.484,.192*v,p,201,-1);hum(0,1.753,58,103,.076);cl(1.54,181,.171)
    elif k=='reel':hum(0,5.35,101,100,.033);gust(0,6,.046,656,2487)
    elif k=='warble':hum(0,4.09,196,155,.021);gust(0,4,.061,664,3241)
    elif k=='can':h.breath(at,3.81,.318*v,p,True);cl(3.069,284,.077,'tin')
    elif k=='rain':h.rain(at,.228*v,p,1.08,False)
    elif k=='childrain':h.rain(at,.194*v,p,1.79,False,True)
    elif k=='rewind':hum(0,1.96,534,243,.029);h.scrape(at,1.61,.094*v,p,336)
    elif k=='guard':h.scrape(at,.97,.138*v,p,252,1);hit(1.12,.241);cl(1.266,143,.14);gust(1.33,.957,.093)
    elif k=='shut':h.add(at,loadwav(A/'pov08.wav')[round(HZ*5.92):],.52*v)
    else:raise ValueError(k)

def build(scene,lo,hi,tr):
    chosen=[r for r in rows if lo<=r['from_s']<hi and r['track']==tr]
    assert sum(r['duration_s'] for r in chosen)==hi-lo
    target=root/f'{scene}.m4a'
    if os.getenv('RESUME') and target.exists() and target.stat().st_size>10000:
        if subprocess.run(['ffprobe','-v','error',str(target)],capture_output=True).returncode==0:return
    # Stream stitched chapters without keeping the whole 70 minutes in memory.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(HZ),'-ac','2','-i','-','-vn','-c:a','aac','-b:a','128k','-movflags','+faststart',str(target)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    tail=np.zeros((HZ*4,2),np.float32)
    try:
        for i,r in enumerate(chosen):
            d=r['duration_s'];h=Sound(d+4,70000+int(r['from_s'])+(1 if tr=='B' else 0))
            bed(h,r,i,d)
            for e in sonic[r['id']]:event(h,*e)
            h.room(.201,.44);h.clean()
            h.data[:len(tail)]+=tail
            tail=h.data[d*HZ:].copy()
            h.data=h.data[:d*HZ]
            h.taper(.35 if not i else 0,1.66 if i==len(chosen)-1 else 0)
            h.data[:]=.899*np.tanh(h.data*1.54)
            p.stdin.write(h.data.tobytes())
            del h
    finally:
        p.stdin.close();assert p.wait()==0
    print('OK',scene,hi-lo,target.stat().st_size,flush=True)
def save_list():
    sheet=[['cue','场内时间','声段','声段内秒','调用名','拟音','声像 -1左 +1右','相对倍率']]
    for r in rows:
        n,lo,hi,_=next(x for x in chapters if x[1]<=r['from_s']<x[2] and x[-1]==r['track'])
        for t,e,p,g in sonic[r['id']]:
            assert e in titles and 0<=t<r['duration_s'],(r['id'],t,e)
            s=r['from_s']+t
            sheet.append([r['id'],mm(s)+('' if s%1==0 else ('%.2f'%(s%1))[1:]),n,round(s-lo,3),e,titles[e],round(p,3),round(g,3)])
    table(root/'拟音点表.csv',sheet);print('foley entries',len(sheet)-1,flush=True)
if __name__=='__main__':
    save_list()
    for info in chapters:
        if len(sys.argv)>1 and info[0] not in sys.argv[1:]:continue
        build(*info)

