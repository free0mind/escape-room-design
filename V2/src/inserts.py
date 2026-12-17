"""Editorial masters for the illuminated walk-through and the two virtual drive studies."""
from moviola import *
from bisect import bisect_right
TOUR=D['04']/'空场摄影_60秒.mp4'
STOPS=[('H','风沙嵌进木窗'),('F','风斗的叶轮'),('X','返程仍是这里'),('E','回风窗之前'),('E','还在走的带子'),('E','藏在头顶的记号'),('W','西折廊'),('A','洗印室'),('A','松脱的胶片'),('R','东岔廊'),('B','留在枕套上的印'),('C','空下来的照片')]
def stroll():
    m=Trackmix(60,'walk')
    m.add('S03',0,-1,0,30,60,.63,3.48)
    for v in [(1,0,-10,.48,8.25),(20,2.74,-12,-.32),(7,4.12,-13,.34,6.01,0,.88,.81),(4,9.88,-10,.4),(5,10.38,-11,-.1,4.91),(11,15,-10,-.58,15,0,.64,1.25),(6,19.69,-10,-.12),(25,28.43,-15,.24),(19,30,-13,.57),(8,32.73,-15,-.54),(24,34.8,-11,.38,9.89,0,.65,.82),(32,41.17,-15,-.21),(18,45.38,-14,-.25),(7,45,-16,.24,6.3,2,.4,.9),(15,51.8,-14,.45),(25,57.32,-11,-.14)]:
        m.effect(*v)
    wav=m.write(-20.5)
    chap=[(5*i,'%02d   '%(1+i)+NAMES[z]+' · '+s)for i,(z,s)in enumerate(STOPS)]
    write_subs(TOUR,[(t+.25,t+4.58,s)for t,s in chap])
    csvfile(TOUR.with_name('空场摄影.csv'),['段','区','场景','镜头','秒','始帧','末帧'],[(i+1,k,NAMES[k],s,5*i,i*120+1,i*120+120)for i,(k,s)in enumerate(STOPS)])
    c=Cut('walk',TOUR,60,'十二号站 · 空场摄影','十二段照明检视。角色隐去，沿实景模型内的摄影轨移动。',chap,wav,crf=16)
    for i in range(1440):
        a=negative('K%d'%(1+i//120),(i%120)/24)
        c.frame(fade(a,edge(i,0,1439,11,22)))
    c.close()
AIMS=[1,44,175,285,365,423]
A_MIN=['整联','抽出外罩','螺纹副','三席联动','导柱','合装']
B_MIN=['整联','抽出外罩','末级齿轮','转矩传递','轴套','合装']
INTRO=[
 ('井舱升沉','X  /  09:12','三席一联，整架沿四角导柱上下移动。','外罩移开，能看见底梁和承架之间的推筒。','电机经同步带带动丝杠，受约束的螺母推动座架。','井壁向上掠过，三席从最高点一同下沉。','四角柱芯在衬套内滑动，承架回到起点。','查看合装外观。实物载人前须另行设计和验证。'),
 ('放映席俯仰','C  /  51:12','三席一联，整架绕一根水平通轴俯仰。','外罩移开，能看见偏置的输入轴和两端支座。','小轮 18 齿，大轮 36 齿。通轴反向转过输入角的一半。','两只摇臂带动三席前倾，额前的手指逐渐分开。','轴端回转。左右两端各自采样，核对回中。','查看合装外观。实物载人前须另行设计和验证。')]
LABELS=[
 [('20','联合承架','01','底梁'),('04','前罩','25','推筒'),('09','主动轮','10','丝杠'),('25','推筒','20','联合承架'),('06','导向座','24','四角柱芯'),('图纸','M01 – 03','信号','E03')],
 [('20','联合承架','01','底梁'),('04','前罩','06','支承'),('09','输入齿轮','10','输出齿轮'),('24','通轴','20','联合承架'),('06','支承','24','通轴'),('图纸','M04 – 06','信号','E04')]]
def studyfile(tag):return D['05']/('机电演示_'+tag+'.mp4')
@lru_cache(2)
def readout(tag):
    p=D['05']/'十秒刚体取样.csv'
    rows=[r for r in csv.DictReader(p.open(encoding='utf-8-sig'))if r['机型']==tag]
    assert [int(r['帧'])for r in rows]==list(range(180,421))
    return np.array([float(r['视觉目标'])for r in rows])
def hud(a,tag,j):
    b=tag=='T2';seq=B_MIN if b else A_MIN;loc=max(0,bisect_right(AIMS,j)-1)
    series=readout(tag)
    once=INTRO[b];k=bound(j-180,0,240);d=series[k]
    t=flat(color='#101c1d')
    box(t,0,108,1536,864,'#2e4447')
    stamp(t,cv.resize(a,(1536,864),interpolation=cv.INTER_AREA),0,108)
    badge(t,48,29,.97)
    title(t,126,34,'十二号站',36,'t',PAPER,4)
    title(t,342,40,'传动原理演示',26,'b',DUST,3)
    for n,h in enumerate(seq):
        x=740+178*n;c=WHITE if loc==n else DULL
        title(t,x,47,'%02d'%(n+1),20,'n',RED if loc==n else DULL)
        title(t,x+42,41,h,25,'b',c)
        if loc==n:box(t,x,89,142,3,RED)
    x=1580
    title(t,x,143,tag,62,'f',RED,2)
    title(t,x+87,157,once[1],25,'n',CYAN)
    title(t,x,226,once[0],44,'t',CREAM,4)
    title(t,x,300,'剖视讲解   /   罩件暂隐'if 175<=j<423 else('虚拟分解   /   三联席'if 18<=j<175 else'外观检视   /   三联席'),24,'c',DUST)
    ln(t,x,352,1868,352,'#46605f')
    a0,s0,a1,s1=LABELS[b][loc]
    for o,(ii,ss)in enumerate([(a0,s0),(a1,s1)]):
        y=388+o*57
        title(t,x,y,ii,25,'n'if ii.isdigit()else'b',CYAN)
        title(t,x+64,y-2,ss,28,'b',PAPER,2)
    ln(t,x,514,1868,514,'#46605f')
    title(t,x,550,'俯仰目标'if b else'升沉目标',24,'c',DUST,2)
    text0='%+.2f'%d if abs(d)>=.005 else'0.00'
    n=title(t,x,607,text0,55,'n',WHITE)
    title(t,x+n+18,605 if b else 624,'°' if b else 'mm',32 if b else 26,'b',CYAN)
    left=x+1;right=1867;w=right-left
    for r in range(11):
        ln(t,left+w*r/10,704,left+w*r/10,836,'#364e50')
    box(t,left,round(719 if b else 769),w,1,'#587371')
    pts=np.array([[round(left+w*n/240),round(719-78*v if b else 769-2.92*v)]for n,v in enumerate(series)],np.int32)
    for s,h,r in [(pts,'#648481',2),(pts[:k+1],CYAN,3)]:
        if len(s)>1:cv.polylines(t,[s],False,bgr(h),r,cv.LINE_AA)
    cur,cy=pts[k]
    ln(t,cur,696,cur,850,RED,2)
    cv.circle(t,(int(cur),int(cy)),6,bgr(WHITE),-1,cv.LINE_AA)
    title(t,x,878,'动作',22,'b',DUST);title(t,x+58,880,'%05.2f s'%(k/24),22,'m',DUST)
    title(t,1868,879,'%03d f'%j,22,'n',DUST,0,'r')
    ln(t,1536,108,1536,972,'#476567')
    title(t,769,1009,once[2+loc],32,'b',WHITE,1,'m')
    title(t,1724,1014,'模型值  /  不可施工',23,'b',RED,0,'m')
    box(t,0,1073,round(1920*j/480),7,RED)
    return t
def drive(tag):
    b=tag=='T2';full=studyfile(tag);once=INTRO[b]
    names=B_MIN if b else A_MIN
    at=[(x-1)/24 for x in AIMS]+[20]
    chap=[(at[i],x)for i,x in enumerate(names)]
    write_subs(full,[(at[i],at[i+1],s)for i,s in enumerate(once[2:])])
    m=Trackmix(20,tag)
    m.add('S03',0,-2,0,63 if b else 9,20,.24,1.42)
    for z in [(3,.3,-14),(13,2,-12,-.52),(26,5.46,-13,.4),(22,7.14,-13),((24 if b else 5),7.48,-15,-.4,9.5),(14,17.64,-11,.18)]:
        m.effect(*z)
    m.actual(7 if b else 2,179/24,10,0,-9)
    audio=m.write(-21)
    c=Cut(tag,full,20,tag+' · '+once[0],'分解演示。原理审查模型，不能据此载人。',chap,audio,crf=15)
    for j in range(1,481):c.frame(hud(negative(tag,(j-1)/24),tag,j))
    c.close()
def trial():
    ns=[1,90,246,311,392,480]
    for tag in ['T1','T2']:
        def draw(j):
            src= j if j!=480 else 1
            return hud(sample(D['05']/'分解'/f'{tag}_{src:03d}.jpg'),tag,j)
        board(tag,ns,2,525,fun=draw)
if __name__=='__main__':
    for q in sys.argv[1:]:
        if q=='test':trial()
        elif q=='walk':stroll()
        elif q in ['T1','T2']:drive(q)
        else:raise KeyError(q)
