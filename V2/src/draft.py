"""Coordinated vector plans for both CAD and print. XY metres, drawing entities
millimetres at full size. Each DXF has an A2 viewport and its own point of origin."""
from paper import *
import os
os.environ.setdefault('XDG_CACHE_HOME',str(TEMP/'tmp'))
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf import zoom
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box
from shapely.ops import unary_union
from clearances import assets,mesh
from book import csvfile,sl,sec,get
from stage import PathMark
from collections import defaultdict
from math import cos,sin,pi,atan2,sqrt,radians
geom=assets()
def close(x,y,eps=.0001):return abs(x-y)<eps
A2=(594,420)
ROOMS={k:Polygon(q)for k,(_,q)in ZONES.items()}
LAYER={'A-GRID':(8,13,ASH),'A-WALL':(7,50,INK),'A-PART':(8,25,MUTED),'A-DOOR':(4,35,STEEL),'A-GLAZ':(4,25,STEEL),
      'A-WORK':(6,25,DUSK),'A-LINE':(8,18,MUTED),'A-DIM':(3,18,MOSS),'A-NOTE':(7,25,INK),'A-DATUM':(8,13,MUTED),
      'S-FOOT':(2,25,'#876A44'),'S-EQUIP':(1,35,CLAY),'S-BED':(4,30,STEEL),'S-PROP':(32,25,'#766149'),
      'S-CEIL':(4,25,STEEL),'S-MAINT':(6,25,DUSK),'S-SET':(8,18,ASH),'S-SOUND':(3,25,MOSS),
      'L-PLAY':(30,35,YELLOW),'L-GUIDE':(2,25,MOSS),'L-SIGHT':(32,18,CLAY),'L-MEDIA':(6,25,DUSK),'L-CAMERA':(3,25,STEEL),
      'P-MAIN':(7,40,INK),'P-ENTRY':(4,40,STEEL),'P-WEST':(30,40,CLAY),'P-EAST':(4,40,MOSS),'P-CAST':(6,35,DUSK),'P-STOP':(8,18,MUTED),
      'R-STAGE':(6,35,DUSK),'R-AIR':(4,25,STEEL),'R-OUT':(3,35,MOSS),'R-ZONE':(2,16,YELLOW),
      'M-FRAME':(7,35,INK),'M-MOVE':(1,40,CLAY),'M-SENSOR':(30,25,YELLOW),'M-IO':(4,25,STEEL),'M-HOLD':(3,25,MOSS),
      '0-TITLE':(7,25,INK),'0-VIEW':(8,13,ASH)}
for k in ('S-EQUIP','S-BED','P-CAST','A-PART','S-PROP'):
    for j,thick in [('-OUT',25),('-IN',13)]:
        LAYER[k+j]=(LAYER[k][0],thick,LAYER[k][2])
def drawing():
    d=ezdxf.new('R2018',setup=True)
    d.units=ezdxf.units.MM;d.header['$MEASUREMENT']=1;d.header['$INSUNITS']=4
    for name,(ci,weight,c)in LAYER.items():
        d.layers.new(name,dxfattribs={'color':ci,'lineweight':weight,'plot':0 if name=='0-VIEW'else 1})
    d.styles.new('ST-ZH',dxfattribs={'font':'simhei.ttf'})
    d.styles.new('ST-ISO',dxfattribs={'font':'Arial.ttf'})
    return d
def xy(v):return tuple(round(1000*u,3)for u in v[:2])
def col(k):return LAYER[k][2]
def tag(q):return '%d'%round(1000*q)
def paper(s):return 1000./s
def pathcode(z):return (z[0],z[1])
def normalize(p):
    d=math.hypot(*p);return tuple(v/d for v in p)
def shift(p,u,t):return tuple(a+b*t for a,b in zip(p,u))
def poly(p,w=0):return Polygon(p).buffer(w)
def outline(p,t):return LineString([p['a'],p['b']]).buffer(t/2,cap_style='flat')
def rectangle(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def rotate(x,y,theta):
    return (x*cos(theta)-y*sin(theta),x*sin(theta)+y*cos(theta))
class Plot:
    # A2. Drawing area x18–444 y39–368. Notes to right. 
    def __init__(self,p,dst,code,title,english,scale=40,center=(7.5,5.04),north=True,dept='空间与动线',draw=True):
        self.p=p;self.doc=d=drawing() if draw else None;self.m=d.modelspace()if d else None
        self.code=code;self.title=title;self.english=english
        self.ratio=scale;self.sc=1000/scale;self.cx,self.cy=center
        self.x0=231.1-self.sc*self.cx;self.y0=203.4-self.sc*self.cy
        self.dst=Path(dst)/(code+'_'+english.lower().replace(' ','_')+'.dxf')
        self.span=(18.,39.4,444.2,367.6)
        self.ext=box(*self.inv(18,39.4),*self.inv(444.2,367.6))
        self.focus=None
        self.ps=None
        if d:
            lay=self.ps=d.layouts.active_layout()
            lay.page_setup(size=A2,margins=(0,0,0,0))
            lay.add_viewport(center=(231.1,203.5),size=(425.8,328),view_center_point=xy(center),view_height=328*scale,dxfattribs={'layer':'0-VIEW'})
        p.mark(code+'   '+title)
        p.box(10,10,574,400,None,INK,.49)
        p.box(10,379,574,31,INK)
        p.box(10,379,3.1,31,CLAY)
        p.label(20,396.8,'12   /   STATION    02       '+'·     '+dept,3.9,'#A5C7BB','b')
        p.label(20,384.6,title,8.84,WHITE,'b',maxw=249)
        p.label(440,386.3,english.upper(),4.51,WHITE,'m','r',maxw=171)
        p.label(460,389.2,code,11.3,WHITE,'n')
        p.label(576,389,'1 : '+str(scale),5.75,WHITE,'m','r')
        p.line(450,10,450,410,MUTED,.39);p.line(10,32,584,32,INK,.49)
        p.label(20,18.11,'十二号站     /     方案与排演校核',4.19,INK,'b')
        p.label(125,18.22,'轴线与运动仅作设计依据。未经现场测绘和专项复核，严禁直接施工或载人。',3.62,CLAY,'b')
        p.label(441,18.41,'A2     594 × 420     /     MM',3.48,MUTED,'m','r')
        p.label(460,18.28,'ST12     02       /       '+code,3.86,INK,'n')
        p.label(574,18.28,'%02d'%p.n,4.1,MUTED,'m','r')
        if d:
            self.ps.add_lwpolyline([(10,10),(584,10),(584,410),(10,410)],close=True,dxfattribs={'layer':'0-TITLE'})
            for l in [[(10,379),(584,379)],[(450,10),(450,410)],[(10,32),(584,32)]]:self.ps.add_lwpolyline(l,dxfattribs={'layer':'0-TITLE'})
            self.papertext(19,389,title,7.9);self.papertext(461,388,code+'    1 : '+str(scale),6.1)
            self.papertext(19,18,'ST12   /   02     '+english.upper()+'     |     CONCEPT DESIGN    ·    NOT FOR CONSTRUCTION    /    MM',3.7)
        if north:
            p.label(26.2,360.9,'N',3.83,INK,'n','c')
            p.pathline([(26.2,358.5),(29.3,346.7),(26.2,349),(23.1,346.7)],INK,.22,INK,True)
            p.pathline([(26.2,357.3),(28.7,347.4),(26.2,349.55)],WHITE,.05,WHITE,True)
        self.sidenext=363
    def papertext(self,x,y,v,h=3.3):
        if self.ps is not None:self.ps.add_text(v,dxfattribs={'layer':'0-TITLE','height':h*.82,'style':'ST-ZH'}).set_placement((x,y))
    def inv(self,x,y):return (x-self.x0)/self.sc,(y-self.y0)/self.sc
    def loc(self,p):return (self.x0+self.sc*p[0],self.y0+self.sc*p[1])
    def board(self,items,small=False):
        y=self.sidenext
        f=3.57 if small else 3.92;dy=5.94 if small else 6.67
        for j,(title,paras)in enumerate(items):
            self.p.line(459,y+6,574,y+6,ASH,.24)
            self.p.label(459,y-2.5,title,4.69,STEEL,'b',maxw=115)
            self.papertext(459,y-2.5,title,4.44)
            y-=12.54
            if type(paras)==str:paras=[paras]
            for t in paras:
                for q in split(t,114.51,f):
                    self.p.label(459,y,q,f,INK,'c',maxw=115)
                    self.papertext(459,y,q,f)
                    y-=dy
                y-=3.3
            y-=6.21
        self.sidenext=y
        assert y>23,(self.code,y)
    def scaleBar(self,x=459,y=50,n=3):
        d=1000/self.ratio
        if d*n>111:d=d/2;unit=.5
        else:unit=1
        for k in range(n):
            self.p.box(x+d*k,y,d,2,INK if not k%2 else WHITE,INK,.24)
            self.p.label(x+d*k,y+4.3,str(k*unit),2.87,MUTED,'m')
        self.p.label(x+d*n,y+4.3,'%g m'%(n*unit),2.87,MUTED,'m','r')
    def save(self):
        if self.sidenext>=76 and self.ratio>=20:self.scaleBar()
        if self.doc:
            self.doc.header['$LTSCALE']=self.ratio
            zoom.extents(self.m,factor=1.04)
            self.doc.saveas(self.dst)
        self.p.next()
    def L(self,pts,k='A-LINE',th=None,c=None,dash=False,close=False,fill=None):
        if len(pts)<2:return
        pts=[pathcode(p)for p in pts]
        style={'layer':k}
        if dash:style['linetype']='DASHED'
        if self.m is not None:self.m.add_lwpolyline([xy(x)for x in pts],close=close,dxfattribs=style)
        self.p.pathline([self.loc(j)for j in pts],c or col(k),th or LAYER[k][1]/100,fill,close,[2,1.4]if dash else None)
    def box(self,x,y,w,h,k='A-LINE',th=None,c=None,fill=None,dash=False):
        self.L(rectangle(x,y,w,h),k,th,c,close=True,fill=fill,dash=dash)
    def dot(self,a,r,k='A-GRID',th=.23,fill=None,c=None):
        if self.m is not None:self.m.add_circle(xy(a),r*1000,dxfattribs={'layer':k})
        self.p.circle(*self.loc(a),r*self.sc,fill,c or col(k),th)
    def T(self,x,y,text,h=3.3,k='A-NOTE',f=None,align='c',angle=0,c=None,pad=None,maxw=0,dxf=None):
        h=float(h);v=str(text)
        f=f or ('n' if v.isascii()else 'b')
        co=c or col(k)
        a=dxf if dxf is not None else v
        if self.m is not None and a:
            size=h*.83*self.ratio
            o=self.m.add_text(a,dxfattribs={'height':size,'layer':k,'rotation':angle,'style':'ST-ISO' if a.isascii()else 'ST-ZH'})
            if maxw:o.dxf.width=min(.94,maxw/max(.05,width(a,f,h)))
            o.set_placement(xy([x,y]),align={'c':TA.MIDDLE_CENTER,'l':TA.MIDDLE_LEFT,'r':TA.MIDDLE_RIGHT}[align])
        X,Y=self.loc((x,y))
        if pad:
            w=min(width(v,f,h),maxw)if maxw else width(v,f,h);d={'c':-w/2,'l':0,'r':-w}[align]
            pc=self.p.c;pc.saveState();pc.translate(X,Y);pc.rotate(angle)
            self.p.box(d-.94,-h*.63,w+1.88,h*1.287,pad,r=.48)
            pc.restoreState()
        self.p.c.saveState();self.p.c.translate(X,Y);self.p.c.rotate(angle)
        self.p.label(0,-h*.339,v,h,co,f,align,maxw=maxw)
        self.p.c.restoreState()
    def arrow(self,pts,k='P-MAIN',size=3.4,th=None,c=None,dash=False,last=True):
        self.L(pts,k,th,c,dash)
        if len(pts)<2 or not last:return
        a,b=pts[-2:]
        l=math.dist(a,b)
        if l<1e-4:return
        d=size/self.sc
        v=((b[0]-a[0])/l,(b[1]-a[1])/l)
        u=(v[1],-v[0])
        q=shift(b,v,-d)
        self.L([shift(q,u,.37*d),b,shift(q,u,-.37*d)],k,.1,c,close=True,fill=c or col(k))
    def pin(self,point,text,k='A-NOTE',h=3.31,iso=False,fill=WHITE):
        r=(2.9 if not iso else 3.95)/self.sc
        self.dot(point,r,k,.27,fill)
        self.T(*point,text,h,k)
    def dim(self,a,b,at,vertical=False,edge=None,text=None,k='A-DIM'):
        if b<a:a,b=b,a
        if b-a<.01:return
        def pt(v,w):return (w,v)if vertical else(v,w)
        c=col(k);h=2.82;d=2.28/self.sc
        edge=edge if edge!=None else at+4.21/self.sc
        x0,x1=pt(a,at),pt(b,at)
        self.p.line(*self.loc(x0),*self.loc(x1),c,.18)
        for p in [a,b]:
            self.p.line(*self.loc(pt(p,edge)),*self.loc(pt(p,at+math.copysign(d,at-edge))),c,.16)
            self.p.line(*self.loc(pt(p-.4*d,at-.48*d)),*self.loc(pt(p+.4*d,at+.48*d)),c,.39)
        if self.m is not None:
            name='ST'+str(self.ratio)
            if name not in self.doc.dimstyles:
                style=self.doc.dimstyles.duplicate_entry('EZDXF',name)
                for at0,u in [('dimdec',0),('dimtxt',h*.84),('dimasz',.88),('dimgap',.55),('dimexo',.7),('dimexe',1.21),('dimscale',self.ratio),('dimtad',1)]:
                    setattr(style.dxf,at0,u)
            e=self.m.add_linear_dim(base=xy(x0),p1=xy(pt(a,edge)),p2=xy(pt(b,edge)),angle=90 if vertical else 0,dimstyle=name,text=text or '<>',dxfattribs={'layer':k});e.render()
        p=pt((a+b)/2,at+(1 if not vertical else -1)*2.45/self.sc)
        u,v=self.loc(p);t=text or str(round((b-a)*1000))
        self.p.label(u-.87 if vertical else u,v-1 if not vertical else v,t,h,c,'m','c',90 if vertical else 0,maxw=max(5,(b-a)*self.sc-.28))
    def chain(self,seq,at,vert,edge):
        for a,b in zip(seq,seq[1:]):self.dim(a,b,at,vert,edge)
    def shape(self,p,k,th=.24,c=None,fill=None,dash=False):
        if p.is_empty:return
        if p.geom_type=='Polygon':self.L(list(p.exterior.coords)[:-1],k,th,c,dash,True,fill)
        elif p.geom_type in ('LineString','LinearRing'):self.L(list(p.coords),k,th,c,dash)
        elif hasattr(p,'geoms'):
            for q in p.geoms:self.shape(q,k,th,c,fill,dash)

    def plan(self,labels='',tint=False,gray=False,extent=None,roomtext=False,swing=False,codeheight=2.98):
        self.focus=ext=box(*extent)if extent else self.ext
        if tint:
            for k,g in ROOMS.items():
                a=g.intersection(ext)
                if not a.is_empty:self.shape(a,'R-ZONE',.045,WHITE,
                    {'A':'#F9F0E6','B':'#E1F0EA','P':'#EDECEC','K':'#EDEBF1','H':'#FAF4E8','W':'#F0F2EF','R':'#F0F2EF','F':'#F0F2EF'}.get(k,'#FAFAF7'))
            self.shape(box(12.94,0,15,4.9).intersection(ext),'R-ZONE',.05,WHITE,'#EDEBF1')
            self.shape(box(0,3.02,3.52,4.34).intersection(ext),'R-ZONE',.05,WHITE,'#EDEBF1')
        for w in walls:
            z=outline(w,w['t']).intersection(ext)
            if z.area>1.e-6:
                c='#7E9396'if gray else INK
                self.shape(z,'A-WALL',.15,c,c)
                if self.m is not None:
                    ha=self.m.add_hatch(color=8,dxfattribs={'layer':'A-WALL'})
                    ha.paths.add_polyline_path([xy(p)for p in list(z.exterior.coords)[:-1]],is_closed=True)
        pins=[]
        if labels=='all':labels=set(gaps)
        elif isinstance(labels,str):labels=set(labels.split())
        for k,v in gaps.items():
            if not ext.contains(Point(cm(k))):continue
            edge=LineString([v['a'],v['b']]).intersection(ext)
            if edge.length<.001:continue
            p=cm(k);a,b=edge.coords[0],edge.coords[-1];u=normalize(tuple(r-q for r,q in zip(b,a)));n=(u[1],-u[0])
            l={'g':'A-DOOR','s':'A-WORK','e':'R-OUT','w':'A-GLAZ'}[v['kind']]
            c=col(l)if not gray else MUTED
            if v['kind']=='w':
                for i in (-.033,.033):self.L([shift(a,n,i),shift(b,n,i)],l,.3,c)
                for i in (a,b):self.L([shift(i,n,-.06),shift(i,n,.06)],l,.35,c)
            else:
                self.L([a,b],l,.27,c,dash=v['kind']!='e')
                for q in (a,b):self.L([shift(q,n,-.099),shift(q,n,.099)],l,.4,c)
            if v['kind']=='e'and swing:
                # graphic hold zones, not a door certification or stated clear width
                outward=(-1,0)if close(p[0],0)else ((1,0)if close(p[0],15)else(0,-1))
                hinge=(k in ('D1','D4','D6'))
                corner=b if hinge else a;d=v['w']-.058
                closed=(-u[0],-u[1])if hinge else u
                end=shift(corner,outward,d)
                self.L([corner,end],'R-OUT',.47)
                pts=[shift(shift(corner,outward,d*sin(i*pi/40)),closed,d*cos(i*pi/40))for i in range(21)]
                self.L(pts,'R-OUT',.18,dash=True)
            if k in labels:
                pins.append((k,p,l))
        if roomtext:
            for k,xx in LABC.items():
                if not ext.contains(Point(xx)):continue
                self.T(xx[0],xx[1]+.115,k+'   '+NAMES[k],3.97,'A-NOTE',maxw=29 if k in 'PF'else 53)
                self.T(xx[0],xx[1]-.166,'%.2f m²'%ROOMS[k].area,2.85,'A-PART','m')
        for k,p,l in pins:self.T(*p,k,codeheight,l,pad=WHITE)
    def fitout(self,labels='',foot=False,ids=None,exclude='',extent=None,faint=False):
        ext=box(*extent) if extent else self.focus or self.ext
        drops=set(exclude.split())
        if type(labels)==str:labels=set(labels.split())
        if isinstance(ids,str):ids=set(ids.split())
        group=[]
        for k,z in geom.items():
            if ids!=None and k not in ids:continue
            if k in drops or k in ('V','N','L','M','U')or k.startswith(('LP-','DR-')):continue
            isChair=k.startswith(('T1','T2','ST-'))
            area=(mesh(z)if foot else Polygon(z['footprint']).buffer(0))
            if k.startswith('J')or isChair:area=Polygon(z['footprint']).buffer(0)
            if area.is_empty or area.area<.002 and k not in labels:continue
            p=area.intersection(ext)
            if p.area<.0001:continue
            layer='S-BED'if isChair else 'S-EQUIP'if k.startswith('J')else 'S-PROP'
            group.append((k,p,layer,area.area))
        group.sort(key=lambda p:-p[-1])
        for k,p,l,_ in group:
            pc=col(l)
            fill=({'S-BED':'#D2E4DD','S-EQUIP':'#F4DCD3','S-PROP':'#EEE8DD'}[l])
            self.shape(p,l,.24 if not faint else .197,ASH if faint else pc,WOOL if faint else fill)
        for k,p,l,_ in group:
            if k not in labels:continue
            x,y=p.centroid.x,p.centroid.y
            self.T(x,y,k,2.76,l,pad=WHITE)
    def spaces(self,spec,h=3.6,back=WHITE):
        for pts,name in spec:
            self.T(*pts,name,h,'A-NOTE',pad=back)
    def seats(self,zones='XABC',labels=False,occupied=None):
        for k,ss in seats.items():
            if k not in zones:continue
            for j,pt in enumerate(ss):
                if occupied and not((k,j+1) in occupied):continue
                a=0 if k!='C'else -pi/2
                c=MOSS if j!=6 else DUSK
                def place(x,y):
                    v,w=rotate(x,y,a);return pt[0]+v,pt[1]+w
                self.L([place(*p)for p in rectangle(-.227,-.243,.454,.448)],'S-BED',.31,c,close=True,fill=PALE if j!=6 else '#E5DFF1')
                self.L([place(-.19,-.201),place(.19,-.201)],'S-BED',.63,c)
                self.L([place(-.096,.124),place(0,.170),place(.096,.124)],'S-BED',.27,c)
                if labels:self.T(*pt,k+str(j+1),2.812,'S-BED',c=c)
    def leader(self,k,target,orig=None,label=None,align='l',h=3.18,layer='A-NOTE'):
        if orig==None:orig=geom[k]['anchor'][:2] if k in geom else cm(k)
        txt=label or k+'  '+(geom[k]['title'] if k in geom else gaps[k]['label'])
        o=1 if align=='l'else -1
        self.dot(orig,.9/self.sc,layer,.2,fill=col(layer))
        self.L([orig,(target[0]-o*6.4/self.sc,target[1]),target],layer,.17)
        self.T(target[0]+o*1.8/self.sc,target[1],txt,h,layer,align=align,pad=WHITE)
    def stage(self,at,who=None,keys=None,lab=True,r=.22):
        for name,pos in positions(at).items():
            if who and name not in who:continue
            if keys and name not in keys:continue
            if not self.focus.contains(Point(pos)):continue
            layer='P-WEST'if name in ('P1','P2','P3')else'P-EAST' if name.startswith('P')else 'P-CAST'
            self.dot(pos,r,layer,.34,fill=WHITE)
            if lab:self.T(*pos,name,2.82,layer)
LABC={'H':(2.11,1.83),'X':(8.022,1.51),'A':(2.065,7.363),'B':(13.034,7.642),'E':(7.289,6.936),'C':(11.643,2.0),'P':(7.939,4.176),'K':(7.663,9.205),'W':(3.037,5.074),'R':(11.888,5.723),'F':(5.097,1.722)}
def loadtracks():
    r=json.loads((D['02']/'走位/轨迹.json').read_text())
    data={}
    for k,q in r['paths'].items():
        v=PathMark(k,(0,0));v.log=q;data[k]=v
    return data
pathdb=loadtracks()
def positions(t):
    return {k:tuple(map(float,q.pos(t)))for k,q in pathdb.items()}
def sheetcheck(root):
    audit=[]
    for path in sorted(root.glob('*.dxf')):
        d=ezdxf.readfile(path);a=d.audit()
        assert not a.errors,(path.name,len(a.errors))
        stat=dict(sheet=path.name,mm=d.units,layers=len(d.layers),entities=len(d.modelspace()),dimensions=len(d.modelspace().query('DIMENSION')),repairs=len(a.fixes),bytes=path.stat().st_size)
        assert d.units==4 and stat['entities']>1,stat
        audit.append(stat)
    return audit
if __name__=='__main__':
    p=Page(TEMP/'sample.pdf','test',*A2)
    a=Plot(p,TEMP,'A01','围合与分区','Base plan')
    a.plan('all',True,roomtext=True)
    a.chain([0,4.32,5.88,10.32,15],-.583,False,-.17)
    a.dim(0,15,-1.056,False,-.74);a.dim(0,10,-.699,True,-.127)
    a.board([('01   主题占地',['本图横轴向东，纵轴向北。以西南角墙芯交点为原点。对照总装第 0 帧使用。','工作廊仅演出方使用。字符 D 不构成安全出口认定。'])])
    a.save();p.done()
