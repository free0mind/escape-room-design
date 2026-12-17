"""Five articulated performers. Segmented fitted clothing, five fingers per hand,
fixed rig lengths and keyed shoulder, hand and digit motion. World Z up, faces -Y.
"""
from atelier import *
from mathutils import Quaternion
from collections import OrderedDict
names={'V':'维克托','N':'阿妮亚','L':'莉达','M':'铝罐','U':'伏行体','G':'实习生占位'}
# Baseline head, ankle centres, knee, hip, waist, chest, shoulder, collar, half shoulder, elbow and wrist.
dims={
'G':(1.685,.112,.493,.896,1.042,1.252,1.384,1.452,.174,1.091,.852),
'V':(1.74,.114,.501,.889,1.04,1.275,1.392,1.47,.192,1.114,.854),
'N':(1.641,.107,.48,.857,1.,1.21,1.337,1.39,.165,1.064,.810),
'L':(2.024,.128,.546,.963,1.185,1.444,1.591,1.685,.292,1.043,.558),
'M':(2.50,.127,.631,1.152,1.351,1.62,1.773,1.889,.228,1.324,.867),
'U':(1.68,.118,.45,.834,.982,1.188,1.37,1.451,.209,1.,.635),
}
def palette_people():
    for tag,col in [('man','cb9173'),('flush','b27056'),('pink','e5ab87'),('swan','eab695'),('blush','cb8e74'),('eye','f1d9bc'),('pupil','241912'),('iris','53432b'),('lip','a1554c'),('hair','251d1a'),('lock','473327'),('white','b4ab98'),('white2','d7ccb7'),('aged','928978'),('beard','675b52'),('bruise','694d46'),('flesh','92766c'),('pale','cfc3aa'),('pall','877b74'),('stain','632f22'),('lid','522e29')]:
        mat(tag,col,rough=.57 if tag not in ('lip','pupil','eye')else .33)
    for tag,col,pat in [('jean','47545d','cotton'),('wool','554b40','cotton'),('coat','786954','cloth'),('mustard','ab863d','cotton'),('field','7e8274','cloth'),('lab','bdbaa6','cotton'),('denim','3f454a','cloth'),('pant','34333a','cotton'),('greyrobe','686e74','leather'),('fold','42494d','leather'),('bone','b7a791','cotton'),('gauze','d0bfa1','cloth'),('bark','473c39','leather'),('boot','382c28','leather'),('buckle','886f48','rust'),('trench','423b31','cloth')]:
        mat(tag,col,rough=.41 if pat=='leather' else .6,pat=pat,scale=.62,height=.00074)
    mat('water','765445',rough=.14,pat='leather',scale=.14,height=.00022)
def loft(g,profile,m,n=24,fold=0,caps=True,phi=0,alter=None):
    # absolute z,x-radius,y-radius,y-centre,x-centre
    zz=profile[0][0]
    rings=[]
    for k,row in enumerate(profile):
        z,u,v=row[:3];dx=row[4] if len(row)>4 else 0;dy=row[3] if len(row)>3 else 0
        ring=[]
        for i in range(n):
            t=tau*i/n+phi
            ridge=fold*(.38*sin(9*t+.9)+.21*cos(16*t+z)+.29*sin(24*z+3*t)+.17*sin(45*z+6*t))
            p=(dx+u*cos(t)*(1+ridge),dy+v*sin(t)*(1+ridge),z+fold*.093*(.65*cos(4*t+15*z)+.55*sin(7*t+10*z)))
            if alter:p=alter(p,k,t)
            ring.append(p)
        rings.append(ring)
    g.ringmesh(rings,m,True,caps)
def tailor(g,base,end,rows,m,fold=0,n=20):
    # profile spans directional cuffs and sleeves around bone.
    U=V(base);T=V(end)-U
    d=T.normalized()
    u,v=basis(d);rings=[]
    for k,(t,width,*height) in enumerate(rows):
        r=height[0] if height else width
        def point(ang):
            ridge=1+fold*(.38*cos(7*ang+1.2*t)+.25*cos(11*ang+t)+.26*sin(29*t+ang*2))
            return U+T*t+d*(fold*.047*cos(ang*3+k*.4))+(u*(cos(ang)*width)+v*(sin(ang)*r))*ridge
        rings.append([point(i*tau/n) for i in range(n)])
    g.ringmesh(rings,m,True,True)
def rivet(g,p,r=.011,m='bronz'):
    g.stem(p,r,.009,m,12,1);g.tor((p[0],p[1]-.005,p[2]),r*.72,r*.09,'brass',(0,-1,0),14,4)
def garment(g,p,q,r,w,m,e=.07):
    def v(t):return (t,r*(1-t)+w*t)
    tailor(g,p,q,[(-.1,.62*r),(-.053,r),(.024,r*1.006),(.16,r*.994),v(.34),(.46,(r+w)*.49),(.51,(r+w)*.53),(.58,(r+w)*.485),(.72,w*1.13),(.81,w*1.04),(.86,w*1.18),(.93,w*1.065),(1,w*1.02),(1.056,w*.78),(1.086,w*.52)],m,e)
def strap(g,path,w,t,m):
    # cloth ribbon, thickness provided by a second layer
    for a1,a2 in zip(path,path[1:]):
        q=(V(a2)-V(a1)).normalized();r=q.cross(V((0,1,0)))
        if r.length<.2:r=V((1,0,0))
        r.normalize();z=r.cross(q).normalized()
        g.box(mid(a1,a2),(w,t,math.dist(a1,a2)+t*.58),m,min(.004,t*.27),M((r,-z,q)).transposed())
def head(g,kind,Z):
    v=kind=='V';l=kind in 'LU';light=not v
    st='man' if v else 'swan'
    deeper='flush' if v else 'blush'
    if l:st='pall';deeper='bruise'
    # Crown, chin, eye sockets. L's facial contours become asymmetric on the right.
    H=.237 if v else .223
    if l:H=.235
    z=Z-H;chin=V((0,-.028,z));d=.100 if v else .096
    def pt(x,y,k):return (x,y-.025,z+k)
    def face(p,h,t):
        xx,yy,zz=p;zz-=z
        side=math.exp(-((abs(xx)-.035)/.024)**2)*max(0,-sin(t))
        yy+=side*(.009*math.exp(-((zz-.115)/.012)**2)-.007*math.exp(-((zz-.138)/.009)**2))
        if l:yy+=side*.008*sin(t*8+zz*37);xx+=.007*sin(zz*31)
        return (xx,yy,zz+z)
    profile=[(0,.012,.027,-.057),(.008,.036,.051,-.041),(.019,.049,.067,-.032),(.042,.063,.078,-.023),(.06,.066,.087,-.012),(.072,.069,.092,-.01),(.090,.073,.097,-.006),(.103,.075,.099,-.002),(.115,.074,.097,.001),(.13,.075,.099,.001),(.143,.076,.100,.001),(.157,.077,.099,.004),(.174,.075,.099,.008),(.19,.071,.095,.01),(.207,.056,.079,.011),(.22,.026,.043,.005),(.223,.012,.017,.007)]
    f=(H/.223)
    loft(g,[(z+h*f,w*f,r*f,o-.025)for h,w,r,o in profile],st,40,alter=face)
    # cheeks fade into bridge. tip, alae, philtrum and lip line
    loft(g,[(z+.069,.012,.009,-.132),(z+.073,.017,.016,-.138),(z+.077,.016,.017,-.14),(z+.08,.014,.019,-.14),(z+.09,.011,.016,-.132),(z+.117,.008,.009,-.119),(z+.136,.009,.007,-.116)],st,20)
    for s in (-1,1):
        g.ell(pt(s*.011,-.111,.076),(.009,.013,.007),deeper,12,7)
        g.ell(pt(s*.010,-.122,.072),(.0038,.004,.0018),'lid',12,6)
    for i in range(2):
        g.line([pt(x*.025,-.102-.005*(1-x*x),.043+i*.004+.003*cos(x*4)+(.002 if v else 0))for x in (-1,-.7,-.24,0,.24,.7,1)],[.0008,.0026,.0033,.0025,.0033,.0026,.0007],'lip'if not l else 'bruise',9,2)
    g.line([pt(i*.024,-.105-.006*(1-i*i),.045+.001*cos(i*4))for i in (-1,-.5,0,.5,1)],.0011,'lid',6,2)
    for side in [-1,1]:
        g.ell(pt(side*.076,.001,.095),(.013,.017,.031),deeper,16,12)
        g.ell(pt(side*.083,-.008,.096),(.007,.008,.017),'lip',12,10)
        if not v:g.ell(pt(.080*side,-.008,.07),.004,'brass',12,7)
        cx=side*.033;ey=-.087 if v else (-.088 if l else -.081)
        ex=pt(cx,ey,.115);g.ell(ex,(.017,.0117,.00645),'eye' if not l else 'aged',22,12)
        g.ell(pt(cx,ey-.011,.115),(.0058,.0016,.0058),'iris'if not l else 'pupil',18,9)
        g.ell(pt(cx,ey-.013,.115),(.0036,.0013,.0043),'pupil',14,8)
        g.ell(pt(cx-.001,ey-.014,.117),.0012,'eye',8,5)
        for up in (-1,1):
            def lid(t):
                return pt(cx+side*.018*t,ey-.010+.004*t*t+.008*t,.115+up*(1-t*t)*.005+t*.0013)
            path=[lid(t*.25)for t in range(-4,5)]
            g.line(path,.0016 if up>0 else .001,deeper if up<0 else 'lid',7)
        g.line([pt(side*q,-.103+max(0,q-.020)*.34,.134+.005*sin(64*q)) for q in (.012,.028,.046,.063)],[.0036,.006,.0042,.0006],'beard'if v else 'lock',9,3)
        if v:
            g.tor(pt(cx*1.16,-.121,.113),.0328,.0019,'bronz',(0,-1,.08),36,6)
            g.line([pt(side*.071,-.12,.116),pt(side*.079,-.104,.118),pt(side*.086,.004,.119),pt(side*.084,.016,.105)],.00155,'bronz',6,2)
            g.line([pt(.001*side,-.109,.061),pt(.017*side,-.108,.059),pt(.035*side,-.099,.049),pt(.039*side,-.096,.041)],[.005,.010,.005,.001],'beard',12,3)
            for j in range(8):g.line([pt(side*(.001+.0038*j),-.116+.0013*j,.066-.001*j),pt(side*(.012+.0037*j),-.115+.0014*j,.05-.0015*j)],.0009,'white'if j%3==0 else 'aged',5)
    if v:
        g.line([pt(-.008,-.121,.118),pt(0,-.122,.121),pt(.008,-.121,.118)],.0018,'brass',7,3)
        for j in (0,1,2):
            g.line([pt(x,-.105+.4*x*x,.159+.009*j-.003*math.cos(x*52))for x in (-.038,-.02,0,.02,.038)],.00058,'flush',5,3)
    # tapered volumes and swept locks over scalp
    if kind=='G':
        # One anonymous outdoor student template. Use a folded hood, field
        # cap and a short scarf to keep it distinguishable from either sister.
        g.ell((0,.027,Z-.134),(.087,.092,.124),'hair',22,14)
        for x in(-1,1):g.ell((x*.074,-.017,Z-.102),(.013,.057,.054),'hair',12,11)
        loft(g,[(Z-.084,.094,.116,-.014),(Z-.082,.098,.121,-.014),(Z-.063,.094,.119,-.014),(Z-.023,.093,.11,-.014),(Z+.003,.081,.092,-.011),(Z+.012,.051,.07,-.011),(Z+.02,.023,.034,-.008)],'visitorTrim',32,.042)
        g.ell((0,-.126,Z-.077),(.093,.07,.009),'visitorCoat',31,7)
        g.ell((0,-.128,Z-.074),(.089,.069,.007),'visitorTrim',31,6)
        for j in range(8):
            a=tau*j/8
            g.line([(.096*cos(a),.12*sin(a)-.014,Z-.072),(.088*cos(a),.109*sin(a)-.014,Z-.021),(.076*cos(a),.093*sin(a)-.014,Z+.002),(0,-.003,Z+.019)],.00162,'visitorCoat',6,2)
        g.ell((0,0,Z+.018),(.011,.011,.006),'black',12,6)
        g.box((0,-.132,Z-.056),(.059,.006,.024),'visitorCoat',.002)
        for h in range(4):g.box((-.016+h*.01,-.136,Z-.057),(.005,.002,.009+.005*(h==0)),'snow',.0007)
        for i in range(5):
            g.tor((0,-.018,Z-.272+i*.012),.091+i*.006,.017,'denim',(0,-.061,1),28,8)
        return
    if not l:
        hm='aged' if v else 'hair';mc='white'if v else 'lock'
        for j in range(52):
            a=tau*j/52;dx=cos(a);dy=sin(a);front=max(0,-dy)
            end=(.069+front**3*.151 if v else -.037+.014*sin(j*3.5))
            if not v and front>.56:continue
            def hp(t,w):
                h=(H+.003)*(1-t)+end*t
                q=min(1,max(0,(.245-h)*10.3))**.51
                q=.09+.93*q
                u=a+.24*(1.-t)+.034*sin(7*t+j)
                return pt((.084 if not v else .079)*q*cos(u)+.008*(1-t),.012+(.107 if not v else .1)*q*sin(u),h+.006*sin(j*1.9))
            ps=[hp(t/6,1.)for t in range(7)]
            g.line(ps,[.010,.016,.017,.017,.014,.013,.001]if not v else [.005,.009,.011,.012,.009,.007,.001],hm if j%8 else mc,10,2)
            if j%2==0:g.line([(x+dx*.012,y+dy*.012,h) for x,y,h in ps],.001,mc,5,2)
        if not v:
            g.ell(pt(.0,.005,.179),(.085,.103,.059),'hair',30,19)
            g.ell(pt(.0,.055,.104),(.077,.057,.126),'hair',30,19)
            g.ell(pt(.0,.018,.174),(.083,.101,.066),'hair',30,19)
            for j in range(29):
                x=-.071+.005*j;phase=cos(j*3.1)
                ht=.147+.007*sin(j*.55)+x*.05+phase*.003
                g.line([pt(x*.26,-.018,.231),pt(x*.67,-.068,.217),pt(x,-.099+4*x*x,.186),pt(x+.005,-.106+3*x*x,ht+.009),pt(x+.012,-.103+3*x*x,ht)],[.007,.011,.012,.006,.0006],'hair' if j%5 else 'lock',8,4)
            for u in [-1,1]:
                g.line([pt(.061*u,-.07,.19),pt(.079*u,-.064,.119),pt(.081*u,-.048,.05),pt(.084*u,-.069,-.012)],[.014,.017,.011,.002],'hair',11,4)
        else:
            g.ell(pt(.0,.062,.137),(.075,.057,.081),'aged',29,18)
            for i in range(8):
                a=(i-3)*.006
                g.line([pt(-.062,-.044+a,.175),pt(-.04,-.059+a,.218),pt(.024,-.043+a,.237),pt(.064,-.009+a,.198)],[.006,.006,.004,.001],mc if i%3 else 'white2',8,3)
    else:
        # asymmetrical scarred figure with a wrapped crown, no graphic gore.
        for i in range(11):
            a=2.4+i*.31
            xx=.074*cos(a);yy=.092*sin(a);e=.013+.009*cos(i*2.3)
            if -.044<xx<.062 and yy<-.05:continue
            g.ell(pt(xx,yy,.116+.033*cos(i*15)),(e,e*1.2,e*1.5),'pall' if i%2 else 'bruise',12,8)
        for j in range(5):
            g.line([pt(.075-.015*j,.021,.162),pt(.091-.011*j,-.007,.069),pt(.073-.012*j,-.036,-.015),pt(.09-.01*j,-.011,-.059-.012*j)],[.014,.009,.006,.001],'bark',7,4)
        for i in range(4):
            z1=.158+i*.021
            loft(g,[(z+z1+o,.084-.004*i,.113-.006*i,-.02)for o in [-.011,0,.016]],'gauze'if i!=2 else 'bone',32,.15,False,alter=lambda p,k,t:(p[0],p[1],p[2]+.014*cos(t+i*.22)))
        if kind=='L':
            # overwrapped left eye, weathered cap and a few strands hiding the temple
            g.ell(pt(0,.012,.197),(.091,.111,.053),'bone',31,17)
            for j in range(8):
                u=.097-.00125*j
                loft(g,[(z+.139+j*.0105+i,u,.144-j*.004,-.019)for i in (-.012,.014)],'gauze' if j%3 else 'bone',35,.023,False,alter=lambda p,k,t:(p[0],p[1],p[2]+.032*cos(t)*(1-j*.091)+.003*sin(5*t)))
            g.ell(pt(0,.014,.185),(.093,.113,.061),'bone',30,16)
            for j in range(12):
                xe=-.058+.003*sin(j)+.003*j
                g.line([pt(xe,-.123,.127),pt(xe-.005,-.107,.092),pt(xe-.007,-.100,.078),pt(xe,-.09,.056-.001*j)],[.004,.003,.001,.0005],'bruise'if j%3 else 'bark',5,2)
            for j in range(14):
                xe=.066+.005*cos(j)
                g.line([pt(xe,-.099,.158),pt(xe+.02,-.047,.066),pt(xe+.01,-.090,-.023),pt(xe+.04,-.077,-.098+j*.006)],[.005,.006,.004,.0002],'bark'if j%4 else 'bruise',6,4)
        if kind=='U':
            g.ell(pt(.00,-.101,.079),(.088,.038,.105),'fold',24,14)
            for j in range(4):g.box(pt(0,-.14,.046+.018*j),(.099,.014,.009),'darkmt',.004)
            for x in (-.041,.041):g.tor(pt(x,-.128,.128),.03,.008,'buckle',(0,-1,0))
def canhead(g):
    # exactly 500 mm can on a 2.5 m silhouette
    g.lathe((0,0,0),[(.149,1.823),(.164,1.858),(.182,1.92),(.154,1.956),(.123,2.031)],'fold',40)
    p=(0,-.019,2)
    g.lathe(p,[(.115,0),(.133,.009),(.134,.017),(.118,.032),(.116,.053),(.11,.455),(.108,.481),(.105,.494),(.099,.5)],'tin',52)
    for z in (2.012,2.044,2.448,2.488):g.tor((0,-.019,z),.13 if z<2.04 else (.115 if z<2.1 else .109),.004,'steel',n=48)
    g.stem((0,-.018,2.072),.118,.025,'darkmt',48)
    for i in range(18):
        a=tau*i/18
        g.ell((.118*cos(a),-.019+.118*sin(a),2.073),.005,'brass',8,6)
    for side in (-1,1):
        g.stem((side*.121,-.018,2.126),.025,.023,'darkmt',24,0)
        g.line([(side*.122,-.017,2.126),(side*.163,.024,2.104),(side*.195,.111,1.989),(side*.216,.124,1.78),(side*.176,.123,1.607)],.016,'vinyl',12,4)
    # slight worn rim, brushed centre seam, three rivet columns behind
    for a in (.08,1.48,3.1):
        g.line([(.117*cos(a),-.019+.117*sin(a),2.063),(.11*cos(a),-.019+.11*sin(a),2.46)],.0028,'nickel',7)
    for j in range(11):
        g.ell((-.12+.0024*sin(j),-.04,2.456-j*.036),.0027,'bronz',8,4)
def cast(tag,loc=(0,0,0),yaw=0,code=None,zone='T'):
    if 'swan' not in MATS:palette_people()
    code=code or tag
    high,ank,knee,hip,waist,chest,sh,neck,w,el,wr=dims[tag]
    lady=tag in 'NG';man=tag=='V';long=tag in 'MLU';tin=tag=='M';li=tag=='L'
    g=geo(code,names[tag],loc,yaw,zone,'演员','骨架与分区权重。正面为局部负 Y。')
    root=g.root;col=root.users_collection[0]
    rig=b.data.armatures.new('SKL-'+code);arm=simple('RIG',code,col,rig,par=root)
    arm.show_in_front=False;arm.data.display_type='OCTAHEDRAL';bones=OrderedDict()
    def part(name,start,end,parent=None):
        bones[name]=(tuple(start),tuple(end),parent);g.bone=name
    style={'G':('visitorCoat','visitorTrim','jean','swan','wool'),'V':('coat','wool','pant','man','trench'),
           'N':('wine','ribbon','jean','swan','scarlet'),
           'L':('bone','wool','pant','pall','gauze'),
           'M':('greyrobe','fold','greyrobe','fold','greyrobe'),
           'U':('bark','fold','wool','pall','fold')}[tag]
    outer,trim,legs,skin,cuff=style
    part('root',(0,0,0),(0,0,.19))
    part('hips',(0,0,hip-.048),(0,0,waist),'root')
    part('spine',(0,0,waist),(0,0,chest),'hips')
    part('chest',(0,0,chest),(0,0,neck),'spine')
    part('head',(0,0,neck),(0,0,high),'chest')
    g.bone='hips'
    g.ell((0,.014,hip+.04),(.157,.112,.134),legs,22,14)
    wide=.162 if man else (.137 if lady else .141)
    g.bone='spine'
    loft(g,[(hip-.067,wide*1.25,.16),(hip-.052,wide*1.25,.155),(hip+.073,wide*1.15,.133),(waist,wide,.124),(chest-.036,w*.86,.134), (chest+.087,w*.99,.139)],outer,38,.12)
    g.bone='chest'
    loft(g,[(chest-.071,w*.81,.123),(chest+.035,w,.142),(sh-.041,w*1.135,.127),(sh+.02,w*.85,.112),(sh+.051,w*.71,.104),(neck+.013,w*.43,.082)],outer,38,.11,alter=(lambda p,k,t:(p[0],p[1],p[2]+.055*cos(t))) if li else None)
    g.cyl((0,0,neck-.09),(0,0,neck+.118),.065,skin,24)
    # working coat fronts & seams
    if not long:
        g.bone='hips'
        base=hip-(.108 if lady else .223)
        loft(g,[(base,.205,.166),(base+.012,.21,.169),(hip+.016,.189,.151),(waist,.175,.127),(waist+.041,.17,.126)],outer,44,.135)
        for d in (-1,1):
            g.box((.126*d,-.136,hip+.003),(.103,.013,.15),trim,.006,(0,-.078*d,.29*d))
            g.box((.128*d,-.142,hip+.065),(.115,.016,.044),outer,.004,(0,-.075*d,.29*d))
            rivet(g,(.130*d,-.153,hip+.052),.0068)
        for bone,row in [('hips',[(0,-.18,base+.019),(.005,-.172,hip),(.005,-.144,waist)]),('spine',[(0,-.143,waist),(.0,-.139,chest-.09),(0,-.16,chest)]),('chest',[(0,-.162,chest),(.005,-.153,sh-.055),(0,-.122,neck-.047)])]:
            g.bone=bone
            strap(g,row,.029,.009,trim)
            for j in range(3):
                point=mix(row[0],row[-1],(j+.26)/3);point.y-=.008
                rivet(g,point,.008,'black' if man else 'brass')
        g.bone='chest'
        for d in (-1,1):
            strap(g,[(d*.084,-.068,neck+.006),(d*.105,-.111,sh-.015),(d*.043,-.161,chest+.018)],.066,.018,trim)
            g.box((d*.109,-.126,chest+.017),(.10,.016,.052),outer,.006,(-.16,0,.37*d))
        for i in range(0 if tag=='G'else 4):
            g.tor((-.005,-.014,neck-.052+i*.021),.088+.009*sin(i*1.1),.023,('aged'if i%2 else 'denim') if man else ('snow' if i==2 else 'mustard'),(.06,.09+.078*i,1),46,14)
        if tag=='G':
            g.bone='chest'
            g.ell((0,.112,neck-.049),(.151,.068,.116),'visitorCoat',20,14)
            g.ell((0,.079,neck),(.14,.079,.063),'visitorTrim',20,11)
            for i in range(2):
                z=neck-.058-.027*i
                g.line([(.131,.088,z),(.074,.161,z-.069),(0,.172,z-.05),(-.079,.151,z-.073),(-.129,.089,z)],.005,'visitorTrim',6,2)
            strap(g,[(-.12,.091,sh+.027),(-.133,-.022,sh+.066),(-.152,-.117,sh+.017),(-.097,-.158,chest-.036)],.021,.013,'boot')
            g.box((-.077,-.154,chest-.06),(.064,.012,.074),'ivory',.004)
            for i in range(3):g.box((-.071,-.161,chest-.043-.009*i),(.035,.002,.003),'teal',.001)
            for d in [-1,1]:
                g.box((d*.101,.132,chest+.003),(.062,.008,.022),'visitorTrim',.002)
            g.bone='spine'
            g.box((0,.132,waist+.071),(.189,.035,.106),'visitorTrim',.017)
            g.box((0,.152,waist+.085),(.189,.012,.053),'visitorCoat',.004)
            for x in [-.062,.062]:g.ell((x,.158,waist+.083),.009,'bronz',10,6)
        elif man:
            strap(g,[(.15,-.086,sh+.03),(.062,-.172,chest+.033),(-.11,-.16,waist)],.042,.013,'boot')
            g.bone='hips'
            g.box((-.189,-.088,hip),(.161,.12,.191),'umber',.028)
            g.box((-.19,-.15,hip+.035),(.165,.026,.092),'hide',.01)
            g.box((-.19,-.168,hip+.004),(.039,.013,.04),'bronz',.004)
        else:
            strap(g,[(-.075,-.111,neck),(-.122,-.139,chest),(-.084,-.169,waist+.003)],.064,.017,'mustard')
            for i in range(7):
                x=-.119+i*.01
                g.line([(x,-.165,waist+.003),(x+.006,-.157,waist-.026-.012*cos(i*9))],.002,'mustard',6)
    elif tin:
        g.bone='spine'
        for side in (-1,1):
            strap(g,[(side*.148,-.042,sh+.016),(side*.109,-.144,chest),(side*.089,-.128,waist)],.042,.012,'black')
            g.box((side*.115,-.156,chest-.016),(.053,.016,.066),'iron',.006)
            g.box((side*.115,-.165,chest-.017),(.039,.01,.038),'black',.003)
        loft(g,[(waist-.058,.173,.149),(waist-.015,.173,.148)],'fold',28)
        for z in (waist,waist+.016,waist+.032):g.tor((0,0,z),.14,.012,'fold')
        for j in range(12):g.stem((0,-.145,chest-.028*j),.007,.011,'darkmt',10,1)
        g.bone='chest'
        for j in range(5):
            g.tor((0,0,neck-.136+j*.026),.146,.016,'fold'if j%2 else 'steel')
        g.box((0,.144,chest+.07),(.235,.105,.37),'fold',.025)
        for x in [-.072,.072]:
            g.stem((x,.201,chest+.068),.053,.35,'iron',20,2,.013)
    elif li:
        g.bone='hips'
        # torn hem with irregular folds hanging away from hips
        for j in range(24):
            t=tau*j/24;z=hip-.1-.25*(cos(j*6.7)*.5+.5)
            p=[(.161*cos(t),.143*sin(t),waist),(.217*cos(t),.177*sin(t),hip-.047),(.24*cos(t+.08),.188*sin(t),z)]
            strap(g,p,.087,.009,'bone' if j%3 else 'canv')
        g.bone='chest'
        g.ell((.15,.078,sh-.04),(.211,.159,.202),'bone',23,15,(0,.23,.16))
        for i in range(6):
            g.tor((-.012,-.015,neck-.024+.015*i),.090+.015*cos(.4*i),.023,'bone' if i%3 else 'gauze',(.04,.22-.085*i,.96),28,12)
        for side in (-1,1):
            g.line([(side*.055,-.018,neck+.017),(side*.146,-.017,sh+.032),(side*.243,-.014,sh-.012)], [.079,.117,.091], 'bone',17,5)
        # Shoulder bandage wears through under the repeated weight of the shutter.
        for i in range(6):
            z=sh-.145+i*.046
            r=(1-((i-2.45)*.284)**2)**.5
            g.line([(.15+.206*r*sin(t),.08+.166*r*cos(t),z+.032*sin(t+.37*i))for t in [-1.92,-1.53,-.94,-.64,-.24,.08,.37,.74,1.09,1.41,1.82]],.017,'canv' if i%3 else 'gauze',9,3)
        for i in range(5):
            z=sh-.179-.045*i
            strap(g,[(-.208,.082,z+.022),(-.083,.138,z-.039),(.094,.143,z-.05),(.201,.109,z-.091)],.042,.012,'gauze' if i%3 else 'canv')
        for j in range(16):
            z=sh-.132+.017*j
            x=.166+.021*sin(.7*j)
            y=.089+.171*sqrt(max(.22,1-((j-7)*.087)**2))
            g.ell((x,y,z),(.027,.009,.018),'bruise',10,7)
            g.line([(x-.025,y,z-.006),(x,y+.008,z+.009),(x+.021,y,z+.011)],.0026,'gauze' if j%2 else 'bone',7)
        for i in range(21):
            t=rng.uniform(0,tau);r=rng.uniform(.022,.052)
            g.ell((.14+.15*cos(t),.05+.1*sin(t),sh+.094+.03*cos(i)),(r,r*.78,r*.84),'gauze' if i%4 else 'pall',12,7)
        for i in range(9):
            z=sh-.028-i*.042
            strap(g,[(-.22,-.061,z+.065),(-.084,-.151,z+.033),(.091,-.154,z),(.21,-.1,z-.021)],.036,.012,'gauze'if i%3 else 'canv')
    else:
        g.ell((0,.156,chest),(.212,.14,.241),'fold',21,16)
        for j in range(7):
            z=chest+.148-j*.053
            g.line([(-.17,.09,z),(-.153,.192,z),(.0,.28,z-.02),(.153,.192,z),(.17,.09,z)],.016,'bark',10,2)
    g.bone='head'
    if tin:canhead(g)
    else:head(g,tag,high)
    for sign,suff in [(-1,'.R'),(1,'.L')]:
        a0=(.098*sign,.012,hip);k0=(.116*sign,-.037,knee);p0=(.127*sign,.006,ank)
        part('thigh'+suff,a0,k0,'hips')
        garment(g,a0,k0,.090 if not long else .078,.066 if not tin else .056,legs,.11)
        g.ell(k0,(.063,.069,.069),legs,16,9)
        part('calf'+suff,k0,p0,'thigh'+suff)
        garment(g,k0,p0,.067 if not tin else .062,.051,legs,.103)
        garment(g,mix(k0,p0,.46 if lady else .58),p0,.071,.068,'boot'if not tin else 'fold')
        for k in range(2):
            z=ank+.16-.027*k
            g.tor((p0[0],0,z),.067,.009,'umber' if lady else 'black')
        part('foot'+suff,p0,(p0[0],-.174,.05),'calf'+suff)
        g.ell((p0[0],-.059,.08),(.072,.143,.066),'boot',22,10)
        g.ell((p0[0],-.16,.065),(.079,.081,.047),'boot',22,10)
        g.box((p0[0],-.071,.022),(.148,.303,.04),'black',.018,k=3)
        for j in range(7):g.box((p0[0],-.198+j*.043,.009),(.14,.032,.014),'vinyl',.005)
        for i in range(5):g.line([(p0[0]+f,-.13+i*.013,.131+.01*(i/4)-.015*(f/.043)**2) for f in (-.045,0,.045)],.0035,'umber',6,2)
        pitch=.066 if li and sign==1 else 0
        A=V(((w-.013)*sign,-.011,sh-.043+pitch));B=V(((w+.067)*sign,-.048,el));C=V(((w+.082)*sign,-.148 if not long else -.131,wr))
        part('upper'+suff,A,B,'chest')
        garment(g,A,B,.078 if not li else .102,.062,outer,.145)
        if long:
            for k in range(4):
                p=mix(A,B,.24+k*.051);g.tor(p,.071,.007,'fold' if tin else 'canv',B-A,19,6)
        g.ell(A+V((-.022*sign,.006,-.002)),(.093,.093,.069),outer,22,14)
        g.ell(B,.063,outer,16,9)
        part('fore'+suff,B,C,'upper'+suff)
        garment(g,B,C,.066,.049,cuff if long else outer,.12)
        tailor(g,B,C,[(.818,.054),(.839,.058),(.956,.052),(1.005,.047)],trim,.10)
        if li or tin:
            for k in range(8 if tin else 5):
                t=.73+k*.024 if tin else .55+k*.074
                g.tor(mix(B,C,t),.054 if t>.6 else .057,.008,'black'if tin else 'canv',C-B,20,5)
            if li and sign<0:
                strap(g,[C+V((-.02,.06,.063)),C+V((.036,-.044,.042)),C+V((-.032,-.052,.034)),C+V((-.05,.0,.046))],.034,.009,'ribbon')
        if tin:
            for j in range(3):
                d=mix(B,C,.86+.04*j)+V((sign*.034,-.043,0))
                g.line([d,d+V((.004,0,-.042))],.002,'water',6)
        hand(g,part,sign,suff,C,tag,skin)
    mesh=g.end()
    if tag in ('V','N','G','L'):
        from tailoring import fit,hem
        if tag!='L':
            fitted=fit(mesh,tag,hip)
            assert fitted and fitted['outside_after']==0,(code,fitted)
        hem(mesh,tag,hip,neck)
    b.context.view_layer.objects.active=arm;arm.select_set(True);b.ops.object.mode_set(mode='EDIT')
    for name,(headv,tail,parent) in bones.items():
        bn=rig.edit_bones.new(name);bn.head=headv;bn.tail=tail
        if parent:bn.parent=rig.edit_bones[parent];bn.use_connect=False
    b.ops.object.mode_set(mode='OBJECT');arm.select_set(False)
    mod=mesh.modifiers.new('Skeleton','ARMATURE');mod.object=arm;mod.use_deform_preserve_volume=True
    arm['tag']=tag;arm['nominal_height']=high
    ASSETS[code]['bones']=len(bones);ASSETS[code]['nominal_height']=high
    return root,arm
def hand(g,part,sign,suff,C,tag,skin):
    li=tag=='L';tin=tag=='M';size=(1.61 if li else 1.35 if tin else 1.17 if tag=='U' else 1. if tag=='V' else .88)
    part('hand'+suff,C,C+V((0,-.01,-.086))*size,'fore'+suff)
    g.ell(C+V((0,-.002,-.040))*size,(.037*size,.024*size,.059*size),skin,19,11)
    # single palm and independent proximal/distal finger segments
    for j in range(5):
        x=(j-1.52)*.0173*sign if j<4 else -.032*sign
        p=C+V((x,-.003,-.076+.004*abs(j-1) if j<4 else -.044))*size
        L=[.069,.083,.094,.082,.061][j]*size
        d=V(((-.53 if j==4 else (j-1.66)*.083)*sign,-.021 if j!=4 else -.36,-1.)).normalized()
        q=p+d*L*.54;end=q+(d+V((0,.18,0)))*L*.49
        r=(.0097 if j<4 else .0124)*size
        part('f%d'%j+suff,p,q,'hand'+suff)
        g.cyl(p,q,r,skin,10,r*.90);g.ell(p,r*1.03,skin,10,7)
        if tag=='V'and sign==-1 and j==1:
            g.tor(mix(p,q,.43),r,.0025,'brass',d,n=16)
            g.box(mix(p,q,.43)+V((0,-r,0)),(.016,.006,.013),'brass',.002)
            g.box(mix(p,q,.43)+V((0,-r-.004,0)),(.011,.003,.009),'onyx' if 'onyx'in MATS else 'jade',.001)
        if li and j in (2,3):
            for j2 in (0,1):g.tor(mix(p,q,.28+.17*j2),r,.004,'gauze',d,n=14)
        part('tip%d'%j+suff,q,end,'f%d'%j+suff)
        g.ell(q,r*.97,skin,11,6);g.cyl(q,end,r*.92,skin,10,r*.72);g.ell(end,r*.72,skin,10,7)
        if not tin:g.ell(end+V((0,-r*.61,.005)),(.0064*size,.0028*size,.009*size),'bone' if li else 'blush',9,6)
def bend(arm,which,r,frame=None):
    """Angle triplets in bind-space X (negative towards viewer), Y, Z, degrees."""
    p=arm.pose.bones[which]
    O=p.bone.matrix_local.to_quaternion()
    R=Euler(tuple(rad(a)for a in r)).to_quaternion() if not isinstance(r,Q)else r
    p.rotation_mode='QUATERNION'
    x=O.inverted()@R@O
    if p.rotation_quaternion.dot(x)<0:x.negate()
    p.rotation_quaternion=x
    if frame is not None:p.keyframe_insert(data_path='rotation_quaternion',frame=frame)
def pose(arm,d,t=None):
    for k,v in d.items():bend(arm,k,v,t)
def idle(arm,frame=None):
    tag=arm['tag'];person=tag in 'VN'
    for p in arm.pose.bones:bend(arm,p.name,(0,0,0),frame)
    for k,t in [('.R',-1),('.L',1)]:
        for j in range(5):
            bend(arm,'f%d'%j+k,((10 if person else 21)+3*j,t*(1-j)*2,0),frame)
            bend(arm,'tip%d'%j+k,(28 if person else 39,0,0),frame)
        bend(arm,'upper'+k,((8 if person else -9),t*(3 if person else -3),0),frame)
        bend(arm,'fore'+k,((-12 if person else -4),0,0),frame)
    bend(arm,'head',(0,0,0)if person else (10,-6,-4),frame)
    if tag=='L':pose(arm,{'chest':(10,-6,4),'head':(2,7,-10)},frame)
    if tag=='U':
        p=arm.pose.bones['root'];p.location=(0,-.105,0)
        if frame is not None:p.keyframe_insert(data_path='location',frame=frame)
        pose(arm,{'spine':(48,0,-8),'chest':(21,0,4),'head':(-39,0,6),'upper.R':(-82,9,0),'upper.L':(-67,0,0),'fore.R':(-18,0,0),'thigh.L':(-35,0,0),'thigh.R':(-23,0,0),'calf.L':(68,0,0),'calf.R':(59,0,0),'foot.R':(-36,0,0),'foot.L':(-33,0,0)},frame)
def study(title):
    which=title[4:] or 'VNLMU'
    for j,c in enumerate(which):
        root,arm=cast(c,((j-(len(which)-1)*.5)*.97,0,0),(-14+j*6))
        idle(arm)
    o=geo('floor','检查地台');o.box((0,0,-.035),(10,11,.07),'slab');o.end()
def pov(title):
    n=len(title[4:]) or 5
    return ((.2,-4.55,1.33),(0,0,1.23),30) if n>=3 else ((-.14,-3.51,1.32),(0,-.10,1.01 if 'M'not in title else 1.29),37 if 'M'in title else 43)
