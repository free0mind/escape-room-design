"""Analytic two-bone reach in local bind space, with parent pose composed
explicitly so that background baking never relies on stale viewport matrices."""
from atelier import *
import cinema as ci,people as pp
from cues import *
ARMS={};LAST={}
def vq(r):
    return r if isinstance(r,Q)else Euler(tuple(map(rad,r))).to_quaternion()
def el(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)
def at(t,*pairs):
    if t<=pairs[0][0]:return pairs[0][1]
    if t>=pairs[-1][0]:return pairs[-1][1]
    for (t1,a),(t2,v)in zip(pairs,pairs[1:]):
        if t>t2:continue
        f=el(t,t1,t2)
        return V(a).lerp(V(v),f)if isinstance(v,(tuple,list,V))else a+(v-a)*f
def sub(name):return b.data.objects['LOC-'+name]
def move(name,prop,t,val):key(sub(name),t,prop,val)
def fro(n):return (n-1)*240+1
def charmap():
    for tag,p,r,k in [('M',(3.67,9.18,0),-17,'K'),('L',(14.02,2.84,0),-85,'T'),('U',(7.269,9.542,0),-8,'K'),('V',(8.94,2.457,0),-43,'X'),('N',(6.997,6.169,0),62,'E')]:
        root,arm=pp.cast(tag,p,r,zone=k);ARMS[tag]=arm
        pp.idle(arm,0);put(root,0,p);turn(root,0,rz(r))
        key(root,0,'scale',(1,1,1));LAST[tag]=(p,r)
def writepose(tag,T,p,yaw,d=None,targets=None,sink=0,lean=0):
    arm=ARMS[tag];rp=arm.parent
    put(rp,T,p);turn(rp,T,rz(yaw));key(rp,T,'scale',(1,1,1))
    d=dict(d or {});targets=targets or {}
    bs=arm.data.bones
    q=arm.pose.bones['root']
    q.location=(0,-sink,0);q.keyframe_insert(data_path='location',frame=T)
    if lean:d['spine']=(lean,0,0)
    if sink and tag!='U':
        a=.5*(pp.dims[tag][3]-pp.dims[tag][1]);r=math.degrees(math.acos(max(.1,min(1.,1-sink/(2*a)))))
        for side in ('.R','.L'):
            d.setdefault('thigh'+side,(-r,-7 if side=='.L'else 7,0))
            d.setdefault('calf'+side,(2*r,0,0));d.setdefault('foot'+side,(-r,0,0))
    if tag!='U':
        for side,z in (('.L',1),('.R',-1)):
            d.setdefault('upper'+side,((5 if tag in 'VN'else -6),1*z,0))
            d.setdefault('fore'+side,((-12 if tag in 'VN'else -7),0,0))
    if targets:
        O=vq((0,0,yaw));R=Q();sh=V((0,0,-sink));a=V((0,0,0))
        for n in ['hips','spine','chest']:
            C=bs[n].head_local;sh=sh+R@(C-a);a=C
            R=R@vq(d.get(n,(0,0,0)))
        for side,(pt,normal,hand) in targets.items():
            suff='.'+side
            u,v,h=['upper'+suff,'fore'+suff,'hand'+suff]
            A,B,C=(bs[n].head_local for n in(u,v,h))
            A1=sh+R@(A-a);u0=B-A;v0=C-B
            aa=u0.length;bb=v0.length
            W=O.inverted()@(V(pt)-V(p))-A1
            D=max(abs(aa-bb)+1e-4,min(aa+bb-.002,W.length))
            aim=W.normalized();pole=O.inverted()@V(normal)
            pole=(pole-pole.dot(aim)*aim).normalized()
            l=(aa*aa-bb*bb+D*D)/(2*D)
            delta=aim*l+pole*sqrt(max(1e-7,aa*aa-l*l))
            q1=u0.rotation_difference(delta)
            q2=(q1@v0).rotation_difference(aim*D-delta)
            d[u]=R.inverted()@q1
            d[v]=q1.inverted()@q2@q1
            d[h]=(q2@q1).inverted()@vq(hand)
    for n in ('hips','spine','chest','head','upper.L','upper.R','fore.L','fore.R','hand.L','hand.R','thigh.L','thigh.R','calf.L','calf.R','foot.L','foot.R'):
        if n not in d and (T%240 in (0,1) or n in ('head','spine','chest','hand.L','hand.R')):d[n]=(0,0,0)
    if T%240 in (0,1):
        for j in range(5):
            for end in ('.L','.R'):
                d.setdefault('f%d'%j+end,((10 if tag in 'VN'else 19)+j*3,0,0))
                d.setdefault('tip%d'%j+end,(27,0,0))
    pp.pose(arm,d,T)
def palm(d,side,grip=0,vee=0):
    for j in range(5):
        sign=-1 if side=='R'else 1;v=1 if j==1 or j==2 else 0
        theta=grip*(1-v*vee)
        d['f%d.'%j+side]=(theta*(61 if j!=4 else 33)+6,sign*((1.73-j)*5+(1.5-j)*25*v*vee),3*sign)
        d['tip%d.'%j+side]=(theta*70+7,0,0)
def hide(ch,T):
    for tag in set('VNLMU')-set(ch):
        r=ARMS[tag].parent
        put(r,T,(*LAST[tag][0][:2],-5));key(r,T,'scale',(.001,.001,.001))
def headcam(C,frame,p,aim,lens,tilt=0):
    C.rotation_mode='QUATERNION'
    q=units(p,aim).to_track_quat('-Z','Y')@Q((0,0,1),rad(tilt))
    if C.rotation_quaternion.dot(q)<0:q.negate()
    put(C,frame,p);key(C,frame,'rotation_quaternion',q);key(C.data,frame,'lens',lens)
def mechanic(T,n,u):
    if n==2:
        for k in ('G3','G4'):
            for j in range(2):
                w=gaps[k]['w']/2-.028
                move('Flap-'+k+str(j),'location',T,((j-.5)*w,0,0))
                move('Flap-'+k+str(j),'scale',T,(1,1,1))
        lift=at(u,(0,0),(1,.007),(2.8,.019),(4.37,.019),(5.12,-.019),(5.87,-.013),(6.49,-.018),(9.6,0))
        locom=at(u,(0,-1.13),(1.24,-1.03),(5.14,.31),(5.84,.41),(6.23,.37),(9.91,1.205))
        move('J5-Band','location',T,(0,0,1.63+locom))
        for j in range(11):
            z=1.65+((j-5)*.264+locom+1.452)%2.904-1.452
            move('J5-Tile%02d'%j,'location',T,(0,0,z))
        for k in ('a','b'):move('T1'+k+'-Carrier','location',T,(0,0,.285+lift))
        return lift
    if n==7:
        bank=at(u,(0,0),(1.15,-.75),(4.73,-1.30),(7.3,-.83),(9.89,0))
        for k in ('a','b'):move('T2'+k+'-Carrier','rotation_euler',T,(rad(bank),0,0))
        return bank
    if n==1:
        d=at(u,(0,-.231),(2.978,-.058),(3.371,-.067),(5.69,.131),(6.02,.122),(7.8,.122),(8.41,-.062),(8.82,-.041),(9.26,-.051))
        move('J1-Carrier','location',T,(d,0,0))
        for i in range(4):
            jump=el(u,7.76,8.259)if i==3 else 0
            nod=.038*sin(4.7*u+i*.43)
            move('J1-Coat'+str(i+1),'rotation_euler',T,(.018*cos(u*6+i)+jump*.094,.022*cos(4.5*u+i)+.096*sin((u-7.8)*8)*jump,(i-1)*.028+nod+.35*jump))
            if i==3:move('J1-Coat4','location',T,(1.041,.253*jump,.922+.031*jump))
        for j,t in enumerate((-1,1)):
            a=u-.19*j;o='J1-Palm'+str(j)
            y=at(a,(0,.061),(5.28,.061),(6.42,-.013),(6.706,-.192),(7.46,-.175))
            z=at(a,(0,.8),(5.28,.8),(6.347,1.146),(6.711,1.11),(7.03,.944),(7.72,.9))
            x=at(a,(0,.071),(5.28,.071),(6.46,.182),(7.073,.136),(7.63,.122))
            move(o,'location',T,(x*t,y,z))
            move(o,'rotation_euler',T,(-el(a,5.31,6.39)*.89+el(a,6.39,6.94)*1.03,.298*t,1.404*j*(1-el(a,5.31,6.796))))
    if n==3:
        for i in range(11):
            v=u-.029*i
            ang=at(v,(0,5),(1.19,5),(2.05,23),(2.53,18),(3.18,18),(4.06,87),(4.45,79),(4.78,84),(8.988,84),(9.344,9),(9.6,14))
            move('J6-%02d'%i,'rotation_euler',T,(rad(ang),0,0))
            open=el(u,4.299,5.891)*(1-el(u,8.003,9.143))
            move('J6-%02d'%i,'location',T,(0,0,(.69+.182*i)*(1-open)+(2.337+.039*i)*open))
    if n==4:
        f=at(u,(0,1),(1.34,1),(3.376,.502),(3.8,.47),(4.927,.47),(6.234,1),(6.66,.957),(7.1,1))
        move('J3-Quilt','scale',T,(1,1,f))
        slip=at(u,(0,0),(1.699,.0),(3.771,.132),(6.346,.135),(7.68,-.016),(8.91,0))
        put(ROOTS['B04'],T,(12.359-.56*slip,9-slip,.487+.166*f))
        turn(ROOTS['B04'],T,(.46*slip,.32*slip,rad(-7)-1.25*slip))
    if n==5:
        v=at(u,(0,0),(1.45,0),(2.3,-15),(2.79,-9),(3.81,-18),(5.55,-9),(5.74,-41),(6.02,-16),(6.36,-27),(6.611,-12),(7.479,-11))
        move('J4-Grate','rotation_euler',T,(rad(v),0,0))
        y=at(u,(0,.283),(4.76,.254),(5.72,.046),(6.11,.004))
        x=at(u,(0,.344),(5.222,.36),(6.19,.301))
        move('J4-Scarf','location',T,(x,y,1.091))
        move('J4-Scarf','scale',T,(1,1,.36+.64*el(u,5.1,6.11)))
        move('J4-Scarf','rotation_euler',T,(0,(.34*sin((u-5.62)*8.6))*el(u,5.61,5.93)*(1-el(u,6.0,9.4)),0))
    if n==8:
        v=at(u,(0,.006),(3.069,.006),(3.51,.087),(7.23,.932),(8.161,.991),(8.43,.977),(8.64,.997))
        move('J2-Gate','scale',T,(1,1,v))
def home(T):
    for k in ('G3','G4'):
        for j in range(2):
            w=gaps[k]['w']/2-.028
            move('Flap-'+k+str(j),'location',T,((2*j-1)*w,0,0))
            move('Flap-'+k+str(j),'scale',T,(.048,1,1))
    for k in ('a','b'):
        move('T1'+k+'-Carrier','location',T,(0,0,.285));move('T2'+k+'-Carrier','rotation_euler',T,(0,0,0))
    move('J5-Band','location',T,(0,0,1.63))
    for j in range(11):move('J5-Tile%02d'%j,'location',T,(0,0,1.65+(j-5)*.264))
    move('J1-Carrier','location',T,(0,0,0))
    for j in range(2):
        move('J1-Palm'+str(j),'location',T,((j*2-1)*.076,.065,.788));move('J1-Palm'+str(j),'rotation_euler',T,(0,0,0))
    move('J1-Coat4','location',T,(1.041,0,.922))
    for i in range(4):move('J1-Coat'+str(i+1),'rotation_euler',T,(0,0,(i-1)*.028))
    move('J2-White','scale',T,(1,1,.007));move('J2-Gate','scale',T,(1,1,.007))
    for i in range(11):
        move('J6-%02d'%i,'rotation_euler',T,(rad(79),0,0))
        move('J6-%02d'%i,'location',T,(0,0,.69+.182*i))
    move('J3-Quilt','scale',T,(1,1,1))
    put(ROOTS['B04'],T,(12.359,9,.653));turn(ROOTS['B04'],T,(0,0,rad(-7)))
    move('J4-Grate','rotation_euler',T,(0,0,0));move('J4-Scarf','location',T,(.315,-.003,1.08))
    move('J4-Scarf','rotation_euler',T,(0,0,0));move('J4-Scarf','scale',T,(1,1,1))
