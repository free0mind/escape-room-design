from plan import *
import math,ezdxf,os,json
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf import zoom
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from xml.sax.saxutils import escape
for nm,f,j in [('CN','STHeiti Light.ttc',1),('CB','STHeiti Medium.ttc',1),('M','Menlo.ttc',0),('MB','Menlo.ttc',1)]:
    pdfmetrics.registerFont(TTFont(nm,'/System/Library/Fonts/'+f,subfontIndex=j))
ink='#12292b'; petrol='#146a6b'; rust='#b54024'; white='#ffffff';bg='#f2f2e9';faint='#dee5df';muted='#547071';red='#d64825';sea='#daede7';gold='#bb7d27'
def fontwidth(t,face,size):return pdfmetrics.stringWidth(t,face,size*mm)/mm
def wrap(t,width,font,size):
    out=[];st=''
    for c in t:
        if c=='\n' or fontwidth(st+c,font,size)>width:
            out.append(st);st=''
        if c!='\n':st+=c
    if st:out.append(st)
    return out
def document(path,w=594,h=420,title='十二号站'):
    cv=canvas.Canvas(str(path),pagesize=(w*mm,h*mm),pageCompression=1)
    cv.setTitle(title);cv.setAuthor('ST12 · free0mind');cv.scale(mm,mm)
    return cv
class Paper:
    def __init__(self,c):self.c=c
    def txt(self,x,y,value,f=4,col=ink,font='CN',align='l',angle=0):
        self.c.saveState();self.c.setFont(font,f);self.c.setFillColor(HexColor(col));self.c.translate(x,y);self.c.rotate(angle)
        {'l':self.c.drawString,'r':self.c.drawRightString,'c':self.c.drawCentredString}[align](0,0,str(value));self.c.restoreState()
    def para(self,x,y,value,w=114,f=3.65,lh=6.0,col=ink,font='CN'):
        for t in wrap(value,w,font,f):
            self.txt(x,y,t,f,col,font);y-=lh
        return y
    def box(self,x,y,w,h,c=ink,fill=None,lw=.28):
        a=self.c;a.setLineWidth(lw);a.setStrokeColor(HexColor(c))
        if fill:a.setFillColor(HexColor(fill))
        a.rect(x,y,w,h,stroke=c!=fill,fill=bool(fill))
    def line(self,x,y,u,v,c=ink,lw=.28,dash=None):
        a=self.c;a.setLineWidth(lw);a.setStrokeColor(HexColor(c))
        if dash:a.setDash(dash)
        a.line(x,y,u,v);a.setDash([])
    def circle(self,x,y,r,c=ink,fill=None,lw=.28):
        a=self.c;a.setLineWidth(lw);a.setStrokeColor(HexColor(c))
        if fill:a.setFillColor(HexColor(fill))
        a.circle(x,y,r,stroke=c!=fill,fill=bool(fill))
    def head(self,num,name,eng,scale='1 : 40',dept='ST12    /    ARCHITECTURE',caption='演出设计基准图   ·   未经现场测量、消防及结构审查，禁止直接施工'):
        self.box(10,10,574,400,ink,lw=.48);self.box(10,372,574,38,ink,ink)
        self.txt(20,397,dept,4.0,'#9dd6ca','MB');self.txt(20,381,name,9.1,white,'CB')
        self.txt(436,384,eng,4.2,white,'M','r')
        self.line(448,10,448,410,muted,.4)
        self.txt(458,386,num,12,white,'MB');self.txt(575,386,scale,5,white,'MB','r')
        self.line(10,34,584,34,ink,.45)
        self.txt(19,19,caption,3.85,rust,'CB')
        self.txt(438,19,'STATION 12     /     12.1       ·       A2   594 × 420',3.6,muted,'M','r')
        self.txt(459,19,'十二号站',5,ink,'CB');self.txt(575,19,'CONCEPT  /  MM',3.7,rust,'MB','r')
    def side(self,groups):
        y=351
        for title,ps in groups:
            self.line(459,y+8,573,y+8,petrol,.46)
            self.txt(459,y,title,5.05,petrol,'CB');y-=10
            for p in ps:
                y=self.para(459,y,p);y-=3
            y-=9
        assert y>19,(y,title)
    def next(self):
        self.c.showPage();self.c.scale(mm,mm)
layers={'WALL':(7,ink,.42),'GLAZING':(4,petrol,.32),'DOOR':(3,'#267367',.27),'SET':(8,'#4e6765',.25),'MACHINE':(30,rust,.36),'FX':(6,'#7f495f',.32),'DIMS':(8,'#3d5557',.18),'ID':(7,ink,.24),'ELEC':(40,'#a4661d',.25),'AUDIO':(6,'#80416a',.25),'LIGHT':(5,'#204579',.26),'ROUTE':(140,'#175895',.75),'A_LINE':(4,'#007c73',.79),'B_LINE':(1,rust,.79),'EGRESS':(3,'#167143',.58),'CAST':(2,'#995410',.49),'MECH':(1,rust,.36),'MEDIA':(4,'#008678',.32),'AIR':(5,'#245a94',.33),'SECTION':(7,ink,.32),'POINTS':(6,rust,.26),'CALL':(22,rust,.4)}
def dxfdoc():
    d=ezdxf.new('R2013',setup=True);d.units=4;d.header['$MEASUREMENT']=1
    for lay,(cl,_,lw) in layers.items():d.layers.add('S12_'+lay,color=cl,lineweight=min([13,15,18,20,25,30,35,40,50,60,70,80,100],key=lambda x:abs(x-lw*100)))
    d.styles.new('ST12',dxfattribs={'font':'arial.ttf'})
    return d
class Plot(Paper):
    def __init__(self,c,doc,x=42,y=80,k=25,dx=0,dy=0):
        super().__init__(c);self.doc=doc;self.m=doc.modelspace();self.x=x;self.y=y;self.k=k;self.dx=dx;self.dy=dy
    def to(self,x,y):return self.x+x*self.k,self.y+y*self.k
    def dp(self,x,y):return round(self.dx+x*1000,4),round(self.dy+y*1000,4)
    def att(self,a):return {'layer':'S12_'+a}
    def L(self,x,y,u,v,a='WALL',c=None,lw=None,dash=None):
        self.m.add_line(self.dp(x,y),self.dp(u,v),dxfattribs=self.att(a))
        self.line(*self.to(x,y),*self.to(u,v),c or layers[a][1],lw or layers[a][2],dash)
    def B(self,x,y,w,h,a='SET',fill=None,c=None,lw=None):
        self.m.add_lwpolyline([self.dp(i,j) for i,j in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))],close=True,dxfattribs=self.att(a))
        self.box(*self.to(x,y),w*self.k,h*self.k,c or layers[a][1],fill,lw or layers[a][2])
    def C(self,x,y,r,a='SET',fill=None,c=None):
        self.m.add_circle(self.dp(x,y),1000*r,dxfattribs=self.att(a));self.circle(*self.to(x,y),r*self.k,c or layers[a][1],fill,layers[a][2])
    def T(self,x,y,t,a='ID',h=.136,c=None,code=None,rot=0,align='c',bold=True,back=None):
        self.m.add_text(str(code or t),dxfattribs=dict(self.att(a),height=h*760,rotation=rot,style='ST12')).set_placement(self.dp(x,y),align={'l':TA.MIDDLE_LEFT,'c':TA.MIDDLE_CENTER,'r':TA.MIDDLE_RIGHT}[align])
        xx,yy=self.to(x,y);f=h*self.k;face=('MB' if bold else 'M') if t.isascii() else ('CB' if bold else 'CN')
        if back:
            wd=fontwidth(t,face,f)+1.7
            self.box(xx-wd/2,yy-.65*f,wd,1.25*f,back,back)
        self.txt(xx+(f*.33 if rot else 0),yy-(0 if rot else f*.33),t,f,c or layers[a][1],face,align,rot)
    def path(self,pts,a='ROUTE',interval=0):
        for j,((x,y),(u,v)) in enumerate(zip(pts,pts[1:])):
            self.L(x,y,u,v,a)
            if j==len(pts)-2 or (interval and j%interval==0):
                angle=math.atan2(v-y,u-x)
                for off in [-.5,.5]:self.L(u,v,u-.17*math.cos(angle+off),v-.17*math.sin(angle+off),a)
    def dim(self,a,b,of,vert=False):
        def p(x,y):return (y,x) if vert else (x,y)
        v='DIMS'
        self.L(*p(a,of),*p(b,of),v)
        for t in [a,b]:
            self.L(*p(t,of-.12),*p(t,of+.12),v)
            self.L(*p(t-.054,of-.054),*p(t+.054,of+.054),v,lw=.39)
        self.T(*p((a+b)/2,of+.112),str(round((b-a)*1000)),v,.152,rot=90 if vert else 0)
    def scalebar(self):
        for i in range(5):self.box(33+25*i,46,25,2.8,ink,ink if i%2==0 else white)
        for i in [0,1,2,5]:self.txt(33+i*25,51,str(i)+(' m' if i==5 else ''),3,ink,'M','c')
        self.txt(423,49,'N',4,petrol,'MB','c')
        self.line(423,54,423,66,petrol,.7);self.line(420,58,423,66,petrol,.5);self.line(426,58,423,66,petrol,.5)
        self.txt(185,46,'所有平面同原点    /    西南外角 (0, 0)     + X 东      + Y 北      + Z 向上',3.6,muted)
    def shell(self,mut=False,ids=True):
        for k,(name,x,y,u,v) in rooms.items():
            self.box(*self.to(x,y),(u-x)*self.k,(v-y)*self.k,bg if k!='K' else sea,bg if k!='K' else sea)
        for _,x,y,u,v,th in walls:
            hor=abs(y-v)<.001
            self.B(x if hor else x-th/2,y-th/2 if hor else y,(u-x) or th,(v-y) or th,'WALL',muted if mut else ink)
        for k,(x,y,w,_) in windows.items():
            self.B(x-w/2,y-.065,w,.13,'GLAZING',white)
            self.L(x-w/2,y,x+w/2,y,'GLAZING')
            if ids:self.T(x,y+.178*(1 if y<5 else -1),k,'GLAZING',.126)
        for k,(x,y,w,side) in doors.items():
            isout=k[0] in 'EW';hor=side in ['N','S']
            sign=1 if side in 'EN' else -1;gap=w-.104
            def p(i,j):return (x+i,y+j*sign) if hor else (x+j*sign,y+i)
            # plan shows open portals. Interior routes remain unlocked, no sweep assumed.
            for edge in [-1,1]:
                self.L(*p(edge*gap/2,-.114),*p(edge*gap/2,.114),'DOOR',lw=.52)
            if isout:
                # exterior outward swing on same hinge as blender
                hinge=(1 if side in 'NW' else -1)
                self.L(*p(hinge*gap/2,0),*p(hinge*gap/2,gap),'DOOR',lw=.61)
                pts=[p(hinge*(gap/2-gap*math.cos(math.pi*i/36)),gap*math.sin(math.pi*i/36)) for i in range(19)]
                for aa,bb in zip(pts,pts[1:]):self.L(*aa,*bb,'DOOR',lw=.14)
            if ids:self.T(*p(0,.25 if isout else 0),k,'DOOR',.145,back=white)
        self.scalebar()
    def setplan(self,light=False):
        for n,p in props.items():
            if p['z']>0.105 or n.startswith('H'):continue
            x,y,w,h=[p[i] for i in ('x','y','dx','dy')];isfx=n[0] in 'GT'
            a='MACHINE' if isfx else 'SET';c='#8b9f99' if light else layers[a][1]
            self.B(x-w/2,y-h/2,w,h,a,('#e7e9df' if light else '#f4dec9' if isfx else '#d4dcd5'),c)
            if p['kind'] in ('lift','roll'):
                for j in [-1,1]:self.L(x+w*j/6,y-h/2,x+w*j/6,y+h/2,a,c)
                for j in [-1,0,1]:self.B(x+j*w/3-.21,y+(.17 if y>5 else -.33),.42,.16,a,c=c)
            if n=='P18':self.B(x-.923,y-.37,.50,.74,a,c=c)
            if not light:
                if n.startswith('G'):self.T(x-.72 if n!='G6' else x+.77,y+(-.21 if y<5 else .239),n,a,.138)
                else:self.T(x,y,n,a,.126,back=white)
    def save(self,path):
        self.doc.header['$INSBASE']=(0,0,0)
        zoom.extents(self.m,factor=1.08);self.doc.saveas(path)
        verify=ezdxf.readfile(path)
        a=verify.audit()
        assert not a.errors,(path,a.errors)
        print(path.name,len(self.m),'entities')
