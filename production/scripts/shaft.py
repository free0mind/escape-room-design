"""G2 and G5: five independent scratch plates. Pixels have no device association.
Z on the scenery rises during descent and falls during ascent. The apparent travel at
Q1310/Q4030 samples the corresponding source geometry at exactly 24 Hz.
"""
from plan import BUILD,DEPT
shows=[
('G2','南井下放','Q1150',137,'G2D','南井内藏幕 4∶3','11:50 预亮，12:30 启动，13:10 过接缝，13:50 减速。14:07 归黑，先确认清场，留出真人手影。'),
('G2','缓停','Q1510',16,'G2S','南井内藏幕 4∶3','另起一段。卷纹渐停，红缝留下，归黑。二次摆动另行授权。'),
('G5','窗格预亮','Q3810',140,'G5R','北井内藏幕 4∶3','38:10 留出旧带人声，38:50 竖纹稍动，39:30 层位下行。停在匹配帧等下一次独立给行。'),
('G5','北井回升','Q4030',27,'G5U','北井内藏幕 4∶3','箭头朝上，纹理下移。40:57 灭屏，空窗给第一段对峙。'),
('G5','抵站','Q4340',54,'G5S','北井内藏幕 4∶3','切回指示光。44:20 过最后一个层标，44:34 归黑。只走画面，不触发承载机构。')]
def s(x):
    u=max(0,min(1,x));return u*u*(3-2*u)
def hero(t):
    u=min(t*24/239,1)
    return 12.57*(.10*u+.90*s(u))
def trajectory(key,t):
    red=0
    if key=='G2D':
        if t<40:z=0
        elif t<80:
            u=(t-40)/40
            z=5.25*(2*u*u-u**3)
        elif t<90:z=5.25+hero(t-80)
        elif t<120:z=17.82+(t-90)*.1257+5.25*s((t-90)/30)
        else:
            u=min(1,(t-120)/14)
            z=17.82+30*.1257+5.25+.1257*14*(u-u*u/2)
        l=s(t/2.3)*(.51+.49*s((t-38)/4))*(1-s((t-128)/8.5))
    if key=='G2S':
        z=2.25+4.12*s(t/10)
        red=s((t-6)/3)
        l=s(t/1.25)*(1-s((t-13)/2.8))
    if key=='G5R':
        z=-.09*s((t-40)/36)-5.16*s((t-80)/29)-.75*s((t-111)/3.1)-4.5*s((t-116)/24)
        l=(.33+.39*s((t-77)/6))*s(t/3.75)
    if key=='G5U':
        u=min(1,max(0,(t-10)/6))
        z=-(hero(t)+6*.1257*(u-u*u*.5))
        l=(1-s((t-14)/12))*(.72+.28*s(t/.64))
    if key=='G5S':
        z=-10.5*s(t/40)-3.78*s((t-40)/7.8)
        l=s(t/2.8)*(1-s((t-46)/7.5))
    return z,l,red
def make(show,test=False):
    import cv2 as cv,numpy as np
    from video import encode,check
    from pathlib import Path
    import subprocess
    code,title,cue,dur,key,slot,note=show
    tmp=BUILD/'rolling';src=cv.imread(str(tmp/(code+'.png')))
    assert src.shape==(2100,1288,3)
    cv.setNumThreads(2)
    # Screen: centred at z=1.55, edges at 0.3425 and 2.7575.
    w,h=1024,768;cycle=round(w*5.25/3.22)
    sheet=cv.resize(src,(w,cycle),interpolation=cv.INTER_AREA)
    assert sheet.std()>3,(key,sheet.std())
    scroll=np.concatenate([sheet,sheet[:h+1]])
    y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
    shade=(1-.47*(abs(x)**2.14)-.2*y*y)*(.70+.30*np.exp(-((y+.07)/.68)**2))
    shade=np.maximum(0,shade)*np.minimum(1,np.maximum(.0,(1-abs(y))*7.5))*np.minimum(1,np.maximum(.0,(1-abs(x))*8.0))
    if key=='G2D':warm=np.uint8((shade*(.19+.81*np.exp(-((y-.31)/.25)**2)))*199)
    g=np.uint8(shade*199)
    def mul(im,alpha):
        return cv.multiply(im,cv.merge([alpha]*3),scale=1/255.)
    mark=np.zeros_like(sheet)
    mark[round(.7*cycle):round(.714*cycle),:]=(13,21,126)
    mark[round(.702*cycle):round(.706*cycle),:]=(34,65,176)
    mark=np.concatenate([mark,mark[:h+1]])
    def frame(t):
        z,l,r=trajectory(key,t)
        offset=(((3.685-2.7575)+z)/5.25*cycle)%cycle
        i=int(offset);f=offset-i
        p=cv.addWeighted(scroll[i:i+h],1-f,scroll[i+1:i+h+1],f,0)
        if r:p=cv.addWeighted(p,1-r*.32,mark[i:i+h],r,0)
        gs=g
        if key=='G2D' and t<41:gs=cv.addWeighted(g,s((t-38)/3),warm,1-s((t-38)/3),0)
        if l<.999:gs=cv.convertScaleAbs(gs,alpha=l)
        return mul(p,gs)
    points={'G2D':[17,46,84.25,113,130],'G2S':[1.2,4.7,7.2,10.7],'G5U':[1.4,4.25,8.2,19],'G5R':[5,102,111,127],'G5S':[6,16,29,43]}[key]
    for i,t in enumerate(points):cv.imwrite(str(tmp/f'{key}-{i}.jpg'),frame(t))
    if key=='G5R':assert abs(int(frame(dur)[h//2,w//2,0])-int(frame(dur-1/24)[h//2,w//2,0]))<4
    if test:return
    file=DEPT['06']/'放映带'/f'{code}_{title}.mp4'
    file.parent.mkdir(exist_ok=True,parents=True)
    # Silent by design. In rehearsal the linked R2/R5 ambient file plays once.
    command=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s:v',f'{w}x{h}','-r','24','-i','pipe:0','-an','-c:v','libx264','-crf','16','-preset','medium','-threads','3','-pix_fmt','yuv420p','-metadata','title=十二号站 · '+title,'-movflags','+faststart',str(file)]
    p=subprocess.Popen(command,stdin=subprocess.PIPE)
    for f in range(dur*24):
        p.stdin.write(frame(f/24).tobytes())
    p.stdin.close()
    assert p.wait()==0
    check(file,dur,24,w,h,False)
def verify():
    for a,_,cue,dur,key,_,_ in shows:
        q=[trajectory(key,i/24)[0] for i in range(24*dur)]
        assert all((b-a)*(-1 if key.startswith('G5') else 1)>=-.00001 for a,b in zip(q,q[1:]))
        if key in ['G5U','G2D']:
            off=1920 if key=='G2D' else 0
            for k in range(240):
                u=k/239;local=12.57*(.1*u+.9*u*u*(3-2*u))
                assert abs(abs(q[k+off]-q[off])-local)<.00001
        if key=='G5R':
            a,u,v=trajectory(key,dur)
            assert abs(a%5.25)<.0001 and abs(u-trajectory('G5U',0)[1])<.00001
        else:assert trajectory(key,dur-1/24)[1]==0
if __name__=='__main__':
    import sys
    verify()
    for show in shows:make(show,'proof' in sys.argv)

