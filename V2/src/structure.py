"""Continuous plaster coats, separate head trims, service hinges, thresholds
and overheads. The survey, not a 2D illustration, is the source of all geometry.
"""
from still_life import *
def zone_at(x,y):
    for k,(_,pts) in ZONES.items():
        ok=False
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]):
            if (y1<y)!=(y2<y) and x<x1+(y-y1)/(y2-y1)*(x2-x1):ok=not ok
        if ok:
            if k=='C' and x>12.94:return 'T'
            if k=='H' and y>3.02 and x<3.52:return 'L'
            return k
    return 'O'
def lining(k):
    return {'H':'ochre','L':'dark','W':'plaster','R':'clinic','E':'plaster','P':'dark','X':'dark','A':'dark','B':'tilewall','K':'clinic','C':'dark','T':'plaster','F':'ochre'}.get(k,'soot')
def floor(k):
    return {'H':'tile','W':'slab','R':'slab','E':'tile','P':'rustfloor','X':'rustfloor','A':'slab','B':'tile','K':'rustfloor','C':'board','F':'rustfloor'}[k]
def panel(g,pts,z,m):
    p=[V((x,y,z)) for x,y in pts]
    idx=tessellate_polygon([p])
    for e in idx:
        v=[p[i] for i in e] if isinstance(e[0],int)else e
        if (v[1]-v[0]).cross(v[2]-v[0]).z<0:v=v[::-1]
        if z>0:v=v[::-1]
        g.quad(v,m,[(q.x/SZ[m],q.y/SZ[m])for q in v])
def deck():
    for k,(title,pts) in ZONES.items():
        g=geo('FL-'+k,'地坪 · '+title,z=k,family='00 地坪',review=False)
        panel(g,pts,0,floor(k));g.end()
        g=geo('RF-'+k,'吊顶 · '+title,z=k,family='95 顶棚',review=False)
        panel(g,pts,H,'soot')
        # Channels stop short at the last interior point, even at the oblique returns.
        for ix in range(12):
            x=.72+1.27*ix;r=[]
            for (X,Y),(u,v) in zip(pts,pts[1:]+pts[:1]):
                if (X<x)!=(u<x):r.append(Y+(x-X)/(u-X)*(v-Y))
            if len(r)==2 and abs(r[0]-r[1])>.18:
                g.box((x,sum(r)/2,H-.051),(.072,abs(r[0]-r[1])-.12,.112),'iron',.008)
        g.end()
    g=geo('BASE','总装台座',family='00 地坪',z='O',review=False)
    g.box((7.5,5,-.107),(15.14,10.14,.19),'soot',.021)
    g.box((7.5,5,-.204),(15.17,10.17,.024),'bronz',.007);g.end()
def layer(w):
    p=mid(w['a'],w['b']);a=on(w);l=math.dist(w['a'],w['b']);d=w['t'];k=w['id']
    zn=[zone_at(p[0]-i*sin(a)*.09,p[1]+i*cos(a)*.09)for i in(-1,1)]
    return p,a,l,d,k,zn
def body(g,w,z0,z1,base=False):
    p,a,l,d,k,zn=layer(w)
    if z1-z0<.001:return
    midz=(z0+z1)/2
    g.box((0,0,midz),(l+.015,d-.005,z1-z0),'cement',.003,k=1)
    for i,zone in zip((-1,1),zn):
        m=lining(zone)
        g.box((0,i*(d-.004)/2,midz),(l+.004,.006,z1-z0),m)
        if base:
            g.box((0,i*(d/2+.01),.069),(l,.024,.138),'teal' if zone in 'EB'else 'darkmt',.003,k=1)
            g.box((0,i*(d/2+.014),.144),(l,.025,.017),'iron',.002,k=1)
        if z1>=H and zone!='O':
            g.box((0,i*(d/2+.022),3.206),(l,.045,.14),'soot',.004,k=1)
def walls_all():
    for w in walls:
        p,a,l,d,k,z=layer(w)
        g=geo('WL-'+k,'隔墙 '+k,(*p,0),math.degrees(a),family='01 分隔',z=z[0] if z[0]!='O'else z[1],review=False)
        body(g,w,0,H,True)
        if l>.78:
            for i,k0 in zip((-1,1),z):
                if k0=='O':continue
                Y=i*(d/2+.022)
                for h,r in [(2.93,.018),(2.99,.012)]:
                    g.stem((0,Y,h),r,l,'iron',8,0)
                count=math.ceil(l/1.15)
                for j in range(count):g.box(((j+.5)*l/count-l/2,Y,2.96),(.028,.059,.116),'graphite')
                if l>1.27 and k0 in 'BWREXT':
                    yp=i*(d/2+.033)
                    g.line([(-l/2,yp,2.83),(-l*.26,yp,2.74),(l*.26,yp,2.79),(l*.49,yp,2.83)],.011,'black',7,4)
        g.end()
    for k,w in gaps.items():
        p,a,l,d,k,z=layer(w)
        zone=z[0] if z[0]!='O'else z[1]
        g=geo('OP-'+k,w['label'],(*p,0),math.degrees(a),family='02 门窗',z=zone,review=False)
        hi=w['head'];lo=w['sill'];kind=w['kind'];win=kind=='w'
        body(g,w,hi,H)
        body(g,w,0,lo,lo>0)
        m='iron'if win else 'graphite';tab='bronz'if zone in 'HACT'else 'teal'
        for j in (-1,1):
            xx=(l/2+.012)*j
            g.box((xx,0,(hi+lo)/2),(.068,d+.069,hi-lo+.03),m,.006)
            for t in (-1,1):
                g.box((xx,t*(d/2+.036),(hi+lo)/2),(.034,.018,hi-lo),'iron',.003,k=1)
                for n in range(4):
                    zz=lo+.145+n*(hi-lo-.29)/3.
                    g.stem((xx,t*(d/2+.046),zz),.012,.013,'steel',6,1)
        g.box((0,0,hi),(l+.074,d+.069,.094),m,.008)
        if lo:
            g.box((0,0,lo),(l+.065,d+.094,.109),m,.007)
            g.box((0,0,lo+.053),(l+.051,d+.071,.012),tab,.003)
        if win:
            # Single physical plane avoids doubling transmission through shadow bounce.
            g.card((0,-.002,(hi+lo)/2),l-.015,hi-lo-.02,'glass')
            for i in (-1,1):
                g.box((i*(l*.5-.038),0,(hi+lo)/2),(.042,.075,hi-lo),'nut',.003)
                for j in (-1,1):g.box((i*(l*.5-.055),.038*j,(hi+lo)/2),(.014,.017,hi-lo),'bronz',.003)
            if k in ('V0','V2','V5','V6'):
                for j in (-1,1):
                    for h,u in [(hi,-1),(lo,1)]:
                        g.beam((j*(l/2-.034),-.052,h+.18*u),(j*(l/2-.185),-.052,h+.034*u),.051,.043,'nickel',.004)
                for i in range(9):
                    x=(i-4)*l*.10
                    g.stem((x,-.088,hi),.012,.024,'bronz',8,1)
            if k in ('V5','V6'):
                for i in range(11):
                    g.box((0,-.022,lo+.166+i*(hi-lo-.332)/10),(l-.14,.071,.034),'iron',.004,(.27,0,0),1)
        elif kind!='g':
            # Leaf proxies for locations only. Exterior releases swing away from audience.
            m='teal' if kind=='e' else lining(zone)
            ext=kind=='e'
            g.box((0,0,hi*.5),(l-.041,.046,hi-.023),m,.005)
            for j in (-1,1):
                if ext:
                    for zz in (.65,1.81):
                        g.box((0,j*.029,zz),(l-.24,.012,.82),'mint',.005)
                        g.box((0,j*.038,zz),(l-.29,.012,.77),'teal',.003)
                    g.box((0,j*.046,1.19),(l-.31,.041,.058),'steel',.009,k=2)
                    g.box((0,j*(d/2+.037),hi+.123),(.293,.027,.094),'jade',.006)
                    g.box((0,j*(d/2+.054),hi+.123),(.169,.012,.019),'lit3')
                else:
                    g.box((l*.39,j*.035,1.11),(.068,.024,.139),'darkmt',.005)
                    g.stem((l*.39,j*.052,1.12),.017,.035,'iron',12,1)
                    for i in range(4):g.box((0,j*.03,.24+.055*i),(l*.43,.019,.019),'iron',.004,(.42,0,0),1)
        else:
            # Deep return bands and nonfunctional steel guides. Clear walk-throughs.
            for j in (-1,1):
                for t in (-1,1):
                    x=j*(l*.5+.028)
                    g.box((x,t*(d/2+.057),.23),(.036,.028,.109),'iron')
                    g.box((x,t*(d/2+.074),.22),(.024,.006,.071),'lit5')
                g.box((0,j*(d/2+.046),hi-.009),(l*.93,.032,.041),tab,.004)
                if j<0:
                    plate(g,(0,-d/2-.041,hi+.19),.698,{'G1':0,'G2':1,'G3':16,'G4':17,'G5':2,'G6':2,'G7':3,'G8':4,'G9':5}[k])
        g.end()
def backbone(g,a,c,r,m='iron',count=2):
    u=units(a,c)
    g.cyl(a,c,r,m,18)
    for i in range(count):
        p=V(a).lerp(V(c),(i+.5)/count)
        g.cyl(p-u*.044,p+u*.044,r+.012,'darkmt',12)
        if i==0 or i==count-1:flange(g,p,r+.039,u,'bronz',6)
def ceiling():
    runs=[('H',(.24,.26,3.08),(4.18,.26,3.08)),('W',(.13,4.86,2.91),(6.95,4.86,2.91)),('E',(5.29,7.79,3.06),(9.91,7.79,3.06)),
        ('K',(2.57,9.64,3.095),(12.81,9.64,3.095)),('A',(.47,6.03,2.94),(.47,9.86,2.94)),('B',(10.88,7.81,3.03),(14.85,7.81,3.03)),
        ('C',(10.77,.12,2.91),(10.77,4.1,2.91)),('X',(6.08,2.45,2.89),(10.19,2.45,2.89)),('R',(10.59,5.27,2.91),(14.85,5.27,2.91)),
        ('F',(4.52,.12,2.97),(4.52,3.01,2.97))]
    for k,a,c in runs:
        g=geo('PIP-'+k,'回风双管',z=k,family='96 上空',review=False)
        u=units(a,c);d=u.cross(V((0,0,1)))
        for t,r,m in [(-.106,.102,'iron'),(.109,.072,'oxide'),(.252,.024,'steel')]:
            A=V(a)+t*d;C=V(c)+t*d
            backbone(g,A,C,r,m,max(1,round(math.dist(A,C)/1.6)))
        for i in range(3):
            p=V(a).lerp(V(c),.16+.34*i)
            g.box(p-V((0,0,.142)),(.048,.63,.054)if abs(d.y)>.1 else (.63,.048,.054),'graphite',.004)
            for k2 in (-1,1):g.cyl(p+k2*.305*d-V((0,0,.14)),p+k2*.305*d+V((0,0,3.36-p.z)),.009,'steel',8)
        g.end()
def bulb(g,r=.067,h=.14,m='lit0'):
    g.lathe((0,0,.01),[(.013,-h),(.059,-h+.018),(r,-h+.051),(.051,-.054),(.036,0)],m,18)
    g.stem((0,0,.023),.047,.062,'iron',16)
    for z in (.012,.026,.039):g.tor((0,0,z),.046,.004,'brass',n=16,k=5)
def shade(g):
    g.lathe((0,0,0),[(.218,-.098),(.227,-.089),(.208,-.074),(.122,-.032),(.097,.016),(.086,.064),(.05,.085),(.026,.12)],'teal',28,caps=False)
    g.tor((0,0,-.092),.222,.009,'steel',n=32)
    bulb(g)
def tube(g,w=1.10,lit='lit1'):
    g.box((0,0,.02),(w,.173,.082),'iron',.012)
    g.box((0,0,-.024),(w-.02,.185,.025),'ivory',.005)
    for y in (-.043,.043):
        g.stem((0,y,-.069),.023,w-.068,lit,14,0)
        for k in (-1,1):g.box((k*(w/2-.049),y,-.061),(.072,.069,.076),'iron',.007)
    for j in range(8):
        X=(j-3.5)*w/9
        g.line([(X,-.098,-.015),(X,-.082,-.102),(X,.082,-.102),(X,.098,-.015)],.0035,'iron',6)
fixture=[('H',1.70,1.63,2.68,0),('X',8,1.68,2.73,0),('W',2.83,5.39,2.72,0),('E',7.34,7.10,2.72,0),('A',1.44,7.76,2.75,90),('B',12.83,7.39,2.79,0),('C',11.72,2.13,2.57,90),('R',12.13,5.93,2.74,0),('F',5.25,1.18,2.63,0),('K',7.48,9.05,2.81,0),('T',14.13,2.17,2.87,90)]
def lightshells():
    for k,x,y,h,a in fixture:
        g=geo('LP-'+k,'搪瓷罩灯' if k in 'HCAF'else '双管笼灯',(x,y,h),a,k,'96 上空')
        if k in 'HCAF':
            shade(g);g.stem((0,0,.12+(H-h-.12)/2),.009,H-h-.12,'black',9)
        else:
            tube(g)
            for i in (-1,1):g.stem((.364*i,0,(H-h)/2),.003,H-h,'iron',6)
        g.end()
def assemble():
    deck();walls_all();ceiling();lightshells()
