"""ST12 | 共用几何基准，米，南西外墙角为零点。"""
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
OUT=BASE/'deliverables'
BUILD=BASE/'.build'
DEPT={p.name[:2]:p for p in OUT.iterdir() if p.is_dir()}
X=(0,4.8,10.2,15)
H=3.4
# 房间名，西南东北坐标
rooms={'R1':('接风站',0,0,4.8,4.2),'R2':('下行罐笼',4.8,0,10.2,4.2),'R3':('调度室',10.2,0,15,4.2),'R4':('隔离病房',10.2,5.8,15,10),'R5':('回升舱',4.8,5.8,10.2,10),'R6':('北闸站',0,5.8,4.8,10),'K':('检修廊',0,4.2,15,5.8)}
mids={r:((x+u)/2,(y+v)/2) for r,(name,x,y,u,v) in rooms.items()}
walls=[]; doors={}; windows={}
def wall(id,a,b,c,horizontal,th,holes):
    s=b
    for key,t,width,side in sorted(holes,key=lambda h:h[1]):
        p,q=t-width/2,t+width/2
        assert p>=s-1e-5 and q<=c+.001,(id,key,p,q,s)
        if p>s+.001:walls.append((id,*((s,a,p,a) if horizontal else (a,s,a,p)),th))
        d=(*((t,a) if horizontal else (a,t)),width,side)
        (windows if key.startswith('V') else doors)[key]=d
        s=q
    if s<c:walls.append((id,*((s,a,c,a) if horizontal else (a,s,a,c)),th))
wall('S',.08,0,15,True,.16,[('E1',1.02,1.24,'S'),('E2',9.43,1.16,'S')])
wall('N',9.92,0,15,True,.16,[('E5',9.43,1.16,'N')])
wall('W',.08,.16,9.84,False,.16,[('W0',5.,1.46,'W'),('E6',8.52,1.24,'W')])
wall('E',14.92,.16,9.84,False,.16,[('E3',1.36,1.24,'E'),('E0',5.,1.46,'E'),('E4',8.64,1.24,'E')])
for i,y in enumerate([4.2,5.8]):
    a,b,c=('1','2','3') if i==0 else ('6','5','4')
    wall('K'+str(i),y,.16,14.84,True,.14,[('S'+a,1.16,1.14,'S' if not i else 'N'),('V'+a,3.03,2.54,'wall'),('S'+b,5.64,1.20,'S' if not i else 'N'),('V'+b,8.15,3.28,'wall'),('V'+c,11.99,2.84,'wall'),('S'+c,14.06,1.2,'S' if not i else 'N')])
for x,lo,hi in [(4.8,'D12','D56'),(10.2,'D23','D45')]:
    wall('P',x,.16,4.13,False,.14,[(lo,2.65,1.22,'E')])
    wall('P',x,5.87,9.84,False,.14,[(hi,7.39,1.22,'W')])
# Machinery, scenics, and hand props. Rotation CCW; width, depth, height, center x y, base z.
props={}
def prop(n,r,k,label,x,y,w,d,h,angle=0,z=0):
    props[n]=dict(room=r,kind=k,label=label,x=x,y=y,w=w,d=d,h=h,a=angle,z=z)
prop('P01','R1','table','观测员木桌',2.76,.60,1.68,.70,.80,180)
prop('P02','R1','radio','野外收发机',2.55,.60,.61,.38,.34,180,.8)
prop('P03','R1','enamel','蓝边搪瓷盆',3.28,.62,.43,.43,.14,0,.8)
prop('P04','R1','locker','旧衣柜',.46,3.06,1.44,.51,2.14,90)
prop('P05','R1','meter','风速记录仪',.385,1.61,.95,.43,1.38,90)
prop('P06','R1','fan','风沙排风机',4.59,1.04,1.43,.22,1.43,-90,1)
prop('G1','R1','vent','回风口与软袖替身',3.03,4.015,2.50,.20,2.78,0,.10)
prop('P07','R1','lamp','折臂台灯',2.08,.52,.30,.30,.54,180,.8)
prop('P08','R1','case','转运箱',4.03,.67,.61,.54,.48)
# two independent bench units plus a fixed seat. Either bank can stay still.
for r,s,y,a in [('R2','T1',1.02,180),('R5','T2',8.98,0)]:
    for i,(x,n) in enumerate([(5.74,3),(7.40,3)]):
        prop(s+chr(65+i),r,'roll' if s=='T1' else 'lift',('摆台' if s=='T1' else '升沉')+'三联席',x,y,1.61,.91,1.35,a)
    prop(s+'F',r,'fixed','固定座',8.52,y,.56,.83,1.27,a)
    prop('G'+r[1],r,'shaft' if r=='R2' else 'cage','井道标带' if r=='R2' else '信号格窗',8.15,4.01 if r=='R2' else 5.99,3.24,.21,2.80,0 if r=='R2' else 180,.04)
    prop('P09' if r=='R2' else 'P10',r,'meter','层位表',9.98,3.65 if r=='R2' else 6.35,.78,.30,1.22,-90,1.)
    prop('P11' if r=='R2' else 'P12',r,'cabinet','配电箱',5.02,1.10 if r=='R2' else 8.9,1.08,.14,.73,90,2.10)
prop('P13','R3','console','救援调度台',12.32,.64,2.68,.89,1.24,180)
prop('P14','R3','crt','双向监视器',12.87,.64,.72,.55,.57,180,1.24)
prop('P15','R3','mic','鹅颈播音麦克风',11.82,.68,.24,.24,.49,180,1.24)
prop('P16','R3','reel','开盘录音机',10.55,1.11,1.34,.49,1.9,90)
prop('P17','R3','cabinet','车场联络配线柜',14.66,2.98,1.27,.32,2.16,-90)
prop('G3','R3','blind','观察百叶',11.99,4.01,2.81,.20,2.79,0,.03)
prop('P18','R4','bed','隔离床与床垫',12.01,9.12,2.13,.97,1.05)
prop('P19','R4','iv','输液架',10.62,9.28,.51,.51,2.12)
prop('P20','R4','cart','器械车',13.06,6.67,1.02,.61,.93,-90)
prop('P21','R4','enamel','缺口搪瓷盆',13.08,6.75,.44,.44,.15,0,.93)
prop('P22','R4','crt','床头录像监视器',13.60,9.32,.77,.52,.61,0,.89)
prop('P23','R4','table','录像台',13.66,9.39,1.01,.72,.89)
prop('P24','R4','vhs','病区磁带',13.79,9.18,.19,.11,.026,0,1.5)
prop('G4','R4','glass','夹层观察玻璃',11.99,5.99,2.81,.20,2.79,180,.03)
prop('G5A','R5','lever','总调度手柄',6.402,6.03,.212,.25,.58,180,1.05)
prop('G6','R6','gate','北闸双页景门',3.03,6.075,2.54,.36,2.92,180,.02)
prop('P25','R6','console','北闸泵站控制台',2.65,9.37,2.62,.82,1.24)
prop('P26','R6','enamel','接雨盆',2.05,9.39,.46,.46,.16,0,1.24)
prop('P27','R6','meter','风压表',.38,6.88,1.33,.40,1.83,90)
prop('P28','R6','locker','救护装备箱',4.36,9.11,.98,.53,2.21,-90)
prop('P29','R6','mic','北站通话器',3.33,9.4,.2,.2,.4,0,1.24)
prop('P30','R3','lamp','台面检修灯',11.34,.57,.28,.26,.53,180,1.24)
prop('P31','R4','enamel','床沿旧脸盆',12.7,9.0,.40,.40,.14,0,.6465)
# Mapped wall fixtures
for i in range(1,7):
    r='R'+str(i); x,y=mids[r]
    prop('L'+str(i),r,'tube','检修笼灯',x,y,1.74,.31,.19,0,3.02)
    prop('Q'+str(i),r,'speaker','广播号角',x,3.90 if i<4 else 6.10,.52,.34,.35,0 if i<4 else 180,2.95)
for k in props:
    p=props[k]
    if p['a'] in (90,-90):p['dx'],p['dy']=p['d'],p['w']
    else:p['dx'],p['dy']=p['w'],p['d']
# numeric control IDs are printed on drawings
devices={'G1':(3.03,4.02),'G2':(8.15,4.02),'G3':(11.99,4.02),'G4':(11.99,5.98),'G5':(8.15,5.98),'G6':(3.03,6.08),'T1':(6.57,1.02),'T2':(6.57,8.98),'VHS':(13.60,9.32),'AIR':(4.56,1.04),'RF':(12.32,.64)}

# Architectural service zones. These are reserved space only, not certified fire or ventilation equipment.
def service_marks(i):
    r='R'+str(i);nm,x,y,u,v=rooms[r];mx,my=mids[r];sgn=1 if i<4 else -1
    callXY=[(.19,.76),(10.10,1.62),(14.80,2.16),(14.80,7.71),(10.10,8.38),(.19,9.54)]
    return [('Q'+str(i),mx,my+1.8*sgn,3.125,'AUDIO','号角／主通话'),
          ('A'+str(i),mx-1.01,my-1.77*sgn,2.65,'AUDIO','环境后区'),
          ('C'+str(i)+'a',x+.40,y+.41,2.89,'MEDIA','低照度摄像'),
          ('C'+str(i)+'b',u-.38,v-.38,2.89,'MEDIA','反打摄像'),
          ('L'+str(i),mx,my,3.02,'LIGHT','顶灯／审图'),
          ('LX'+str(i),mx-.65,my+.68*sgn,2.96,'LIGHT','局部切光'),
          ('SA'+str(i),mx+.97,my+.48*sgn,3.24,'AIR','独立送风'),
          ('RA'+str(i),mx-.48,my-1.26*sgn,3.24,'AIR','消声回风'),
          ('X'+str(i),*callXY[i-1],1.10,'CALL','场内停演呼叫')]


# Removable wall linings. All distances in metres. Facing local -Y, anchor at the centre of the backplate.
dress={
 'J1':('R1','风暴挂图与原始观测纸',3.104,.192,1.744,180),
 'J2':('R2','南井通风槽与下降标',6.945,.196,1.728,180),
 'J3':('R3','模拟接线板与录音目录',12.435,.203,2.239,180),
 'J4':('R4','病床铃与录音提示',11.942,9.798,1.712,0),
 'J5':('R5','北井层位导轨与上行标',6.953,9.805,1.719,0),
 'J6':('R6','北闸风压支路',4.507,5.897,1.685,180),
}

