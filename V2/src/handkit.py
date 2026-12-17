"""Station 12. Separate shelf of rehearsal doubles and clothing.
Editable hero meshes in metres. Generate with Blender, see workflow.md.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import publish as library
from atelier import *
import people as pe,still_life as st,measure
P=D['04']
fname=P/'演出换件台_02.blend'
pe.palette_people()
mat('photoLast',pat=D['06']/'照片/1990_合影.png')
for k,col in [('chalk','d7d7cf'),('lead','74797c'),('heath','55565b'),('inkb','353d42'),('claret','741e1c'),('umber2','895f3a'),('sepia','8e8068')]:
    mat(k,col,rough=.65,pat='cotton',scale=.16,height=.00023)
mat('chip','8a7333',.8,.38,pat='metal',scale=.061,height=.0001)
mat('rubyglass','69302b',.3,.18);mat('mica','9fb1ab',.1,.24,trans=.22,alpha=.22)
mat('drop','88adb1',.28,.09,trans=.68,alpha=.75)
mat('crystal','82887f',.2,.13,trans=.14)
mat('verm','8f2c1c',.45,.5,pat='can',scale=.12,height=.0002)
mat('time','705444',.6,.42,pat='rust',scale=.07,height=.00022)
mat('coal','17191a',.1,.29,pat='metal',scale=.125,height=.00016)
mat('foil','bcb4a5',.83,.42,pat='can',scale=.126,height=.00019)
s.render.use_persistent_data=False
up=(-pi/2,0,0)
def details(g,p,n,w,h,cl='brass',base='nut',r=.003):
    x,y,z=p
    for i in range(n):
        j=i%2*2-1;z1=z+(i//2/(max(n//2-1,1))-.5)*h
        x1=x+w*j/2
        g.stem((x1,y,z1),r,r*.72,cl,16,1)
        g.box((x1,y-.37*r,z1),(r*1.43,.14*r,.26*r),base,0,(0,.21+i*1.235,0))
def knit(g,side=0,w=.145,h=.424,base='heath'):
    # double-thickness woven cloth with broken edge and separate frayed tassels
    def fold(t,u):
        t0=t;u0=u
        t+=(.16*sin(22*u+side)+.053*cos(42*u+side)+.049*cos(75*u))*max(0.,(.239-t))**1.04
        x=h*(t-.5)+u*u*.014; y=w*(u-.5)+.018*sin(t*6+side)*(.97+u*.22)
        z=(.017+.004*sin(9*t+u*11)+.006*sin(13*u+t*5)+.003*sin(20*u+3*t)+.01*t*t+.004*sin(16*t)+.002*cos(t*2+u*51))
        return x,y,z
    n,m=54,24
    rings=[]
    for a0 in range(n+1):
        r=[V(fold(a0/n,j/m))for j in range(m+1)]
        rings.append([p+V((0,0,.0019))for p in reversed(r)]+[p-V((0,0,.0019)) for p in r])
    def pat(i,j):
        if i in ([39,43]if side else [40]):return 'chalk'if side else'inkb'
        if i in (46,47):return 'lead'
        if j%m==0:return 'lead'
        return base
    g.ringmesh(rings,pat)
    for d in (.041,.959):
        for i in range(42):
            g.cyl(V(fold(i/42,d))+V((0,0,.0021)),V(fold((i+.72)/42,d))+V((0,0,.0021)),.00064,'lead',5)
    for i in range(32):
        x,y,z=fold(1,(i+.4)/32)
        g.line([(x,y,z),(x+.015,y+.001*cos(i),z-.004),(x+.03+.008*cos(i*.47),y+.004*sin(i),.004)], [.0018,.0025,.0009],base if i%4 else'lead',6,3)
    for i in range(15):
        x,y,z=fold(0,(i+.4)/15)
        g.line([(x,y,z),(x-.006,y+.003*sin(i),z+.001),(x-.008-.004*cos(i),y-.004*sin(i),max(.003,z*.3))],.00073,'lead',5,2)
    for f in [.16,.84]:
        x,y,z=fold(.064,f)
        g.ell((x,y,z+.002),(.008,.008,.00165),'inkb',14,4)
        g.tor((x,y,z+.004),.006,.00058,'lead')
def relic(g):
    g.tor((-.037,0,.006),.0188,.0039,'time',n=40,k=12)
    g.tor((-.037,0,.006),.0188,.0022,'chip',n=40,k=9)
    for step in (-1,1):
        g.cyl((-.027,step*.015,.006),(-.005,step*.005,.006),.0038,'bronz')
    g.stem((.032,0,.006),.0044,.085,'brass',20,0,.0008)
    for i in range(4):
        g.stem((-.003+i*.0037,0,.006),.0061,.0018,'time' if i!=2 else 'chip',20,0,.0005)
    g.box((.061,-.006,.006),(.018,.011,.006),'bronz',.002)
    g.box((.067,-.012,.006),(.006,.006,.005),'chip',.001)
    for i in range(22):
        angle=i/22*tau
        g.ell((-.037+.0186*cos(angle),.0186*sin(angle),.0091),(.0011,.0011,.0008),'time' if i%2 else'brass',8,4)
    g.tor((-.061,.001,.006),.008,.0012,'verm',(1,0,0),20,6)
    g.line([(-.053,0,.006),(-.074,-.001,.011),(-.09,-.008,.005),(-.103,.001,.003),(-.129,.003,.008)],.0024,'ribbon',9,6)
    for i in range(23):
        g.line([(-.128,.003,.007),(-.137,-.001+.003*cos(i*1.4),.006),(-.16+.015*sin(i),.011*cos(i*1.1),.003)], [.0011,.001,.0005], 'scarlet'if i%4 else'ribbon',6,3)
def signet(g):
    # back opening for the stage replica
    g.line([(.01155*cos(a),.01155*sin(a),.004)for a in np.linspace(2.,7.41,44)],.00224,'chip',12)
    for i in (-1,1):
        g.line([(.01119*cos(a),.01119*sin(a),.004+i*.00224)for a in np.linspace(2.,7.41,42)],.0012,'brass',10)
    g.box((0,-.011,.004),(.0167,.0055,.0131),'chip',.00163,k=4)
    g.box((0,-.014,.004),(.0144,.0018,.0106),'brass',.00068)
    g.box((0,-.0152,.004),(.0118,.0019,.0086),'jade',.00075)
    for d in (-1,1):
        for i in range(4):
            g.ell((d*(.0071+i*.00093),-.0094+.00066*i,.0038),(.00053,.00051,.003-i*.0004),'brass',10,5)
    g.line([(.006,-.01616,.0084),(.0038,-.01616,.006),(.0039,-.01616,.0048),(.0028,-.01616,.00298)],.00022,'pitch',8)
    g.box((.00675,-.015,.0084),(.00263,.00194,.00237),'nut',.00025,(0,.49,0))
    g.line([(-.002,-.01621,.0054),(.00013,-.01621,.007),(.0022,-.01621,.0054),(.00017,-.01621,.002),(-.002,-.01621,.0054)],.00016,'brass')
def spectacles(g):
    for d in (-1,1):
        def loop(a):
            return d*(.034+.0265*cos(a)),.0019*cos(a),.026+.0218*sin(a)*(.954+.086*sin(a))+.00191*cos(a)
        points=[loop(i*tau/44)for i in range(44)]
        g.line(points+points[:1],.00162,'time',9)
        g.line([V(x)-V((0,.00081,.00012))for x in points+points[:1]],.0011,'brass',8)
        g.quad(points if d==1 else points[::-1],'mica')
        g.ell((d*.011,.006,.021),(.0034,.0032,.0066),'crystal',12,7,(0,-d*.21,0))
        g.box((d*.062,.001,.036),(.007,.0049,.0049),'umber',.001)
        g.stem((d*.064,.004,.036),.00187,.00482,'silver',14,2)
        g.line([(d*.064,.006,.036),(d*.066,.042,.032),(d*.064,.113,.025),(d*.069,.132,.006)], [.0028,.0014,.0016,.0021],'chip',9,4)
        g.line([(d*.064,.097,.028),(d*.064,.113,.025),(d*.069,.132,.006),(d*.069,.139,.002)], [.0019,.0032,.0033,.0026],'umber',13,4)
    g.line([(-.010,.001,.033),(-.004,-.003,.037),(.004,-.003,.037),(.010,.001,.033)],.00126,'brass',10,4)
    g.line([(-.013,.001,.039),(-.004,-.001,.041),(.004,-.001,.041),(.013,.001,.039)],.00102,'time',10,4)
def clip(g):
    g.tor((.005,0,.005),.021,.00216,'silver',n=42)
    g.tor((.004,0,.007),.021,.00173,'foil',n=40)
    g.box((.041,.001,.006),(.042,.024,.006),'hide',.003,k=2)
    g.line([(.021,0,.007),(.019,.002,.013),(.016,.006,.01),(.014,0,.004),(.022,-.006,.003),(.026,-.001,.012)],.0021,'time',9,4)
    for i in [-1,1]:
        for p in range(8):
            g.box((.024+p*.0043,i*.009,.009),(.0028,.001,.001),'wrap',.0003)
    g.stem((.031,.001,.0098),.0032,.002,'brass',12)
    g.line([(-.014,0,.001),(-.012,-.002,.011),(-.022,-.005,.009),(-.026,.005,.003),(-.04,.011,.005)],.0017,'ribbon',8,3)
    for p in range(15):
        g.line([(-.038,.01,.005),(-.041-.0004*p,.01+.007*sin(p),.003),(-.048-.009*cos(p),.009+.008*sin(p),.001)],.00058,'wine',6,2)
def square(g):
    n=32
    def co(i,j):
        x=i/n-.5;y=j/n-.5
        z=.036+.032*x+.008*y+.011*sin(5*x+13*y)+.0042*cos(34*x+9*y)+.007*sin(11*x+3*y)
        return (x*.284+.021*sin(.51+y*3),y*.282+.009*cos(x*7+1),z)
    for i in range(n):
        for j in range(n):
            m=min(i,n-i-1,j,n-j-1)
            g.quad([co(i,j),co(i+1,j),co(i+1,j+1),co(i,j+1)],'lead' if m in [2,4] else 'canv'if m==0 else 'snow',sm=True)
    for i0 in (0,n):
        for axis in range(2):
            g.line([(co(i,i0)if axis else co(i0,i))for i in range(n+1)],.0016,'wrap')
    for j in range(16):
        p=co(26,23)
        f=j/16*tau
        g.ell((p[0]+.008*cos(f),p[1]+.005*sin(f),p[2]+.003),(.0019,.0017,.00119),'wine',7,4)
def slot(g):
    g.box((0,0,.118),(.198,.081,.236),'graphite',.009)
    g.box((0,-.043,.118),(.19,.013,.232),'mint',.004)
    st.dial(g,(0,-.053,.158),.057,0)
    g.box((0,-.058,.047),(.136,.018,.051),'nut',.006)
    g.box((0,-.068,.047),(.111,.008,.02),'time',.003)
    g.box((0,-.072,.047),(.096,.007,.012),'pitch',.002)
    details(g,(0,-.05,.118),4,.168,.21,r=.0052)
    for i in range(3):
        g.box((.073,-.051,.119+.015*i),(.022,.005,.006),'teal',.001)
    for i in (-1,1):g.cyl((.099,0,.064*i+.113),(.119,0,.064*i+.113),.015,'iron',20)
def tab(g):
    for j in range(9):
        g.box((0.,.0006*sin(j),.009+j*.017),(.067,.007,.019),'ribbon' if j<6 else 'umber2',.0016)
    g.box((0,-.004,.11),(.071,.012,.039),'hide',.003)
    g.box((0,-.005,.033),(.069,.009,.018),'wrap',.0015)
    for d in (-1,1):
        g.stem((d*.019,-.011,.109),.0064,.0034,'brass',19,1)
        for j in range(13):g.box((d*.0278,-.004,.0052+j*.0065),(.0014,.0015,.00366),'canv',.0005)
    g.line([(-.039,.003,.144),(.039,.003,.144)],.008,'time',18)
    g.line([(-.044,.003,.144),(.044,.003,.144)],.004,'iron',12)
def slide(g,stem,x=(0,0,0),r=(0,0,0)):
    return Geo(child(g.root,g.title+' · '+stem,x,r))
def tray(g):
    g.box((0,0,.009),(.552,.288,.018),'umber',.005)
    g.box((0,0,.021),(.544,.281,.011),'heath',.003)
    for d in (-1,1):
        g.box((d*.267,0,.047),(.017,.287,.061),'green',.004)
        g.box((0,d*.135,.037),(.552,.016,.045),'umber',.004)
        for i in range(6):g.stem((d*(.053+.037*i),-.141,.039),.0044,.006,'bronz',16,1)
    g.box((.225,-.137,.046),(.075,.014,.021),'black',.004)
    c=slide(g,'垫纱软筒',(-.25,0,.154),(0,pi/2,0))
    c.lathe((0,0,0),[(.096,.001),(.121,.012),(.122,.026),(.119,.034),(.109,.394),(.116,.488),(.116,.5),(.101,.50),(.097,.491),(.095,.296)],'tin',48)
    for i in (.04,.45,.467,.5):
        c.tor((0,0,i),.119 if i<.05 else .113,.0043,'foil',n=40)
    for i in range(25):
        f=i/25*tau
        c.ell((.083*cos(f),.083*sin(f),.481+.004*cos(5*f)),(.021,.019,.025),'bone' if i%5 else'canv',14,7)
    c.stem((0,0,.34),.095,.008,'pitch',32)
    c.box((.111,0,.21),(.006,.036,.076),'ruby',.0015)
    c.line([(.0,.121,.03),(.0,.112,.38),(.0,.116,.477)],.0021,'rust')
    c.end()
def belt(g):
    g.box((0,0,.171),(.087,.023,.342),'inkb',.008)
    for d in (-1,1):
        g.box((d*.037,-.014,.171),(.006,.007,.318),'heath',.002)
        for i in range(18):g.box((d*.027,-.013,.022+.018*i),(.0019,.002,.012),'sepia',.0004)
    g.box((0,-.011,.263),(.092,.029,.082),'hide',.009)
    details(g,(0,-.028,.263),4,.056,.051,'bronz',r=.0073)
    for i in (0,1):
        g.stem((0,-.014,.06+i*.045),.014,.006,'brass',20,1)
        g.stem((0,-.02,.06+i*.045),.009,.006,'pitch',20,1)
    for z in (.14,.155,.17):g.box((0,-.014,z),(.073,.01,.006),'umber',.001)
def design(k,g):
    if k in ('Y01','Y02'):knit(g,int(k[-1])-1)
    else:globals()[func[int(k[1:])-3]](g)
func='relic signet spectacles clip square slot tab tray belt letters biscuit vhs accept water crush low sleeve shoe tin brace dummy arc family socket badge camera'.split()
def openbox(g,colour='time',lip='foil',pattern='sign10',lid=.045):
    g.box((0,0,.004),(.243,.183,.007),colour,.003)
    for d in (-1,1):
        g.box((d*.119,0,.035),(.006,.178,.068),colour,.002)
        g.box((0,d*.09,.035),(.242,.006,.068),colour,.002)
        g.box((0,d*.09,.071),(.244,.007,.005),lip,.002)
        g.box((d*.119,0,.071),(.007,.178,.005),lip,.002)
        g.stem((d*.086,.092,.069),.0064,.044,lip,16,0)
    g.box((0,0,.011),(.231,.172,.011),'velvet',.003)
    l=slide(g,'盒盖转轴',(0,.091,.07),(lid,0,0))
    l.box((0,0,.091),(.249,.011,.185),colour,.004)
    l.box((0,-.004,.091),(.23,.007,.169),lip,.003)
    l.box((0,-.009,.088),(.22,.003,.159),colour,.001)
    l.card((0,-.011,.102),.17,.055,pattern)
    for i in (-1,1):
        l.stem((i*.103,-.012,.093),.009,.006,lip,16,1)
        for j in range(12):
            l.box(((j-5.5)*.016,-.012,.088+i*.07),(.013,.001,.0029),'chip'if j%3 else'paper',.00028)
    l.box((0,-.006,.185),(.045,.018,.018),lip,.004)
    l.box((0,-.017,.185),(.032,.01,.009),'nut',.003)
    l.end()
    g.box((0,-.097,.062),(.038,.009,.018),lip,.002)
    g.stem((0,-.103,.06),.006,.008,'nut',14,1)
    details(g,(0,-.0932,.04),4,.209,.041,lip,r=.004)
def letters(g):
    openbox(g,'graphite','iron','sign14',-.31)
    for j in range(4):
        g.box((-.001,.002,.018+.003*j),(.197,.135,.00236),'paper' if j==3 else 'pulp',.00084,(0,0,.036*cos(j)))
    g.card((0,0,.0288),.193,.135,'page0',up,(0,.5,1,1))
    g.box((-.086,0,.034),(.014,.138,.009),'wine',.002)
    t=slide(g,'A16 磁带',(.031,-.013,.031),(0,0,.095));st.tape(t)
    for i in range(5):t.box((-.036+.016*i,-.021,.022),(.012,.005,.004),'ivory',.0008)
    t.end()
def biscuit(g):
    openbox(g,'teal','time','sign10',-.47)
    m=slide(g,'录像带',(0,.0,.017));vhs(m);m.end()
    p=slide(g,'信件与相纸',(.009,-.014,.047),(0,0,-.032))
    for j in range(4):
        p.box((-.003,.003*j,.00191*j),(.185,.121,.0016),'pulp',.00046,(0,0,.044*cos(j)))
    p.card((0,0,.0069),.18,.12,'page3',up,(0,.51,1,1))
    p.box((-.015,-.004,.009),(.134,.091,.003),'paper',.0009,(0,0,.114))
    p.card((-.015,-.004,.011),.126,.084,'photo',(-pi/2,0,.114));p.end()
    g.box((.003,-.094,.033),(.18,.002,.007),'chip',.0009)
    for i in range(10):
        g.stem((.016*(i-4.5),-.095,.033),.0036,.002,'ivory',10,1)
def vhs(g):
    g.box((0,0,.0126),(.187,.102,.024),'coal',.003)
    g.box((0,.044,.019),(.187,.017,.012),'graphite',.002)
    g.box((0,-.046,.013),(.187,.012,.019),'vinyl',.002)
    g.box((0,.0005,.025),(.078,.064,.003),'soot',.002)
    g.box((-.001,.001,.027),(.074,.058,.0025),'pulp',.001)
    for i in range(7):
        g.box((0,-.018+i*.0048,.0284),(.066,.00037,.00014),'teal')
    for i in range(6):
        g.box((-.02+.008*i,.02,.02872),(.006,.0032,.00045),'ribbon',.00012)
    for d in (-1,1):
        g.box((d*.062,-.004,.025),(.039,.057,.001),'ink',.0004)
        g.stem((d*.061,-.005,.0258),.018,.0012,'time',30)
        g.stem((d*.061,-.005,.0268),.0118,.0012,'ivory',18)
        g.stem((d*.061,-.005,.0276),.0073,.0015,'nut',6)
        for i in range(6):
            a=i*tau/6
            g.stem((d*.061+.0143*cos(a),-.005+.0143*sin(a),.0269),.0025,.001,'umber',8)
        g.box((d*.062,-.004,.0288),(.039,.057,.0025),'mica',.001)
        for j in range(16):
            g.box((d*.087,-.031+j*.004,.0256),(.008,.0016,.0017),'black',.00051)
        for j in [-1,1]:
            g.stem((d*.085,-.004+j*.035,.025),.0023,.0014,'iron',16)
        g.tor((d*.061,-.005,.0261),.014,.00047,'chip')
    g.box((0,-.053,.013),(.141,.0008,.014),'pulp')
    g.box((-.052,-.0536,.013),(.015,.00081,.014),'ribbon')
    for i in range(3):
        g.box((.014,-.0536,.011+i*.002),(.085,.00084,.00031),'time')
def accept(g):
    g.box((0,0,.045),(.384,.247,.087),'graphite',.006)
    g.box((0,-.126,.045),(.377,.014,.082),'silver',.004)
    g.box((-.047,-.135,.049),(.239,.008,.061),'coal',.003)
    g.box((-.047,-.141,.049),(.207,.011,.04),'pitch',.002)
    g.box((-.047,-.145,.03),(.217,.011,.006),'foil',.002)
    for i in range(4):g.box((.089+i*.025,-.136,.028),(.021,.008,.017),'verm'if i==0 else 'nut',.002)
    g.box((.128,-.136,.06),(.091,.007,.028),'jade',.003)
    for i in range(10):g.stem((.092+i*.008,-.141,.061),.002,.003,'lit3'if i<3 else'iron',12,1)
    for d in (-1,1):
        for i in range(14):g.box((.134*d,i*.008-.066,.089),(.09,.004,.004),'vinyl',.001)
    details(g,(0,-.132,.044),4,.363,.06,r=.004)
def water(g):
    st.cup(g)
    for i in range(43):
        a=.22-(i*.612)%3.6
        z=.082+.013*sin(i*4.8)-.053*(i%4==2)
        r=.0507+z*.026
        t=.0012+abs(sin(i*1.74))*.0019
        g.ell((r*cos(a),r*sin(a),z),(t,t,t*(1.25+(.8 if i%5==0 else 0))),'drop',12,7)
    g.tor((0,0,.021),.051,.00081,'foil')
    g.stem((0,0,.068),.047,.001,'drop',43)
    for angle in (-.33,-.48,-1.7):
        g.line([(.053*cos(angle+.022*sin(i)),.053*sin(angle+.022*sin(i)),.091-.004*i)for i in range(9)],.00139,'drop',9)
def crush(g):
    for i in range(2):
        c=slide(g,'空罐 %d'%(i+1),((i-.5)*.117,(i-.51)*.021,0),(0,0,.73*i))
        rings=[]
        for r,z in [(.045,.001),(.052,.003),(.051,.008),(.052,.018),(.052,.038),(.051,.061),(.052,.085),(.052,.097),(.049,.104),(.051,.109),(.045,.108),(.043,.101),(.044,.02)]:
            def v(a):
                m=(1.-abs(.057-z)*15.1)
                f=math.exp(-((a+1.26-.37*i)/.83)**2)
                s1=r*(1-.53*m*f-.08*m*cos(a*12+.53+2*i))
                return (cos(a)*s1+.007*i*m,sin(a)*s1,z*(1-.073*f-.058*i*m))
            rings.append([v(j/44*tau-pi)for j in range(44)])
        c.ringmesh(rings,lambda j,k:('steel'if j<2 else 'iron'if j>8 else ['verm','teal'][i] if j in (3,4,5) else 'tin'))
        c.stem((0,0,.027),.038,.007,'nut',40)
        for z in (.011,.017,.089):c.tor((0,0,z),.051,.002,'foil',n=40,k=5)
        c.lathe((0,.04,.102),[(.035,.001),(.048,.005),(.048,.009),(.036,.011)],'foil',32,(0,-.76,.62))
        c.end()
def low(g):
    g.line([(-.044,.141,.045),(-.046,.189,.064),(-.032,.209,.122),(.022,.209,.124),(.049,.185,.065),(.044,.138,.049)],.011,'iron',12,4)
    g.cyl((-.037,.209,.12),(.026,.209,.12),.017,'black',16)
    pe.tailor(g,(0,.172,.061),(0,-.073,.046),[(0,.056,.047),(.041,.049),(.132,.062,.045),(.24,.056),(.56,.058,.05),(.67,.053),(.84,.047),(1,.031)],'bark',.087,24)
    for i in range(8):
        g.tor((.003*sin(i),.113-.021*i,.058),.055-i*.0021,.009,'bark'if i%3 else'umber2',(.16,1,.11*cos(i)),26,7)
    pe.loft(g,[(.01,.036,.049,-.114),(.026,.061,.065,-.11),(.047,.069,.066,-.111),(.072,.042,.058,-.106),(.075,.037,.046,-.107)],'pall',22,.07)
    for i in range(5):
        f=i*.5-1.
        L=.100+.014*cos(i*2.4)
        P=V((.05*f,-.137,.047))
        W=P+V((f*.032,-L*.64,.008))
        H=W+V((f*.015,-.034,-.019))
        T=H+V((f*.013,-.019,-.022))
        g.line([P,W,H,T],[.017,.0135,.012,.008],'pall'if i%2==1 else 'bark',14,5)
        g.ell(W,(.016,.017,.015),'bark',12,7)
        g.line([H+V((0,-.004,.007)),T,T+V((.004*f,-.016,-.006))],[.009,.007,.001],'aged',9,4)
        for j in (.3,.47):
            g.tor(mix(P,W,j),.0143,.00266,'bark',(W-P).normalized(),14,5)
def sleeve(g):
    # dorsal shell and long fingers, independent for framing the mattress
    pe.loft(g,[(.085,.038,.037),(.141,.046,.041),(.181,.071,.043),(.224,.057,.043),(.272,.045,.039),(.308,.056,.046),(.34,.068,.046),(.363,.061,.045)],'gauze',30,.093)
    pe.hand(g,lambda *x:None,1,'.R',V((0,0,.275)),'L','pall')
    for i in range(8):
        z=.162+i*.0248
        g.tor((0,.003,z),.051+.012*cos(i*.798),.0119,'bone'if i%3 else 'canv',(.1,.2*cos(i),1),n=29,k=8)
    for i in range(3):
        g.tor((0,0,.271+.0041*i),.057,.0031,'ribbon'if i else 'wine',(.092,.12*i,1),n=30,k=7)
    for i in range(12):
        g.line([(-.032,-.049,.281),(-.044,-.064,.267),(-.046-.007*cos(i),-.072,.205+.038*sin(i))],[.00194,.00096,.00041],'wine' if i%3 else 'ribbon',6,3)
    g.box((.011,.047,.312),(.062,.011,.047),'heath',.004)
    for i in range(3):g.stem((.032-i*.021,.055,.312),.006,.005,'lead',16,1)
def shoe(g):
    g.stem((0,0,.019),.065,.033,'iron',36,2,.0035)
    g.tor((0,0,.031),.059,.003,'steel')
    for d in (-1,1):
        g.box((d*.037,0,.064),(.021,.059,.085),'graphite',.007)
        g.stem((d*.044,0,.082),.018,.026,'steel',20,0,.003)
        g.stem((d*.061,0,.082),.012,.017,'brass',9,0)
    c=slide(g,'折页转轴',(0,0,.082))
    c.box((0,-.077,0),(.043,.204,.034),'steel',.005)
    c.box((0,-.142,.027),(.105,.071,.028),'nickel',.007)
    c.box((0,-.142,.041),(.097,.064,.012),'inkb',.004)
    for i in (-1,1):
        c.box((i*.048,-.142,.052),(.011,.064,.028),'steel',.004)
        c.box((i*.038,-.142,.062),(.024,.061,.007),'foil',.002)
        c.stem((i*.023,-.143,.049),.005,.004,'nut',12)
    c.line([(.041,-.138,.021),(.087,-.131,.018),(.106,-.156,.022)],.006,'brass')
    c.box((.1,-.157,.022),(.031,.044,.017),'verm',.004,(0,0,.29))
    c.end()
def tin(g):
    # collar and aluminium-colour outer head. Same pressings as the main character.
    p=slide(g,'铅灰外罩',(0,0,-1.438))
    pe.canhead(p);p.end()
    for side in (-1,1):
        path=[(side*.106,.113,.01),(side*.113,.119,.129),(side*.117,.077,.242),(side*.115,-.058,.287),(side*.134,-.156,.219),(side*.099,-.113,.017)]
        g.line(path,.024,'fold',15,4)
        g.line([(x,y+.02,z)for x,y,z in path],.018,'lead',12,4)
        g.box((.098*side,-.117,.041),(.058,.027,.051),'iron',.006)
        g.box((.098*side,-.131,.041),(.041,.012,.032),'black',.004)
        g.line([(side*.114,.131,.014),(side*.154,.139,.253),(side*.112,.15,.418),(side*.108,.103,.494)],.01,'darkmt',14,5)
        g.box((side*.173,.007,.23),(.098,.174,.054),'heath',.023,(0,.18*side,0),3)
        g.ell((side*.182,-.003,.25),(.085,.124,.061),'greyrobe',18,9)
        g.line([(side*.197,.118,.171),(side*.178,.12,.159),(side*.174,.121,.103)],.014,'black')
    g.box((0,.127,.167),(.222,.046,.311),'lead',.018,k=3)
    g.box((0,.15,.167),(.202,.031,.276),'inkb',.012)
    for z in [.03,.094,.15,.20,.244]:
        g.box((0,.111,z),(.144,.021,.033),'black',.008)
    g.line([(-.153,.032,.348),(-.119,-.13,.355),(0,-.159,.362),(.118,-.13,.355),(.153,.032,.348)],.019,'greyrobe',14,6)
    for i in range(13):
        a=(i-6)*.132
        g.cyl((.148*sin(a),-.15*cos(a),.351),(.158*sin(a),-.161*cos(a),.386),.004,'inkb',7)
def brace(g):
    pe.loft(g,[(.013,.077,.085),(.044,.112,.121),(.097,.159,.131),(.125,.157,.127),(.15,.14,.118),(.211,.082,.069),(.244,.054,.039),(.253,.032,.032)],'gauze',30,.125)
    for i in range(9):
        g.line([(-.133+.01*i,-.071,.083),(-.112+.006*i,-.102,.123),(-.072+.011*i,-.088,.187),(-.039+.009*i,-.06,.224),(-.011+.009*i,-.013,.245)], .013,'bone'if i%3 else 'canv',9,6)
    g.ell((.056,-.116,.126),(.062,.018,.049),'bark',23,12)
    g.ell((.056,-.134,.126),(.039,.012,.021),'claret',14,8)
    for i in range(16):
        a=i*tau/16
        g.line([(.056+.06*cos(a),-.129,.126+.039*sin(a)),(.056+.044*cos(a),-.135,.126+.027*sin(a)),(.056+.034*cos(a),-.142,.126+.023*sin(a))],.0027,'canv',5,3)
    g.box((.038,.168,.129),(.242,.052,.222),'green',.022)
    g.box((.038,.193,.129),(.187,.028,.171),'black',.008)
    for d in [-1,1]:
        g.box((.038+d*.065,.151,.129),(.029,.043,.201),'heath',.009)
def dummy(g):
    pe.loft(g,[(.062,.096,.062),(.077,.12,.077),(.098,.16,.107),(.118,.168,.123),(.169,.147,.111),(.191,.139,.111),(.205,.126,.083)],'coat',28,.126)
    g.lathe((0,0,.19),[(.092,.003),(.104,.012),(.089,.018),(.071,.012)],'pitch',40)
    for i in range(3):
        g.tor((0,-.001,.129+.026*i),.134-.008*i,.024,'heath' if i!=1 else'lead',(.08,.137-.09*i,1),n=38,k=8)
    for j in range(13):
        x=-.043+.009*j
        g.line([(x-.044,-.119,.179),(x,-.147,.121),(x+.053,-.204,.058),(x+.044,-.281,.042+.004*cos(j))],.0084,'heath'if j%5 else'lead',7,4)
        g.line([(x+.044,-.281,.042+.004*cos(j)),(x+.041,-.323-.011*cos(j),.021+.013*sin(j))],.003,'lead',5,3)
    g.box((0,.092,.109),(.129,.047,.081),'black',.012)
    g.box((0,.133,.108),(.102,.046,.042),'iron',.009)
def arc(g):
    f=np.linspace(.14,2.67,56)
    g.line([(.172*cos(a),0,.172*sin(a))for a in f],.018,'verm',18)
    for a in (.19,1.03,1.5,2.64):
        g.tor((.172*cos(a),0,.172*sin(a)),.0192,.003,'time',(sin(a),0,-cos(a)),18,6)
    g.line([(.083,0,.147),(.063,.02,.107),(.075,.059,.067),(.079,.086,.064)],.013,'verm',10,4)
    g.cyl((.079,.071,.064),(.079,.173,.064),.021,'black',18)
    for i in range(8):g.tor((.079,.087+i*.01,.064),.021,.002,'inkb',(0,1,0),n=20,k=6)
def family(g):
    g.box((0,0,.002),(.187,.137,.004),'umber',.0015)
    for i in range(2):
        c=slide(g,'照片 '+str((1983,1990)[i]),(-.016+i*.039,-.012+i*.032,.006+i*.0049),(0,0,-.086+i*.26))
        c.box((0,0,0),(.174,.116,.00384),'paper',.001)
        c.card((0,-.003,.0021),.159,.098,'photo' if i==0 or 'photoLast'not in MATS else 'photoLast',up)
        c.end()
    g.box((0,0,.015),(.202,.155,.0015),'mica',.0004)
    for i in [-1,1]:
        for j in range(18):g.box((i*.096,.008*j-.067,.016),(.001,.005,.00064),'wrap')
def socket(g):
    g.box((0,0,.103),(.123,.062,.206),'teal',.007)
    g.box((0,-.032,.103),(.118,.011,.201),'graphite',.004)
    g.stem((0,-.042,.141),.039,.017,'brass',30,1,.003)
    g.tor((0,-.052,.141),.031,.003,'chip',(0,1,0),24,6)
    g.stem((0,-.052,.147),.009,.009,'pitch',24,1)
    g.box((0,-.056,.134),(.009,.009,.024),'pitch',.002)
    st.switch(g,(0,-.04,.055),'verm')
    details(g,(0,-.036,.104),4,.094,.178,r=.005)
def badge(g):
    g.box((0,0,.064),(.173,.016,.128),'teal',.006)
    g.box((0,-.009,.064),(.164,.007,.119),'ivory',.003)
    g.box((0,-.013,.064),(.158,.006,.113),'teal',.002)
    center=V((0,-.02,.064))
    for i in range(10):
        def v(j):return center+V((cos(pi*.5+tau*.1*j),0,sin(pi*.5+tau*.1*j)))*(.051 if j%2==0 else .024)
        g.quad([v(i),v(i+1),center],'verm')
    details(g,(0,-.016,.064),4,.14,.096,r=.005)
def camera(g):
    st.camera(g)
    for i in range(3):
        g.stem((-.025,-.006,.105+i*.0012),.0085-i*.00064,.0023,'foil'if i%2 else'time',18)
    for i in range(24):
        t=i/24*tau
        g.box((-.005+.038*cos(t),-.044,.046+.038*sin(t)),(.0008,.0024+i%3*.0012,.0009),'ivory',0,(0,-t,0))
    for x in (-.067,.067):
        g.box((x,-.03,.045),(.008,.002,.041),'coal',.0009)
        g.stem((x,-.032,.058),.002,.0018,'time',12,1)
    g.line([(.028,-.034,.085),(.059,-.046,.095),(.063,-.058,.081)],.0028,'verm',9,4)
def finalise():
    s.name='换件台 · REHEARSAL'
    w=2.71
    sets=[range(1,8),range(8,15),range(22,29),range(15,22)]
    ar=[.411,.424,.609,.632];h=sum(ar)
    T=Geo(anchor('HOLD','换件台',(0,0,0),0,'H','检视家具',review=False))
    # no stage identity for display furniture
    del T.root['asset']
    def label(p,name,size=.027):
        da=b.data.curves.new(name,'FONT')
        da.body=name;da.align_x='CENTER';da.align_y='CENTER';da.size=size;da.space_character=1.13
        da.extrude=.00018;da.materials.append(MATS['ivory'])
        simple('TAG',name,T.root.users_collection[0],da,p,T.root)
    T.box((0,0,-.077),(w+.219,h+.216,.139),'board',.032)
    T.box((0,0,-.013),(w+.057,h+.053,.024),'pine',.007)
    for j in [-1,1]:
        T.box((0,j*(h/2+.022),.007),(w+.058,.034,.036),'umber',.009)
        T.box((j*(w/2+.021),0,.007),(.038,h+.084,.036),'umber',.009)
        for i in range(32):
            T.stem(((i-15.5)*(w+.02)/32,j*(h/2+.022),.024),.006,.006,'bronz',12)
    y=-h*.5
    sights={}
    for row,rr in enumerate(sets):
        zlist=['Y%02d'%k for k in rr]
        wl=[]
        for k in zlist:
            l,r=ASSETS[k]['bbox']
            wl.append(max(r[0]-l[0]+.033,.154))
        dy=ar[row];x=-w/2
        for k,dx in zip(zlist,wl):
            dx+=(w-sum(wl))/len(wl)
            c=V((x+dx/2,y+dy/2+.023,.003))
            t,m=[V(p)for p in ASSETS[k]['bbox']]
            assert m.y-t.y<dy-.029,(k,t,m,dy)
            root=ROOTS[k];root.location=c-V(((t.x+m.x)/2,(t.y+m.y)/2,t.z));root['station_zone']=ASSETS[k]['zone']
            root['call_numbers']=' '.join(ASSETS[k]['calls'])
            root['use']=ASSETS[k]['notes']
            sights[k]=c+V((0,0,(m.z-t.z)*.5))
            T.box((c.x,y+dy/2,-.001),(dx-.013,dy-.014,.007),'green',.002)
            T.box((x+dx*.5,y+.039,.006),(.11,.044,.008),'bronz',.003)
            T.box((x+dx*.5,y+.039,.01),(.102,.037,.004),'inkb',.001)
            label((x+dx*.5,y+.04,.013),k,.028)
            for d in (-1,1):
                T.stem((c.x+d*.044,y+.039,.013),.00283,.002,'chip',12)
            x+=dx
        y+=dy
    T.end()
    floor=Geo(T.root,'工作台地面');floor.box((0,0,-.621),(32,32,.54),'rustfloor');floor.end()
    c=cam('调度俯视',(.123,-1.32,6.16),(0,.021,.095),42,4.194)
    s.camera=c;s.frame_start=1;s.frame_end=101
    s.timeline_markers.new('全台 · 28 件',frame=1).camera=c
    for j,k in enumerate(['Y04','Y03','Y08','Y13','Y21','Y28','Y25','Y10','Y23']):
        p=sights[k];m,q=[V(a)for a in ASSETS[k]['bbox']]
        width=(q-m).length*1.66
        face=V((.48,-1,.75)).normalized()
        if k in ('Y03','Y13','Y25','Y28'):face=V((.12,-.67,1.13)).normalized()
        cam1=cam(k,p+face*width*1.74,p,62);cam1.data.clip_start=.001
        s.timeline_markers.new(k+' · '+ASSETS[k]['title'],frame=(j+1)*10).camera=cam1
    s.timeline_markers.new('全台',frame=100).camera=c
    light('大柔光',(-1.793,-.941,2.761),(0,0,.03),216,(1,.799,.632),2.02)
    light('旧窗',(1.48,1.9,1.684),(0,0,.06),137,(.717,.854,1),1.865)
    light('卡片',(.813,-1.05,1.22),(0,0,.087),48,(1,.924,.801),1.915)
    s.render.resolution_x=2200;s.render.resolution_y=1400;s.render.filepath='//renders/kit-'
    s.frame_set(1)
    s['note']='Y01–Y28 · 换件台，米制原尺。相机标记每 10 帧切一个视角，物件底座位置不代表戏内落位。见 01_剧本/取放与触点。'
    b.context.view_layer.update();library.viewport((0,0,.08),3.4,True)
    library.mapfiles('embed')
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(fname),relative_remap=False,compress=True)
