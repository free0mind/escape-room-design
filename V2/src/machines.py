"""T1/T2 ride demonstrators and J1-J5 scenic systems. All transforms are visual
references. These are set-scale kinematic exhibits only. No drive outputs.
"""
from structure import *
import people as pp
from mathutils import geometry as mg
def chair(g,X=0,static=False,tall=True,m='seat',s=.548):
    # One-piece dark stained shell, roll at front, sprung back.
    w=s-.09
    g.box((X,.0,.351),(w+.013,.438,.048),'graphite',.019,k=2)
    cushion(g,(X,.012,.418),w,.45,.090,m,X)
    h=.947 if tall else .73
    for t in (-1,1):
        x=X+t*(w*.5-.045)
        g.line([(x,.19,.345),(x,-.192,.343),(x,-.212,.389),(x,-.25,.703),(x,-.296,h)],.021,'iron',10,2)
        g.box((x,-.261,h-.034),(.036,.049,.045),'brass',.005)
    g.box((X,-.235,(h+.45)*.5),(w+.016,.049,h-.37),'board',.019,(-.134,0,0),2)
    g.box((X,-.199,(h+.495)*.5),(w,.088,h-.43),m,.044,(-.134,0,0),3)
    for u in (-1,1):
        for dz in (.57,h-.066):
            g.ell((X+u*w*.255,-.154-(dz-.70)*.134,dz),(.012,.008,.012),'bronz',10,6)
    for q in (-1,1):
        k=X+q*(s/2-.021)
        if tall:
            g.box((k,.002,.492),(.022,.039,.313),'steel',.006)
            g.line([(k,-.215,.58),(k,-.145,.637),(k,.14,.645),(k,.194,.586),(k,.122,.574),(k,.008,.58)],.013,'brass',8,3)
            g.box((k,.012,.655),(.033,.214,.039),'black',.013)
        if static:
            g.line([(X+q*w*.375,.165,.011),(X+q*w*.375,.121,.338),(X+q*w*.375,-.121,.338),(X+q*w*.375,-.166,.011)],.019,'iron',10)
            for j in (-1,1):g.stem((X+q*w*.375,.166*j,.014),.027,.022,'black',10)
    if tall:
        g.box((X,-.286,h-.131),(.161,.021,.057),'bronz',.005)
        g.card((X,-.298,h-.131),.154,.051,'sign11')
def mobile(code,title,pos,yaw,k,scl,typeA=True):
    g=geo(code,title,pos,yaw,k,'04 体感','T1 导柱升沉'if typeA else 'T2 转轴俯仰')
    w=scl*3-.036;L=w/2-.127
    g.box((0,.031,.028),(w,.487,.056),'iron',.012)
    for x in (-L,L):
        for t in (-1,1):
            g.box((x,t*.171,.065),(.169,.109,.019),'steel',.005)
            for j in (-1,1):stud(g,(x+j*.054,t*.171,.079),.015,2,'bronz')
        if typeA:
            for j in (-1,1):
                g.stem((x,.146*j,.138),.047,.152,'graphite',16)
                g.stem((x,.146*j,.188),.054,.037,'brass',18)
                g.stem((x,.146*j,.204),.032,.181,'silver',16)
        else:
            g.box((x,0,.127),(.114,.197,.139),'mint',.024)
            g.stem((x,0,.158),.088,.132,'teal',24,0)
            flange(g,(x+.07,0,.158),.072,(1,0,0),'brass',6)
    # Drive and moving carrier differentiated from fixed guide shoes.
    if typeA:
        g.stem((0,0,.122),.094,.118,'teal',24,2,.009)
        flange(g,(0,0,.181),.113,(0,0,1))
        for j in (-1,1):
            g.stem((j*.091,0,.121),.038,.11,'black',14)
        g.box((.196,0,.112),(.109,.176,.112),'jade',.016)
        datum=.285
    else:
        g.stem((-.36,0,.158),.104,.212,'teal',24,0,.008)
        g.box((-.36,.097,.127),(.18,.119,.146),'teal',.018)
        g.stem((-.203,.094,.127),.068,.251,'black',20,0,.008)
        for i in range(7):g.stem((-.268+i*.026,.094,.127),.073,.007,'iron',16,0)
        g.box((-.375,0,.070),(.230,.311,.037),'iron',.005)
        datum=.158
    g.line([(.2 if typeA else -.27,.022,.126),(.51,.14,.074),(.51,-.14,.088),(L-.13,-.162,.081)],.011,'black',7,3)
    # Opaque service guard is separately hideable in the review file.
    g.end()
    sh=Geo(child(g.root,code+'-Guard'))
    for i in (-1,1):
        sh.box((0,i*.239,.15),(w,.017,.223),'soot',.004)
        sh.box((i*(w/2-.015),0,.15),(.018,.469,.224),'soot',.004)
        for h in (.077,.122,.164,.196,.238):
            sh.box((0,i*.25,h),(w-.054,.016,.014),'iron',.003,k=1)
    plate(sh,(0,-.263,.154),.223,11)
    sh.end()
    ch=child(g.root,code+'-Carrier',(0,0,datum));h=Geo(ch)
    if typeA:
        h.stem((0,0,-.063),.041,.137,'silver',18)
        flange(h,(0,0,-.041),.066,(0,0,1),'iron',6)
        for x in (-L,L):
            for j in (-1,1):
                h.stem((x,.146*j,-.032),.054,.063,'nickel',16)
    else:
        h.stem((0,0,0),.04,w-.133,'steel',18,0)
        for x in (-L+.139,L-.139):
            h.stem((x,0,0),.073,.067,'yellow',18,0)
            h.box((x,0,.076),(.061,.145,.155),'iron',.008)
    h.box((0,.0,.31-datum),(w,.481,.061),'iron',.009,k=2)
    for u in (-1,1):h.box((0,u*.22,.276-datum),(w-.036,.022,.07),'bronz',.005)
    h.end()
    for i in range(3):
        c=Geo(child(ch,code+'-Seat'+str(i+1),((i-1)*scl,0,-datum)))
        chair(c,s=scl,m='seat' if k=='C'else 'green');c.end()
    ch['axis']='Z ±0.020 m' if typeA else 'X ±1.3 deg'
    return g.root
def seating():
    for k,spots in seats.items():
        mode=k=='X';ride=k in ('X','C');yaw=-90 if k=='C'else 0
        if ride:
            for i in (0,1):
                mobile(('T1'if mode else 'T2')+('a'if not i else 'b'),('导柱升沉三联席'if mode else '转轴俯仰三联席')+' · '+'甲乙'[i],(*spots[1+i*3],0),yaw,k,.578 if mode else .555,mode)
        for i,(x,y) in enumerate(spots):
            if ride and i<6:continue
            g=geo('ST-'+k+str(i+1),'旁观固定席'if ride else '候诊椅',(x,y,0),yaw,k,'03 家具')
            chair(g,static=True,tall=ride,m='hide'if k in 'AX'else 'green',s=.53)
            if ride:
                g.box((0,0,.076),(.37,.183,.122),'teal',.015)
                plate(g,(0,-.10,.084),.167,18)
            g.end()
def coat(g,t):
    # hanging garment: compressed opening at neck, sunken front seam, pocket flaps
    shade=['green','coat','lab','trench'][t]
    pp.loft(g,[(0,.24,.114),(.03,.244,.116),(.14,.24,.111),(.39,.221,.100),(.47,.207,.111),(.7,.22,.126),(.82,.227,.126),(.92,.209,.10),(.986,.124,.061),(.99,.081,.049)],shade,32,.079,phi=.67*t)
    for q in (-1,1):
        x=q*.22
        pp.garment(g,(x*.83,0,.876),(q*.264,-.063,.27+.037*sin(t)),.073,.057,shade,.102)
        g.stem((q*.264,-.063,.266+.037*sin(t)),.052,.062,'boot',14)
        g.stem((q*.264,-.063,.237+.037*sin(t)),.042,.011,'pitch',14)
        g.box((q*.126,-.104,.34),(.125,.023,.141),shade,.01,(.03,0,q*.19))
        g.box((q*.132,-.121,.393),(.131,.014,.04),shade,.005,(.03,0,q*.19))
        g.box((q*.087,-.097,.867),(.085,.041,.212),shade,.016,(.24,q*.525,0))
        g.beam((0,0,1.025),(q*.211,0,.918),.027,.017,'board',.003)
    g.box((0,-.116,.479),(.029,.014,.768),shade,.006)
    for i in range(5):pp.rivet(g,(0,-.131,.186+.134*i),.009,'nut')
    g.line([(0,0,.948),(0,0,1.047),(.034,0,1.072),(.039,0,1.102),(0,0,1.132),(-.031,0,1.10)],.006,'brass',8,4)
    g.stem((0,0,1.105),.02,.074,'iron',12,1)
    g.stem((0,0,1.19),.011,.157,'iron',12)
    g.stem((0,0,1.253),.052,.098,'black',16,1)
def glove(g,m='pale'):
    # Stage hand pointed down. Wrist at origin, palm faces the audience.
    g.ell((0,0,-.075),(.073,.036,.114),m,16,10)
    for i in range(4):
        x=(i-1.5)*.033;z=-.219-.037*sin(i)
        p=(x,-.006,-.121);q=(x*1.22,-.019,(z-.117)/2);v=(x*1.26,-.003,z)
        g.line([p,q,v],[.018,.015,.009],m,10,3)
        g.ell(v,.009,m,9,6)
        g.tor(q,.015,.0022,'bruise',n=10,k=4)
    g.line([(-.054,0,-.064),(-.099,-.009,-.109),(-.114,.001,-.166)],[.028,.022,.011],m,9,3)
    for j in range(5):g.ell((0,0,.01+j*.019),(.072,.060,.024),'bone'if j%2 else 'gauze',15,7,Euler((0,-.14+j*.02,.03)))
def rack():
    g=geo('J1','四件棉衣 · 平移衣架',(1.80,3.56,0),0,'L','05 舞台机关','短轨往返；远端第四件内藏双掌')
    for d in (-1,1):g.box((0,d*.061,2.188),(3.28,.041,.154),'iron',.012)
    for i in range(4):
        x=(i-1.5)*.89
        g.stem((x,0,2.832),.018,1.116,'steel',12)
        g.box((x,0,2.283),(.12,.16,.041),'iron',.004)
    g.stem((1.456,.136,2.278),.094,.21,'teal',18,1,.011)
    g.stem((1.456,-.034,2.278),.064,.062,'steel',16,1)
    g.box((0,0,2.298),(2.87,.024,.031),'black')
    for i in (-1,1):
        g.box((i*1.536,0,2.17),(.058,.209,.26),'yellow',.008)
        g.box((i*1.53,-.125,2.151),(.15,.043,.118),'iron',.004)
    g.end()
    ch=child(g.root,'J1-Carrier')
    h=Geo(ch);h.box((0,0,2.184),(2.11,.036,.042),'steel',.005);h.end()
    for k in range(4):
        a=child(ch,'J1-Coat'+str(k+1),((k-1.5)*.694,0,.922),(0,0,(k-1)*.028))
        h=Geo(a);coat(h,k);h.end()
        if k==3:
            for j,t in enumerate((-1,1)):
                q=child(a,'J1-Palm'+str(j),(.086*t,.085,.955),(0,.12*t,0))
                h=Geo(q);glove(h)
                pp.garment(h,(0,.008,.083),(0,.185,.237),.052,.066,'trench')
                h.end()
def screen():
    # Captive vertical foil between protective viewing pane and back shield.
    g=geo('J2','双层收卷幕与隔离闸',(13.08,2.99,0),-90,'T','05 舞台机关','白幕与隔离闸为不同卷材。平面背罩隔开表演者。')
    for j in (-1,1):
        g.box((j*1.595,0,1.5),(.084,.163,2.685),'iron',.009)
        for i in range(8):stud(g,(j*1.595,-.084,.383+.33*i),.016)
    g.box((0,0,3.191),(3.36,.248,.099),'iron',.011)
    g.card((0,.101,1.545),3.22,2.61,'glass')
    for k in (0,1):
        y=.061 if k==0 else -.042
        g.stem((0,y,2.86+.183*k),.087,3.22,'graphite',27,0)
        flange(g,(1.61,y,2.86+.183*k),.123,(1,0,0),'steel')
        g.stem((-1.65,y,2.86+.183*k),.078,.208,'teal',21,0,.009)
        h=Geo(child(g.root,'J2-'+('White'if k==0 else 'Gate'),(0,y,2.79)))
        h.box((0,0,-1.29),(3.135,.016,2.58),'wrap' if k==0 else 'iron')
        if k:
            for i in range(24):
                z=-.067-i*.106
                h.box((0,-.018,z),(3.1,.029,.099),'graphite',.011,k=2)
                h.box((0,-.033,z-.024),(3.09,.012,.011),'nickel')
            plate(h,(0,-.041,-1.289),.672,6)
        else:
            for q in (-1,1):h.box((1.457*q,-.009,-1.29),(.067,.006,2.58),'canv')
        h.box((0,-.02,-2.546),(3.16,.041,.068),'brass' if k==0 else 'yellow',.005)
        h.end()
        h.root.scale.z=.007
    g.end()
def cot():
    g=geo('J3','留痕病床',(11.772,8.996,0),0,'K','05 舞台机关','床侧向观众，压痕和回弹为台内错觉。')
    for i in(-1,1):
        x=i*.90
        g.line([(x,-.335,.082),(x,-.335,.867),(x,-.26,.98),(x,.26,.98),(x,.335,.867),(x,.335,.082)],.022,'ivory',13,3)
        for j in range(5):
            y=(j-2)*.115
            g.stem((x,y,.69),.011,.439,'ivory',10)
        for k in (-1,1):
            g.stem((x+.011,k*.335,.061),.057,.036,'black',16,1)
            g.stem((x+.011,k*.335,.061),.032,.041,'steel',12,1)
            g.box((x,k*.335,.136),(.042,.054,.038),'iron',.005)
            g.stem((0,.333*k,.438),.026,1.826,'ivory',14,0)
    for j in range(13):
        g.stem((-.828+j*.138,0,.448),.013,.671,'iron',9,1)
    g.box((0,.0,.481),(1.74,.672,.045),'green',.021)
    for x in (-.56,.56):
        g.stem((x,.112,.388),.05,.162,'teal',16,1)
        g.stem((x,-.009,.384),.026,.152,'iron',12,1)
    g.end()
    h=Geo(child(g.root,'J3-Quilt',(0,0,.486)))
    cushion(h,(0,0,.078),1.759,.714,.165,'snow',2.)
    for j in range(7):
        x=-.753+.241*j
        h.line([(x+sin(j*2)*.019,-.352,.061),(x-.024,-.33,.149),(x,.06,.161),(x+.041,.31,.152),(x+.076,.344,.073)],.005,'wrap',7,3)
    h.end()
    p=geo('B04','床头凹枕',(12.359,9.0,.653),-7,'K','03 家具')
    cushion(p,(0,0,.051),.414,.575,.112,'wrap',1.5);p.end()
def fan(g,P,r):
    x,y,z=P
    g.tor(P,r,.018,'steel',(0,1,0),36)
    g.stem((x,y+.029,z),r,.021,'pitch',24,1)
    for i in range(7):
        a=tau*i/7
        g.ell((x+.50*r*cos(a),y,z+.50*r*sin(a)),(.444*r,.017,.165*r),'mint',16,8,Euler((.32,-a+.39,0)))
    g.stem((x,y-.029,z),r*.144,.057,'brass',16,1)
    for n in (.35,.57,.78,.92):g.tor((x,y-.064,z),r*n,.004,'iron',(0,1,0),32,5)
    for j in range(4):
        a=j*pi/2+.39
        g.cyl((x,y-.064,z),(x+r*cos(a),y-.064,z+r*sin(a)),.005,'iron')
def vent():
    g=geo('J4','回风大窗 · 软网与替袖',(7.637,8.645,0),0,'K','05 舞台机关','窗后低台。可挠网片只承道具袖重量。')
    for j in (-1,1):
        g.box((j*1.339,0,1.615),(.19,.123,2.13),'teal',.018)
        for z in (.77,1.39,1.83,2.34):stud(g,(j*1.339,-.073,z),.023)
        g.box((j*1.2,.026,1.56),(.044,.063,2.026),'steel',.004)
    g.box((0,0,2.55),(2.62,.125,.30),'graphite',.011)
    for k in range(17):
        g.box(((k-8)*.134,-.076,2.55),(.061,.054,.241),'iron',.005,(.03,.11,0))
    g.box((0,.017,.695),(2.52,.106,.301),'iron',.011)
    for j in range(3):g.box((0,-.045,.591+j*.10),(2.37,.044,.066),'steel',.009,(.36,0,0))
    g.end()
    n=Geo(child(g.root,'J4-Grate',(0,.034,.804)))
    for i in range(21):
        n.stem(((i-10)*.115,0,.157),.0035,.313,'iron',6)
    for i in range(4):n.stem((0,0,.019+.094*i),.004,2.34,'bronz',6,0)
    n.end()
    h=Geo(child(g.root,'J4-Scarf',(.315,-.003,1.08)))
    # Variable-width knit over the wire. The fringe and seam follow gravity.
    def scarf(u,v):
        x=.038*sin(u*7.1)+.148*u**3+.104*(v-.5)
        y=.055-.099*min(1,u*4.8)+.009*sin(v*13+4*u)+.008*cos(u*22)
        z=-.378*u+.113*sin(min(1,u*4.6)*pi*.73)+.012*cos(v*7)*u+.003*cos(u*41+v)
        return x,y,z
    n=h.add(scarf(i/32,j/8)for i in range(33)for j in range(9))
    for i in range(32):
        for j in range(8):
            a=9*i+j
            h.face((a,a+9,a+10,a+1),'denim'if i in (25,27,28)else 'field',[(.015*k,.021*p)for k,p in ((j,i),(j,i+1),(j+1,i+1),(j+1,i))],True,n)
    for j in range(12):
        p=V(scarf(1,j/11));h.cyl(p,p+V((.008*sin(j),.004*sin(.8*j),-.024-.007*sin(1.31*j))),.0026,'aged',6)
    h.end()
def star(g,p,r):
    x,y,z=p
    P=[(x+(r if i%2==0 else .423*r)*sin(i*pi/5),y,z+(r if i%2==0 else .423*r)*cos(i*pi/5)) for i in range(10)]
    for i in range(10):
        g.quad([P[(i+1)%10],P[i],(x,y-.031,z)],'ruby'if i%2 else 'oxide')
def well():
    # The shaft window contains an illusion, no second room.
    g=geo('J5','井窗砌门 · 星徽景带',(7.96,3.413,0),0,'P','05 舞台机关','竖向卷景；预演只抽取观景窗内的一段。')
    g.box((0,.138,1.68),(1.53,.066,3.25),'pitch')
    for j in (-1,1):
        g.box((j*.65,-.046,1.63),(.063,.072,2.38),'iron',.005)
        for z in (.79,2.37):stud(g,(j*.651,-.087,z),.024)
    g.box((0,.074,1.66),(1.42,.046,3.22),'slab')
    for j in (-1,1):
        g.box((j*.586,-.005,1.65),(.059,.05,2.73),'yellow',.006)
        g.stem((0,.012,1.65+j*1.346),.088,1.289,'iron',19,0)
    g.end()
    for i in range(-5,6):
        z=i*.264
        b0=Geo(child(g.root,'J5-Tile%02d'%(i+5),(0,0,1.65+z)))
        b0.box((0,.041,0),(1.216,.012,.263),'slab')
        b0.box((0,.026,-.129),(1.22,.018,.011),'iron')
        for j in range(-1,2):b0.box((j*.447+(-1 if i%2 else 1)*.099,.026,.0),(.013,.017,.254),'iron')
        b0.end()
    h=Geo(child(g.root,'J5-Band',(0,0,1.63)))
    h.stem((0,-.027,.131),.391,.014,'nut',40,1)
    h.tor((0,-.048,.131),.399,.022,'bronz',(0,1,0),42)
    star(h,(0,-.062,.131),.331)
    for i in range(8):
        a=tau*i/8;stud(h,(.362*cos(a),-.048,.131+.362*sin(a)),.013)
    h.end()
def blinds():
    g=geo('J6','洗印百叶',(3.58,8.598,0),0,'A','05 舞台机关','窗后同步轴百叶；展示开及闭两态。')
    for j in (-1,1):g.box((j*.865,0,1.64),(.045,.069,2.233),'iron',.007)
    g.box((0,0,2.673),(1.73,.084,.11),'iron',.012);g.end()
    for i in range(11):
        h=Geo(child(g.root,'J6-%02d'%i,(0,0,.69+.182*i),(rad(76),0,0)))
        h.box((0,0,0),(1.7,.018,.184),'mint',.006)
        h.stem((0,0,0),.019,1.761,'iron',10,0);h.end()
def draftcurtain():
    # Soft floor-free return flaps at the two doglegs. Never a locked door.
    for k in ('G3','G4'):
        x,y=cm(k)
        g=geo('DR-'+k,'井口软帘 '+k,(x,y,0),0,'X','05 舞台机关')
        for j in range(2):
            w=gaps[k]['w']/2-.028
            h=Geo(child(g.root,'Flap-'+k+str(j),((j-.5)*w,0,0)))
            for i in range(7):
                xx=w*((i+.5)/7-.5)
                h.box((xx,-.01+.009*cos(i*3),1.279),(w/7+.002,.018,2.383),'green'if i%2 else 'trench',.003,k=1)
                for z in (.244,.286,2.302):
                    h.box((xx,-.033,z),(w/7,.008,.026),'canv')
            h.end()
def assemble():
    draftcurtain();seating();rack();screen();cot();vent();well();blinds()
