"""Original title sequences, station desk camera and editorial chapter cards."""
from sheets import *
from math import sin,cos,pi
import subprocess as sp
def desk_image(frame,proofing=False):
    if proofing:
        test=1 if frame<37 else 72 if frame<108 else 144 if frame<145 else 145 if frame<205 else 264
        return pic(WORK/'shoot-test'/f'{test:04}.jpg',W,H).copy()
    a=load(WORK/'shoot'/f'{frame:04}.jpg')
    assert a.shape==(H,W,3)
    return a
def bring(m,x,y,t,adv,s,sz,c=LIGHT,style='cn',trk=1):
    k=soft((t-adv)/.45)
    word(m,x,y+round(24*(1-k)),s,sz,c,style,k=k,trk=trk)
def desk_title(j,final,proofing=False):
    m=desk_image(j+(145 if final else 1),proofing)
    t=j/FPS
    shade(m,547 if not final else 616,1187 if not final else 1308,.945,NOIR)
    a=soft((t-.05)/.62)
    x=113
    if not final:
        bar(m,x,197,6,round(27*a),AMBER)
        word(m,x+26,210,'合作伙伴预览',31,LIGHT,k=a,trk=5)
        word(m,x+297,212,'含剧情揭示',25,ASK,k=a,trk=2)
        logotype(m,t+2.82,x-4,291,677)
        bring(m,x,612,t,.74,'沉浸式科幻密室',45,LIGHT,'cn',5)
        bring(m,x,687,t,1.12,'真人演绎    /    双线并行    /    全程无解谜',29,LIME)
        stroke(m,x,764,x+671,FAINT,soft((t-1.24)/.95),1)
        for i,(dx,amt,lab) in enumerate([(0,'150','平方米'),(183,'70','分钟'),(335,'4–7','位玩家'),(529,'5','位演员')]):
            e=soft((t-1.54-i*.15)/.43)
            word(m,x+dx,836+18*(1-e),amt,54,LIGHT,'head',k=e)
            word(m,x+dx,900,lab,24,MUTED,k=e,trk=1)
        darkjoin(m,j,9)
        wipe(m,143-j,True,9)
    else:
        logotype(m,t+3.13,x-2,203,482)
        bring(m,x,497,t,.21,'下一步，一起试排。',60,LIGHT,'cn',1)
        stroke(m,x,577,x+628,TEA,soft((t-.42)/.67),2)
        for i,(lab,dx) in enumerate([('场地复尺',0),('演员走位',222),('机电评审',438)]):
            e=soft((t-.59-.12*i)/.38)
            word(m,x+dx,644+10*(1-e),'0'+str(i+1),24,AMBER,'bold',k=e)
            word(m,x+dx+46,642+10*(1-e),lab,32,LIGHT,k=e)
        bring(m,x,809,t,1.01,'交付范围为主题设计与数字预演。',28,LIME)
        bring(m,x,860,t,1.12,'施工和载人设备须结合场地另做专业设计与验证。',26,ASK)
        wipe(m,j,False,10)
        darkjoin(m,119-j,17)
    return m
def extract_movie():
    root=WORK/'media'/'aluminium'
    root.mkdir(exist_ok=True,parents=True)
    if len(list(root.glob('*.png')))!=192:
        sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',str(SITE/'08_预演/03_铝罐.mp4'),'-an',
            '-frames:v','192','-vf','crop=936:858:490:108,scale=555:509:flags=lanczos',
            '-start_number','0','-threads','2',str(root/'%04d.png')],check=True)
@lru_cache(1)
def panels():
    stage=still(proof('stage24'))
    d=subpart(stage,(.021,.072,.383,.400))
    s=scaled(d,552,356)
    first=empty(555,509,PAPER)
    first[:]=255
    patch(first,s,(555-s.shape[1])//2,16)
    # Show the actual second table underneath to suggest simultaneous B cues.
    b=subpart(stage,(.021,.513,.383,.740))
    b=scaled(b,549,260)
    patch(first,b,3,393)
    photo=load(scene('排演_2627'))
    second=empty(555,509,rgb('0d1517'))
    y=scaled(photo,555,440)
    patch(second,y,0,round(254-y.shape[0]/2))
    return first,second
def making(j):
    m=field().copy()
    t=j/FPS
    chrome(m,94,75,'制作流程','01 / 04    ST12   /   DEVELOPMENT',1730,t+.18)
    a=soft((t+.17)/.57)
    word(m,96,201,'astra6.3',94,LIGHT,'head',k=a,trk=1)
    bar(m,506,164,2,75,FAINT)
    word(m,567,206,'从台本到玩家眼位',55,LIGHT,k=a,trk=2)
    word(m,1825,203,'26:20   /   A 路「铝罐」',28,MINT,align='r',k=a)
    w=555
    frames=[*panels(),load(WORK/'media'/'aluminium'/f'{j:04d}.png')]
    labels=[('台本','写下百叶展开的时间。'),('CAD 与走位','看两队在同一刻站在哪里。'),('Blender 预演','从窗前看铝罐怎样现身。')]
    for i,((name,sub),dev) in enumerate(zip(labels,frames)):
        x=95+587*i
        entry=soft((t-i*.084+.04)/.54)
        y=304+round(41*(1-entry))
        loc=[0,2.45,4.91,8]
        onset,end=loc[i:i+2]
        now=soft((t-onset+.16)/.42)*(1-.94*soft((t-end+.16)/.42)) if i<2 else soft((t-onset+.16)/.42)
        gain=(.50+.50*now)*entry if i<2 else (.78+.22*now)*entry
        patch(m,dev,x,y,gain)
        rect(m,x-1,y-1,w+1,510,blendc(FAINT,MINT,now),1)
        bar(m,x,y+514,w,4,FAINT)
        stroke(m,x,y+514,x+w,AMBER,ramp((t-onset)/(end-onset)),4)
        col=blendc(ASK,LIGHT,now)
        word(m,x,885,'0'+str(i+1),29,blendc(TEA,AMBER,now),'bold',k=entry)
        word(m,x+69,883,name,41,col,k=entry)
        word(m,x+1,963,sub,31,col,k=entry)
    wipe(m,j,False,9)
    return wipe(m,191-j,True,9)
def labelpath(k):
    if k.startswith('#'):return proof(k[1:])
    if k.startswith('@'):
        kind,j=k[1:].split('.');return extract(kind,int(j))
    if k.startswith('$'):return scene(k[1:])
    return PREV/(k+'.jpg')
# These are all source renders, not stock thumbnails.
@lru_cache(1)
def wall():
    strips=[
     ['#cad03','M1','H1','$R2_','#actor14','L','$POV06_明场','@chair.96','P18','#stage24','P22','H8','P11','#journal02'],
     ['#director11','@desk.42','$R4_','#mecha04','G6','$POV03_暗场','T1A','$排演_3430','P14','#cad08','V','@gate.94','P28'],
     ['$POV05_明场','L','@gate.38','#stage24','F','#cad11','$R1_','P','P08','#art03','T2A','H11','P25','$R6_']
    ]
    planes=[]
    for i,row in enumerate(strips):
        a=empty(346,6550,COAL);top=0
        for key in row:
            p=labelpath(key)
            r=load(p)
            tile=scaled(r,346,524)
            assert tile.shape[1]==346
            patch(a,tile,0,top)
            top+=tile.shape[0]+14
        planes.append(a[:top])
    return planes
def mosaic(j):
    t=j/FPS;mat=empty(1218,1460,COAL)
    for i,plane in enumerate(wall()):
        v=[183+221*t,1952-216*t,421+214*t][i]
        h=1460
        row=int(v)
        assert row>=0 and row+h+2<len(plane)
        faint=cv.addWeighted(plane[row:row+h],1-(v-row),plane[row+1:row+h+1],v-row,0)
        patch(mat,faint,57+i*360,0)
    b=cv.getRotationMatrix2D((600,690),7.5,1)
    b[:,2]+=[-26,-130]
    mat=cv.warpAffine(mat,b,(1150,1080),borderMode=cv.BORDER_CONSTANT,borderValue=COAL)
    shade(mat,3,268,.935,COAL)
    out=empty()
    patch(out,mat,770,0)
    word(out,96,124,'主题设计交付',32,MINT,trk=7)
    stroke(out,94,171,729,FAINT,soft(t/.64),2)
    k=soft((t+.04)/.6)
    word(out,92,321,'397',165,LIGHT,'head',k=k,trk=0)
    word(out,430,356,'项文件',46,LIGHT,k=k,trk=1)
    word(out,100,463,'9 个目录，离线打开。',41,LIGHT,k=k)
    labels=[('200','页','台本、手册与图册'),('22','份','CAD 图纸'),('91','个','Blender 源文件'),('28','段','视频'),('14','条','音轨')]
    for r,(n,unit,lab) in enumerate(labels):
        a=soft((t-.31-r*.23)/.45)
        v=583+86*r
        stroke(out,96,v-43,724,FAINT,a,1)
        word(out,98,v,n,39,AMBER,'bold',k=a)
        word(out,211,v,unit,29,ASK,k=a)
        word(out,319,v,lab,35,LIGHT,k=a)
    wipe(out,j,False,9)
    return wipe(out,179-j,True,8)
def bridge(k,j):
    seq={'feature':('02','主题介绍','70 分钟里，玩家会经历什么？','03:00   /   完整原片','POV03_暗场'),
         'follow':('03','联排与预演','跟着 A 队，从导演台看到玩家眼前。','离线总览   /   操作演示','R3_'),
         'paper':('04','排练资料','从导演手册到道具触点。','工作样张   /   5 份','R4_')}
    num,heading,sub,small,p=seq[k]
    t=j/FPS
    left=N[k]-1-j
    # These full-frame backgrounds are stills from the corresponding Blender camera.
    m=crop(still(scene(p)),W,H,1.094+.039*j/N[k],.473,.50)
    m=cv.convertScaleAbs(m,alpha=.78)
    shade(m,487,1481,.972,NOIR)
    a=soft((t+.075)/.4)
    x=117
    word(m,x,306,num,43,AMBER,'bold',k=a)
    word(m,x+86,306,'/   04',28,MUTED,'bold',k=a)
    stroke(m,x+248,305,x+667,FAINT,a,1)
    word(m,x,464+(1-a)*25,heading,108,LIGHT,k=a,trk=7)
    word(m,x,616+(1-a)*13,sub,44,LIGHT,k=a,trk=1)
    bar(m,x,727,round(a*57),4,AMBER)
    word(m,x+82,729,small,29,LIME,k=a,trk=2)
    if k=='follow':darkjoin(m,j,6)
    else:wipe(m,j,False,7)
    return darkjoin(m,left,7) if k=='feature' else wipe(m,left,True,7)
def title(k,j,proofing=False):
    if k in ('cover','outro'):return desk_title(j,k=='outro',proofing)
    if k=='make':return making(j)
    if k=='many':return mosaic(j)
    return bridge(k,j)
if __name__=='__main__':
    extract_movie()
    for key,indices in {'cover':[47,133],'make':[38,91,158],'many':[62,151],'feature':[24],'follow':[59],'paper':[18],'outro':[46,91]}.items():
        for j in indices:view(title(key,j,True),key+str(j))
