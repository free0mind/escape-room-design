"""Original prop studies for Stage 12. Local floor is zero, front is south."""
from still_life import *
from structure import bulb
import machines as me
def boltrow(g,x,y,z,w,ct=5):
    for i in range(ct):stud(g,(x+(i/(ct-1)-.5)*w,y,z),.0098)
def bureau(g,w=1.15,d=.486,H=.822,m='mint',cabin=False):
    g.box((0,0,H-.028),(w,d,.056),'board'if not cabin else 'enamel',.012,k=2)
    g.box((0,d*.408,H*.505),(w-.064,.036,H-.092),m,.008)
    for x in (-w/2+.041,w/2-.041):
        g.box((x,0,H*.489),(.037,d-.087,H-.076),m,.005)
        for y in (d*.39,-d*.39):
            g.box((x,y,.109),(.052,.052,.197),'iron',.006)
            g.box((x,y,.026),(.06,.06,.049),'black',.006)
    count=1 if cabin else 3
    g.box((0,-d/2+.006,H-.12),(w-.066,.039,.029),'brass',.004)
    for i in range(count):
        dw=(w-.12)/count;x=(i-(count-1)/2)*dw
        g.box((x,-d/2+.034,H-.175),(dw-.009,.047,.212),m,.009)
        g.box((x,-d/2+.008,H-.184),(.136,.01,.063),'bronz',.004)
        g.box((x,-d/2+.001,H-.184),(.112,.005,.036),'paper')
        loops(g,(x,-d/2,H-.121),.131,.027,0,.007,'iron')
    if cabin:
        g.box((0,0,.273),(w-.121,d-.065,.362),m,.013)
        g.box((0,-d/2+.011,.296),(w-.14,.043,.338),'ivory',.009)
        g.stem((w*.233,-d/2-.013,.358),.019,.034,'iron',12,1)
        g.ell((w*.233,-d/2-.041,.358),.023,'brass')
    else:
        g.box((-.36*w,.0,.313),(w*.18,d-.1,.542),m,.005)
        for j in range(4):
            z=.152+j*.118
            g.box((-.36*w,-d/2+.049,z),(.21*w,.071,.113),m,.006)
            loops(g,(-w*.36,-d/2+.01,z),.113,.024,0,.007,'bronz')
        g.box((0,0,.137),(w-.1,.08,.064),'board',.005)
def crate(g,w=.496,h=.324,d=.363):
    g.box((0,0,h*.499),(w-.026,d-.027,h-.023),'board',.008)
    for k in (-1,1):
        g.box((w*.329*k,0,h*.495),(.045,d,h),'pine',.004)
        g.box((0,d*.474*k,h*.91),(w-.005,.02,.036),'pine',.003)
        g.box((0,d*.474*k,h*.08),(w-.005,.02,.036),'pine',.003)
        g.box((w*.497*k,0,h*.509),(.013,.196,.058),'bronz',.006)
        for j in (.094,.9):stud(g,(w*.33*k,-d/2-.002,h*j),.009)
    g.card((0,-d/2+.011,h*.55),.204,.068,'sign09')
def archive(g,w=.782,h=1.884,d=.383,n=2,open=False):
    g.box((0,.01,h*.493),(w-.021,d-.045,h-.077),'teal',.007)
    g.box((0,0,h-.032),(w,d,.061),'iron',.009)
    g.box((0,0,.034),(w-.042,d-.058,.06),'graphite',.009)
    for i in range(n):
        x=(i-(n-1)/2)*(w-.031)/n;dw=(w-.031)/n-.008
        if i==0 and open:
            g.box((x,-d/2+.015,.5*h),(dw,.016,h-.19),'pitch')
            for j in range(5):
                z=.141+j*(h-.17)/5
                g.box((x,-d/2-.018,z),(dw,.079,.03),'mint',.005)
                for m in range(5):
                    a=(m-2)*dw*.171;hh=.166+rng.random()*.092
                    g.box((x+a,-d/2-.018,z+hh/2+.017),(dw*.15,.052,hh),['paper','teal','board','ruby','umber'][m],.004)
                    g.box((x+a,-d/2-.046,z+hh*.7),(dw*.102,.004,.034),'pulp')
            continue
        g.box((x,-d/2+.021,h/2),(dw,.054,h-.157),'mint'if i!=1 else 'teal',.012)
        for level in (.232,h-.308):
            for j in range(4):g.box((x,-d/2-.012,level+(j-1.5)*.041),(dw*.54,.021,.016),'iron',.003,(.51,0,0),1)
        plate(g,(x,-d/2-.018,h-.537),min(dw*.66,.181),9+i%2)
        g.box((x+dw*.29,-d*.53,h*.504),(.064,.017,.173),'bronz',.009)
        g.stem((x+dw*.29,-d*.57,h*.537),.023,.029,'iron',18,1)
        g.line([(x+dw*.29,-d*.55,h*.485),(x+dw*.25,-d*.62,h*.489),(x+dw*.02,-d*.64,h*.501)],.013,'tin',9,3)
        for j in (-1,1):g.stem((x-dw*.47,-d/2,h*(.5+j*.27)),.014,.108,'nickel',10)
def slats(g,length=1.27):
    for j in (-1,1):
        x=j*length*.384
        g.line([(x,-.193,.023),(x,-.151,.373),(x,.156,.377),(x,.198,.021)],.023,'iron',9,2)
        g.beam((x,.164,.238),(x,.248,.824),.054,.032,'iron',.005)
    for i in range(4):
        y=(i-1.5)*.105
        g.box((0,y,.413),(length,.099,.042),'board',.009)
        for k in (-1,1):stud(g,(length*.384*k,y,.435),.010,2)
    for i in range(3):
        z=.564+i*.109;y=.183+i*.014
        g.box((0,y,z),(length,.029,.10),'board',.008,(-.13,0,0))
        for k in (-1,1):stud(g,(length*.384*k,y-.018,z),.01)
def radiator(g,n=10):
    for i in range(n):
        x=.082*(i-(n-1)*.5)
        for k in (-1,1):
            g.box((x,k*.041,.442),(.065,.074,.575),'ivory',.029,k=2)
            g.box((x,k*.077,.442),(.026,.009,.498),'steel',.003)
        for z in (.179,.704):g.stem((x,0,z),.044,.093,'iron',12,0)
    x=n*.041
    g.stem((x+.054,0,.71),.028,.145,'steel',12,0)
    g.stem((x+.115,0,.769),.014,.116,'iron',10)
    g.tor((x+.115,0,.82),.045,.008,'ruby',n=22)
    for z in (.71,.172):
        g.line([(-x,0,z),(-x-.089,0,z),(-x-.122,.02,z-.01),(-x-.136,.068,z-.041),(-x-.136,.119,z-.041)],.021,'iron',9,3)
def testdesk(g,w=1.21,H=1.48):
    g.box((0,0,H*.5),(w,.287,H-.021),'teal',.019)
    g.box((0,-.136,H*.54),(w-.033,.061,H*.9),'mint',.013)
    g.box((0,-.183,H*.716),(w-.075,.03,.334),'graphite',.004)
    for i in range(3):
        x=w*(i-1)*.294
        dial(g,(x,-.232,H*.717),w*.107,i)
        for t in (-1,1):stud(g,(x+t*w*.102,-.21,H*.716+.137),.012)
    for i in range(6):
        x=w*(i-2.5)*.14
        m=['lit2','ruby','lit0','ivory','lit3','teal'][i]
        switch(g,(x,-.175,H*.504),m)
        g.box((x,-.17,H*.551),(.072,.012,.026),'ivory',.003)
        g.box((x,-.176,H*.388),(.084,.037,.097),'graphite',.009)
        g.line([(x,-.181,H*.421),(x,-.237,H*.401+(i%2)*.071)],.016,'steel')
        g.ell((x,-.241,H*.401+(i%2)*.071),.024,'ruby'if i%2 else 'black',12,7)
    for i in range(5):
        g.box((0,-.18,H*.204+i*.033),(w*.78,.024,.019),'iron',.003,(.41,0,0),1)
    plate(g,(0,-.18,H-.102),.375,15)
    for i in range(4):
        x=w*.236*(i-1.51)
        g.line([(x,.045,H-.032),(x,.048,H+.14),(x+.036,.057,H+.342),(x-.011,.126,H+.389)],.013,['black','ruby','iron','black'][i],9,4)
def power(g):
    g.box((0,.071,.605),(.583,.189,1.192),'graphite',.015)
    g.box((0,-.032,.603),(.554,.027,1.152),'teal',.01)
    plate(g,(0,-.054,.986),.365,7)
    dial(g,(0,-.071,.762),.119,1)
    for k in [-1,1]:
        switch(g,(k*.189,-.065,.754),'ruby'if k<0 else 'lit0')
        for j in range(3):stud(g,(k*.241,-.047,.517+.31*j))
    wheel(g,(0,-.087,.305),.167)
    g.stem((.159,-.113,.365),.023,.092,'umber',14,1,.005)
    boltrow(g,0,-.048,.072,.42)
def crt(g,media='scope',w=.511):
    g.box((0,.014,.212),(w,.326,.407),'board',.034,k=3)
    g.box((0,-.154,.212),(w-.012,.06,.389),'iron',.021,k=3)
    g.box((-.036,-.18,.212),(w-.129,.046,.322),'black',.021,k=3)
    g.box((-.036,-.205,.212),(w-.151,.016,.303),'lens',.008)
    g.card((-.036,-.214,.212),w-.175,.271,media)
    for i in range(2):
        g.stem((w*.393,-.196,.291+.061*i),.026,.042,'graphite',16,1)
        g.box((w*.393,-.22,.296+.061*i),(.019,.009,.003),'paper',.001,(0,i*.6,0))
    for i in range(14):
        g.box((w*.393,-.192,.068+.011*i),(.048,.018,.006),'nut')
    g.stem((w*.393,-.195,.238),.009,.008,'lit2',10,1)
    for j in (-1,1):g.box((j*w*.33,0,.017),(.07,.239,.033),'nut',.004)
    g.line([(0,.052,.407),(.051,.092,.429),(.136,.12,.462),(.18,.12,.527)],.006,'black',6,3)
    g.cyl((.18,.12,.527),(.257,.12,.631),.004,'silver',6)
def clock(g):
    g.stem((0,0,0),.235,.081,'umber',48,1,.011)
    g.disc((0,-.044,0),.203,'ivory')
    g.tor((0,-.047,0),.206,.018,'bronz',(0,1,0),42)
    for i in range(12):
        a=i*pi/6
        g.box((.176*sin(a),-.048,.176*cos(a)),(.014,.008,.035),'black',0,(0,a,0))
    g.beam((0,-.054,0),(.109,-.054,-.116),.01,.01,'ruby')
    g.beam((0,-.058,0),(-.114,-.058,.004),.016,.01,'black')
    g.stem((0,-.064,0),.021,.031,'brass',16,1)
def footlamp(g):
    g.stem((0,0,.015),.106,.029,'black',24,2,.004)
    g.stem((0,0,.034),.085,.023,'jade',24,2,.004)
    switch(g,(.046,-.051,.052),'ruby')
    g.line([(0,.019,.046),(.018,.023,.246),(.01,.013,.377),(.008,-.043,.437),(0,-.124,.421)],.011,'brass',12,5)
    g.lathe((0,-.121,.398),[(.091,-.083),(.107,-.069),(.086,-.036),(.052,0),(.045,.047),(.03,.052)],'teal',24,(0,.48,1),False)
    g.ell((0,-.153,.348),.048,'lit0')
    g.tor((0,-.159,.328),.102,.004,'brass',(0,.48,1),24)
def documentboard(g,w,h,code=14):
    g.box((0,0,0),(w,.048,h),'umber',.008)
    g.box((0,-.026,0),(w-.055,.019,h-.055),'canv',.006)
    for j in (-1,1):
        g.box((0,-.034,j*(h/2-.016)),(w,.019,.032),'bronz',.005)
        g.box((j*(w/2-.016),-.034,0),(.033,.019,h),'board',.006)
    rng2=random.Random(code+int(w*150))
    for j in range(2):
        for i in range(int(w/.24)):
            x=(i-(int(w/.24)-1)/2)*.231+.025*rng2.random()
            y=-.039-.004*(j*4+i);z=(j-.5)*.247-.029+rng2.uniform(-.037,.035)
            g.card((x,y,z),.203,.25,'page%d'%((i+2*j+code)%4),(rng2.uniform(-.05,.04),rng2.uniform(-.12,.12),0))
            g.stem((x,y-.009,z+.107),.008,.021,'ruby'if j else 'brass',9,1)
    plate(g,(0,-.059,h/2-.08),.34,code)
def drain(g):
    g.stem((0,0,.0025),.133,.005,'iron',32)
    g.stem((0,0,.0056),.109,.004,'pitch',32)
    for i in range(6):
        x=(i-2.5)*.034
        g.box((x,0,.008),(.014,2*math.sqrt(.115*.115-x*x),.006),'steel')
    g.tor((0,0,.006),.127,.007,'steel',n=32,k=5)
def curtain(g,w=1.,h=2.03,m='snow',p=.041,rag=.01):
    rng2=random.Random(int(60*w))
    g.stem((0,0,h+.071),.014,w+.049,'iron',16,0)
    n=round(w/.043)*4+1;b=22
    for i in range(max(2,round(w/.117))):
        x=(i/(max(2,round(w/.117))-1)-.5)*w
        g.tor((x,0,h+.043),.042,.004,'brass',(1,0,0),16,5)
    A=rng2.random()*10
    def node(i,j):
        u=i/(n-1);v=j/b
        r=p*(sin(u*w*51+v*1.1+A)+.38*sin(u*37-v*2.08))
        x=(u-.5)*w+.019*sin(A+v*7+u)*sin(v*pi)
        y=r*(.69+.55*(1-v*v))+.009*cos(u*123-v*1.4)
        z=v*h+(.011*cos(u*31+.2)+rag*sin(u*61+.5))*(1-v)
        return x,y,z
    base=g.add(node(i,j)for j in range(b+1)for i in range(n))
    for j in range(b):
        for i in range(n-1):
            k=j*n+i;mm=m if j not in (1,2,b-1) else 'canv' if m in ('snow','wrap')else 'umber'
            g.face((k,k+1,k+n+1,k+n),mm,[(u/(n-1)*w/.7,v/b*h/.7)for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],True,base)
def wash(g):
    g.box((0,.049,.591),(.479,.099,.704),'tilewall',.013)
    g.box((0,0,.74),(.556,.394,.1),'enamel',.046,k=3)
    g.box((0,-.032,.793),(.462,.279,.02),'jade',.009)
    for i in (-1,1):
        g.box((i*.251,-.018,.809),(.038,.346,.094),'enamel',.018)
        g.box((0,-.033+i*.157,.801),(.505,.049,.071),'enamel',.02)
        x=.125*i
        g.stem((x,.089,.862),.021,.113,'nickel',12)
        for o in ((1,0,0),(0,1,0)):
            g.cyl(V((x,.089,.921))-V(o)*.042,V((x,.089,.921))+V(o)*.042,.009,'steel',9)
        g.stem((x,.089,.927),.012,.012,'ruby'if i<0 else 'teal',9)
    g.line([(0,.114,.853),(0,.114,.995),(0,.037,1.033),(0,-.047,1.019),(0,-.064,.981)],.017,'nickel',12,4)
    g.ell((0,-.064,.953),(.007,.007,.017),'glass',12,8)
    g.line([(0,-.054,.703),(0,-.054,.405),(-.043,-.054,.342),(-.051,.204,.342)],.031,'steel',12,3)
def drip(g):
    g.stem((0,0,.954),.016,1.884,'steel',13)
    g.stem((0,0,1.11),.022,.059,'black',16)
    for i in range(4):
        a=V((cos(i*pi/2),sin(i*pi/2),0))
        g.cyl((0,0,.131),a*.236+V((0,0,.073)),.019,'ivory',9)
        g.stem(a*.236+V((0,0,.044)),.039,.025,'black',12,1)
    for k in (-1,1):g.line([(0,0,1.865),(k*.211,0,1.865),(k*.217,0,1.816),(k*.163,0,1.799),(k*.152,0,1.842)],.009,'nickel',8,3)
    g.lathe((.174,0,1.406),[(.016,0),(.014,.054),(.051,.107),(.056,.292),(.041,.31)],'bottle')
    g.stem((.174,0,1.525),.057,.051,'pulp',21)
    g.line([(.174,0,1.692),(.187,0,1.768),(.176,0,1.836)],.007,'wrap')
    g.line([(.174,0,1.43),(.268,-.053,1.331),(.291,-.01,.482),(.317,.043,.154),(.459,.062,.154),(.481,-.025,.722)],.005,'ivory',7,5)

def reels(g,b=.178,r=.165,d=.024):
    # real flanges and take-up reels around a portable recorder
    x,y,z=b
    g.stem((x,y,z),r*.76,d,'black',27,1)
    for side in (-1,1):
        a=V((x,y+side*d*.54,z))
        g.tor(a,r,r*.046,'silver',(0,1,0),36,6)
        for j in range(5):
            u=V((cos(j*tau/5),0,sin(j*tau/5)))
            g.beam(a,a+r*u,.014,r*.24,'steel',.003)
        g.stem(a,r*.23,.013,'nickel',18,1)
    g.stem(b,r*.11,d+.035,'black',12,1)
    g.stem(b,r*.069,d+.046,'brass',6,1)
def projector(g):
    g.box((0,0,.038),(.603,.364,.074),'iron',.015)
    g.box((0,.007,.211),(.516,.313,.317),'teal',.023,k=3)
    for i in range(13):g.box((.123,.002,.381-.017*i),(.294,.257,.009),'iron',.002)
    g.box((-.082,-.121,.32),(.336,.112,.343),'graphite',.009)
    for j in (-1,1):
        g.beam((0,-.184,.373),(j*.236,-.214,.615),.048,.041,'teal',.009)
        reels(g,(j*.239,-.259,.628),.195,.074)
    g.line([(-.244,-.265,.451),(-.137,-.266,.377),(-.121,-.266,.227),(.087,-.266,.207),(.226,-.263,.474)],.006,'umber',6,3)
    g.stem((-.304,0,.286),.082,.157,'iron',24,0)
    for i in range(5):g.stem((-.334-.014*i,0,.286),.071,.009,'bronz'if i==2 else 'teal',18,0)
    g.ell((-.389,0,.286),(.016,.056,.056),'lens',16,9)
    for i in range(3):
        switch(g,(-.19+i*.076,-.201,.12),'lit2'if i==1 else 'ruby')
    plate(g,(.154,-.172,.16),.162,8)
def films(g,w=1.6,h=.49):
    g.line([(-w/2,0,.041),(-w*.191,0,0),(.154,.001,-.017),(w/2,0,.065)],.004,'black',7,6)
    N=round(w/.14)
    for i in range(N):
        x=(i/(N-1)-.5)*w;z=-.011+.064*(2*x/w)**2;rot=rng.uniform(-.11,.13)
        g.box((x,-.011,z),(.02,.024,.057),'pine',.004,(0,rot,0))
        g.stem((x,-.027,z),.008,.011,'steel',12,1)
        if i%4==1:
            g.card((x,-.016,z-.068),.113,.104,'photo',(0,rot,0))
            continue
        nn=rng.randint(3,6)
        for j in range(nn):
            yy=z-.038-j*.066
            g.box((x+rot*j*.04,-.003,yy),(.072,.005,.073),'umber',.001,(0,rot,0),1)
            g.card((x+rot*j*.04,-.006,yy),.058,.05,'photo' if (j+i)%5==0 else 'lens',(0,rot,0))
            for q in (-1,1):
                g.box((x+q*.032+rot*j*.04,-.0062,yy+.008),(.004,.001,.014),'canv')
def benchchair(g):
    # The numbered portrait chair. No restraints.
    g.stem((0,0,.025),.319,.049,'iron',28,2,.013)
    for z,r,h,m in [(.08,.138,.091,'teal'),(.218,.062,.26,'steel'),(.321,.107,.076,'black')]:
        g.stem((0,0,z),r,h,m,20,2,.009)
    me.chair(g,m='hide')
    g.box((0,-.352,1.136),(.096,.059,1.779),'ivory',.006)
    for i in range(42):
        w=.062 if i%5==0 else .033
        g.box((-.048+w/2,-.318,.798+.029*i),(w,.016,.006),'ink')
    g.box((0,-.301,1.366),(.278,.041,.122),'iron',.011)
    g.box((0,-.232,1.366),(.286,.097,.144),'seat',.036,k=3)
    plate(g,(0,-.382,1.904),.263,9)
def stack(g):
    for i in range(5):
        a=rng.uniform(-.26,.26)
        g.box((0,0,i*.057+.028),(.313,.223,.055),['umber','teal','oxIDE'.lower(),'board','graphite'][i],.007,(0,0,a))
        g.box((0,0,i*.057+.028),(.308,.229,.039),'pulp',.003,(0,0,a))
def keyring(g):
    g.tor((0,0,.006),.024,.003,'brass',n=24)
    for i in (0,1):
        p=(.018,.016-i*.03,.008+i*.001)
        g.tor(p,.013,.005,'brass'if i else 'steel',n=18)
        g.cyl((.032,p[1],p[2]),(.101,p[1],.008),.005,'brass'if i else 'steel',8)
        for j in range(3):g.box((.083+.008*j,p[1]+.005,.008),(.005,.018-j*.002,.006),'bronz')
    g.box((-.062,0,.006),(.103,.049,.009),'hide',.003)
    g.card((-.062,0,.011),.085,.029,'sign11',up)
def brush(g):
    g.box((0,0,.034),(.177,.064,.023),'board',.011)
    for j in range(17):
        for t in (-1,0,1):
            g.cyl(((j-8)*.009,t*.017,.033),((j-8)*.010,t*.018,.003),.005,'canv'if j%3 else 'bone',7,.007)
    g.line([(.032,0,.04),(.084,0,.055),(.155,0,.036),(.206,0,.032)],[.02,.015,.013,.011],'umber',9,3)
def linens(g,m='canvas'):
    for i in range(3):cushion(g,(0,.011*sin(i),.027+i*.045),.388,.256,.056,'canv' if m=='canvas'else m,i)
def horn(g):
    g.box((0,.041,0),(.183,.103,.173),'iron',.007)
    g.lathe((0,0,0),[(.068,.025),(.066,.061),(.074,.091),(.105,.168),(.18,.221),(.173,.228),(.099,.169),(.043,.113)],'teal',22,(0,-1,0))
    g.tor((0,-.221,0),.179,.009,'steel',(0,1,0),24)
    g.stem((0,-.153,0),.035,.092,'black',16,1)
def relief(g):
    g.box((0,0,0),(1.96,.041,.682),'board',.009)
    for i in range(7):
        x=(i-3)*.265
        g.box((x,-.024,0),(.223,.017,.564),'canv',.005)
        g.card((x,-.034,.011),.19,.509,'page%d'%(i%4))
        for k in (-1,1):stud(g,(x,-.037,k*.249),.008)
def mirror(g):
    g.box((0,0,0),(.498,.036,.763),'bronz',.009)
    g.box((0,-.024,0),(.443,.021,.694),'silver',.006)
    g.box((0,-.061,-.36),(.541,.15,.03),'ivory',.008)
def steelbox(g):
    g.box((0,0,.055),(.382,.312,.111),'iron',.014)
    g.box((0,0,.115),(.389,.318,.027),'steel',.009)
    g.box((.112,-.16,.088),(.057,.019,.073),'bronz',.006)
    g.box((-.112,-.16,.088),(.057,.019,.073),'bronz',.006)
    g.card((0,0,.13),.247,.082,'sign14',up)
    loops(g,(0,-.161,.054),.112,.042,0,.008,'black')
def grille(g):
    g.box((0,.004,0),(.941,.088,.974),'teal',.013)
    me.fan(g,(0,-.105,.003),.404)
    for k in (-1,1):
        for z in (-.423,.423):stud(g,(k*.411,-.045,z),.019)
def dust(g,l=.91,w=.236):
    # confined sand behind the reveal edging.
    rng3=random.Random(1213)
    g.ell((0,0,.002),(l/2,w/2,.017),'sand',26,7,None,lambda v,a,t:(v[0],v[1]+.025*cos(9*a)*cos(t),v[2]))
    for i in range(95):
        x=rng3.uniform(-l/2,l/2);y=rng3.uniform(-w/2,w/2)
        r=rng3.uniform(.002,.007)
        g.ell((x,y,.001),(r,r*.63,r*.5),'sand'if i%3 else 'brick',5,3)
def goggles(g):
    for i in (-1,1):
        x=i*.037
        g.stem((x,-.01,.014),.031,.024,'black',24)
        g.stem((x,-.01,.027),.024,.004,'lens2',24)
        g.tor((x,-.01,.031),.026,.003,'brass',n=22)
    g.box((0,0,.015),(.046,.011,.012),'graphite')
    g.line([(-.071,-.01,.01),(-.102,.059,.006),(-.072,.089,.005),(.087,.064,.005),(.067,-.009,.011)],.007,'boot',7,3)
