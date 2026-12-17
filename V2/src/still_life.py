"""Small machines, worn furniture and handled props. Local front points south."""
from atelier import *
up=(pi/2*-1,0,0) # card normal +Z
def stud(g,p,r=.011,axis=1,m='steel'):
    g.stem(p,r,r*.55,m,8,axis)
    if r>=.009:
        a=list(p);a[axis]+=(-1 if axis==1 else 1)*r*.31
        d=[r*1.35,r*.17,r*.17]
        if axis==0:d[0],d[1]=d[1],d[0]
        g.box(a,d,'nut',0,(0,.39,0)if axis==1 else (0,0,0))
def plate(g,p,w,id,th=.014,frame='darkmt'):
    x,y,z=p;h=w/3
    g.box(p,(w,th,h),frame,min(.005,th*.32))
    g.card((x,y-th*.52-.001,z),w*.975,h*.955,'sign%02d'%id)
    if w>.31:
        for j in (-1,1):stud(g,(x+j*w*.44,y-th*.54-.001,z),w*.011)
def loops(g,p,w,d,h,r,m='steel'):
    x,y,z=p
    g.line([(x-w/2,y,z),(x-w/2,y-d*.7,z+h*.88),(x-w*.37,y-d,z+h),(x+w*.37,y-d,z+h),(x+w*.5,y-d*.7,z+h*.88),(x+w/2,y,z)],r,m,9,3)
def dial(g,p,r=.09,t=0):
    x,y,z=p
    g.stem((x,y+.012,z),r*1.052,.075,'darkmt',32,1,.005)
    g.disc((x,y-.027,z),r,'dial%d'%t)
    g.tor((x,y-.029,z),r,.008,'brass' if t==0 else 'steel',(0,1,0),36)
    g.stem((x,y-.030,z),r*.079,.012,'iron',18,1)
def switch(g,p,c='lit0'):
    x,y,z=p
    g.stem((x,y,z),.028,.044,'nut',16,1)
    g.tor((x,y-.024,z),.021,.004,'steel',(0,1,0),16)
    g.ell((x,y-.026,z),(.02,.012,.02),c,16,7)
def flange(g,p,r,d=(0,1,0),m='iron',n=8):
    p=V(p);d=V(d).normalized()
    u,v=basis(d)
    g.cyl(p-.012*d,p+.012*d,r,m,24)
    for k in range(n):
        c=p+.79*r*(cos(tau*k/n)*u+sin(tau*k/n)*v)
        g.cyl(c-.018*d,c+.018*d,r*.088,'nickel',6,sm=False)
def wheel(g,p,r=.195,metal='ruby',spin=0):
    o=V(p)
    g.tor(o,r,.018,metal,(0,1,0),36,9)
    g.stem(o,.041,.081,'iron',16,1)
    g.stem(o-V((0,.049,0)),.026,.024,'bronz',6,1)
    for k in range(5):
        d=tau*k/5+spin;q=V((cos(d)*r,0,sin(d)*r))
        g.cyl(o+V((0,.023,0)),o+q,.011,metal,10,.008)
def cable(g,p,r,nturns,dz,m='black',e=.003):
    x,y,z=p
    g.line([(x+r*cos(i/7*tau),y+r*sin(i/7*tau),z+i*dz/(nturns*7))for i in range(nturns*7+1)],e,m,6)
def bedrail(g,x):
    g.line([(x,-.85,.09),(x,-.85,.83),(x,-.74,.94),(x,.74,.94),(x,.85,.83),(x,.85,.09)],.021,'ivory',10,3)
def cushion(g,p,w,d,h,m='seat',phase=0):
    # tuft with hand-pinched corners, welts and covered buttons
    x,y,z=p
    F=lambda t:math.copysign(abs(t)**.42,t)
    def point(t,r,k):
        u=cos(t);v=sin(t)
        return (x+F(u)*w*.5*r,y+F(v)*d*.5*r,z+h*(k+sin(16*t+phase)*.013+r**2*.03*sin(25*t)))
    gg=[[point(i*tau/48,r,k)for i in range(48)]for r,k in [(.90,-.50),(.97,-.46),(1,-.32),(1,.18),(.98,.32),(.92,.44),(.7,.48),(.44,.49),(.26,.505),(.08,.51)]]
    g.ringmesh(gg,m,True)
    for k in [-.3,.25]:
        g.line([point(i*tau/48,1,k)for i in range(49)],.003,'umber'if m=='seat'else m,6)
def camera(g):
    g.box((0,0,.048),(.152,.057,.088),'leather'if 'leather' in MATS else 'vinyl',.009,k=3)
    for z in (.013,.089):g.box((0,0,z),(.153,.059,.014),'tin',.005)
    g.box((0,.0,.096),(.063,.047,.018),'steel',.005)
    for x in (-.059,.052):
        g.stem((x,.004,.103),.015,.015,'silver',32,2,.002)
        for i in range(16):
            g.stem((x+.014*cos(tau*i/16),.004+.014*sin(tau*i/16),.102),.0012,.010,'graphite',6)
    g.lathe((-.005,-.028,.046),[(.042,0),(.042,.007),(.035,.009),(.035,.02),(.031,.043),(.031,.052),(.021,.053)],'steel',48,(0,-1,0))
    for i,r in enumerate([.037,.035,.033,.03]):
        g.stem((-.005,-.04-.013*i,.046),r,.008,'black' if i!=1 else 'steel',40,1,.0015)
    for i in range(36):
        g.stem((-.005+.032*cos(tau*i/36),-.063,.046+.032*sin(tau*i/36)),.00125,.01,'nut',6,1)
    g.disc((-.005,-.084,.046),.026,'lens2')
    g.disc((-.005,-.085,.046),.021,'lens')
    g.tor((-.005,-.086,.046),.018,.001,'bronz',(0,1,0),32)
    g.ell((-.006,-.086,.046),(.014,.004,.014),'lens',24,10)
    g.box((.018,-.031,.091),(.016,.009,.012),'lens',.001)
    g.card((-.048,-.031,.090),.038,.011,'sign08')
    g.stem((.029,-.012,.106),.007,.013,'black',16)
    g.stem((.029,-.012,.11),.005,.008,'ruby',16)
    g.stem((.056,-.031,.042),.006,.006,'brass',12,1)
    g.line([(.056,-.035,.042),(.061,-.036,.021)],.002,'tin')
    for sign in [-1,1]:
        g.tor((sign*.078,.003,.076),.006,.0012,'brass',(0,1,0),12)
    g.line([(-.08,0,.076),(-.106,.036,.017),(-.162,-.013,.006),(-.087,-.104,.006),(.055,-.116,.005),(.14,-.06,.005),(.098,.019,.008),(.078,.003,.075)],.004,'boot',8,4)
def frame(g,w=.261,h=.18,chrome='bronz'):
    g.box((0,0,h/2),(w,.018,h),'umber',.003)
    g.box((0,-.01,h/2),(w-.015,.004,h-.015),'paper',.001)
    g.card((0,-.0128,h/2),w-.024,h-.028,'photo')
    for k in (-1,1):
        g.box((k*(w/2-.006),-.011,h/2),(.012,.01,h),chrome,.002)
        g.box((0,-.011,h/2+k*(h/2-.006)),(w,.01,.012),chrome,.002)
    g.line([(-.03,.007,.14),(0,.064,.003),(.041,.064,.003),(.04,.007,.134)],.004,'darkmt')
def tripod(g,h=1.275):
    for j in range(3):
        a=tau*j/3-.6;u=V((cos(a),sin(a),0))
        q=u*.35;v=V((0,0,h-.22))+.06*u
        g.cyl(q,mix(q,v,.58),.013,'silver',12);g.cyl(v,mix(q,v,.52),.020,'graphite',12)
        for k in (.03,.5,.55,.97):g.cyl(mix(q,v,k),mix(q,v,k+.034),.022,'black',12)
        g.cyl(mix(q,v,.54),(0,0,.59),.007,'iron')
    g.stem((0,0,h*.74),.021,h*.50,'steel')
    g.stem((0,0,h-.24),.071,.084,'black',18,2,.009)
    g.box((0,0,h-.051),(.098,.062,.085),'black',.014)
    g.cyl((.032,-.008,h-.054),(.08,.212,h-.129),.011,'steel')
    g.cyl((.08,.21,h-.129),(.096,.28,h-.16),.018,'black')
    g.box((0,0,h-.006),(.147,.096,.012),'iron',.004)
def bag(g):
    g.box((0,0,.142),(.35,.173,.265),'umber',.034,k=4)
    g.box((0,-.052,.207),(.354,.124,.144),'hide',.024,k=3)
    for x in (-.106,.106):
        g.box((x,-.117,.132),(.042,.014,.139),'boot',.004)
        g.box((x,-.128,.147),(.052,.009,.055),'brass',.004)
        g.box((x,-.135,.147),(.039,.009,.034),'black',.002)
        stud(g,(x,-.139,.113),.008)
    plate(g,(0,-.12,.207),.111,9,.005)
    loops(g,(0,-.01,.27),.144,.017,.06,.014,'boot')
    g.line([(-.167,.011,.206),(-.21,.002,.074),(-.20,-.177,.013),(-.018,-.25,.016),(.21,-.174,.011),(.2,.03,.022),(.178,.036,.21)],.009,'boot',8,6)
def phone(g):
    g.box((0,0,.043),(.248,.232,.072),'vinyl',.023,k=3)
    g.box((0,.01,.086),(.218,.181,.075),'jade',.026,(.21,0,0),3)
    p=(0,-.017,.125);nor=V((0,-.30,.954))
    g.cyl(V(p)-.011*nor,V(p)+.009*nor,.081,'bronz',36)
    g.cyl(p,V(p)+.013*nor,.073,'black',36)
    g.cyl(p,V(p)+.017*nor,.033,'pulp',36)
    for i in range(10):
        r=i*.521+.165;t=V(p)+.054*V((cos(r),sin(r)*.954,sin(r)*.3))
        g.cyl(t,t+.017*nor,.012,'tin');g.cyl(t,t+.018*nor,.009,'ink')
    for x in (-.074,.074):
        g.box((x,.074,.153),(.023,.071,.109),'black',.007)
    g.line([(-.137,.041,.166),(-.112,.054,.21),(-.054,.064,.213),(0,.066,.216),(.054,.064,.213),(.112,.054,.21),(.137,.041,.166)],.020,'black',14,4)
    for k in (-1,1):
        g.lathe((k*.137,.04,.166),[(.041,-.014),(.043,0),(.036,.019),(.025,.034)],'vinyl',22,(0,.36,1))
        g.tor((k*.137,.04,.166),.043,.004,'darkmt',(0,.36,1))
    g.line([(-.137,.04,.167),(-.193,.06,.11),(-.201,-.054,.029),(-.158,-.139,.019),(-.11,-.156,.01)],.005,'black',8,4)
    g.line([(-.11+.230*i/144,-.157+.011*cos(i*tau/8),.015+.011*sin(i*tau/8))for i in range(145)],.003,'vinyl',6)
    g.line([(.12,-.157,.012),(.148,-.108,.02),(.11,-.052,.043)],.003,'vinyl',6,4)
def tape(g):
    g.box((0,0,.01),(.107,.068,.018),'graphite',.004)
    g.box((0,.002,.020),(.098,.04,.003),'pulp',.001)
    g.box((0,0,.022),(.059,.014,.002),'vinyl')
    for k in (-1,1):
        g.stem((k*.021,0,.024),.010,.005,'tin',18)
        g.stem((k*.021,0,.027),.0055,.003,'nut',6)
    for i in range(4):g.stem((.046*(1-i%2*2),.028*(1-i//2*2),.02),.002,.005,'iron',8)
    g.box((0,.017,.022),(.072,.005,.003),'ribbon')
def records(g):
    g.box((0,0,.037),(.255,.338,.074),'graphite',.013)
    g.box((0,.054,.082),(.242,.204,.026),'steel',.007)
    for i in range(10):
        g.box((0,.082+.006*i,.098),(.190,.003,.006),'black',.001)
    g.box((0,.019,.098),(.142,.077,.014),'vinyl',.004)
    for u in (-1,1):g.stem((u*.033,.022,.105),.019,.005,'tin',22)
    g.box((.045,-.065,.079),(.060,.017,.011),'lit0',.002)
    for i in range(6):
        g.box((-.094+.037*i,-.111,.08),(.031,.056,.028),'ruby'if i==1 else 'ivory',.004)
def papers(g,n=5,typ=0):
    for j in range(n):
        a=rng.uniform(-.15,.15)
        g.box((0,0,.002+j*.0016),(.206,.278,.0014),'paper',0,(0,0,a))
    g.card((0,0,n*.0016+.002),.201,.272,'page%d'%typ,(-pi/2,0,a)) # up on table
def can(g,sn=False):
    if sn:
        g.lathe((0,0,0),[(.092,.003),(.128,.006),(.129,.019),(.119,.046),(.108,.472),(.118,.482),(.118,.495),(.103,.5)],'tin',42)
        for z in (.026,.043,.48):g.tor((0,0,z),.119,.005,'steel')
        g.stem((0,0,.502),.102,.004,'pitch',32)
        g.tor((0,0,.48),.099,.016,'bone' if 'bone'in MATS else 'wrap')
    else:
        g.stem((0,0,.059),.052,.116,'olive'if 'olive'in MATS else 'teal',19)
        for i in (.014,.027,.094,.112):g.tor((0,0,i),.053,.0027,'iron',n=18,k=5)
        g.stem((0,0,.118),.049,.004,'steel',24)
def cup(g):
    g.lathe((0,0,0),[(.041,.001),(.051,.005),(.054,.101),(.049,.106),(.045,.097),(.043,.017)],'enamel',24)
    g.stem((0,0,.065),.048,.003,'lens',24)
    g.tor((0,0,.104),.052,.0035,'teal')
    g.line([(.048,0,.091),(.078,0,.088),(.075,0,.028),(.045,0,.029)],.006,'enamel',9,4)
def handbox(g):
    g.box((0,0,.046),(.31,.218,.092),'mint',.009)
    g.box((0,0,.097),(.316,.221,.020),'teal',.006)
    g.card((0,0,.108),.207,.069,'sign10',(-pi/2,0,.13))
    for k in (-1,1):g.box((.154*k,.0,.066),(.009,.192,.014),'steel',.002)
def rug(g,w,d,m='wine'):
    g.box((0,0,.003),(w,d,.005),m,.001)
    for j in (-1,1):
        for p in (.038,.055,.081):
            g.box((j*(w/2-p),0,.006),(.008,d,.001),'canv')
