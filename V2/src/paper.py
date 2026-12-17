"""Common print house. Outer coordinates in millimetres, SW origin.
The PDF set uses embedded licensed system fonts on the authoring machine."""
from plan import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from xml.sax.saxutils import escape
import re
FONT={
 'c':('STHeiti Light.ttc',1),'b':('STHeiti Medium.ttc',1),'t':('Supplemental/Songti.ttc',1),
 's':('Supplemental/Songti.ttc',6),'m':('Menlo.ttc',0),'n':('Menlo.ttc',1),
 'e':('Supplemental/Georgia.ttf',0),'g':('Supplemental/Georgia Bold.ttf',0)}
for f,(fn,idx)in FONT.items():
    fm.registerFont(TTFont('II'+f,'/System/Library/Fonts/'+fn,subfontIndex=idx))
INK='#142F33';MUTED='#456268';STEEL='#266C78';ASH='#9DAEAA';CLAY='#B83E27';YELLOW='#C3872E'
WOOL='#EAEEE9';RICE='#F6F6EE';WHITE='#FFFFFF';PALE='#DAECE6';GOLD='#FAE8C1';MOSS='#32695F'
RUST='#91371D';DUSK='#635B7C';SNOW='#F1F3EE';AQUA='#68B7B1';PAPER='#F9F8F3'
def width(t,f,h):return fm.stringWidth(str(t),'II'+f,h)
def split(t,w,h,f='c'):
    if not t:return []
    z=[]
    for x in str(t).split('\n'):
        if not x:z.append('');continue
        line=''
        for word in re.findall(r'[a-zA-Z0-9_./:+%×°\-]+|.',x):
            if word.isspace() and not line:continue
            if width(line+word,f,h)>w and line:
                if word in '，。？！、：”）】》〉次'and len(line)>1:
                    z.append(line[:-1]);line=line[-1]
                elif line[-1] in '（【《“「':
                    z.append(line[:-1]);line=line[-1]
                else:z.append(line.rstrip());line=''
            if not word.isspace()or line:line+=word
        if line:z.append(line.rstrip())
    return z
class Page:
    def __init__(self,path,name,w=210,h=297):
        self.path=Path(path)
        self.w=w;self.h=h;self.n=1
        self.path.parent.mkdir(exist_ok=True,parents=True)
        self.c=c=canvas.Canvas(str(self.path),pagesize=(w*mm,h*mm),pageCompression=1,invariant=1)
        c.setSubject('十二号站  ·  第二版   /   '+name);c.setTitle(name);c.setAuthor('free0mind · ST12')
        c.setCreator('ST12 / 02');self.init();self.entries=[]
    def init(self):
        self.c.scale(mm,mm);self.c.setLineCap(1);self.c.setLineJoin(1)
    def next(self):
        self.c.showPage();self.n+=1;self.init()
    def mark(self,name):
        code='p%03d'%len(self.entries)
        self.entries.append((name,self.n))
        self.c.bookmarkPage(code);self.c.addOutlineEntry(name,code)
    def done(self):
        if len(self.c._code)==3 and self.c._code[-2:]==['1 J','1 j']:self.c._code.clear()
        self.c.save();print('PDF',self.path.name,self.n-1,self.path.stat().st_size)
    def label(self,x,y,t,h=3.3,col=INK,f='c',align='l',angle=0,maxw=0,warn=True):
        v=str(t)
        if not v:return 0
        if f in 'mnge' and re.search(r'[\u3400-\u9fff]',v):f='b' if f=='n'else'c'
        w=width(v,f,h);ratio=min(1,maxw/w)if maxw and w else 1
        if warn and ratio<.76:print('DENSE',self.path.name,self.n,repr(v[:26]),round(ratio,2))
        self.c.saveState();self.c.translate(x,y);self.c.rotate(angle)
        self.c.setFont('II'+f,h);self.c.setFillColor(HexColor(col));self.c.scale(ratio,1)
        self.c.drawString({'c':-.5,'l':0,'r':-1}[align]*w,0,v)
        self.c.restoreState()
        return w*ratio
    def para(self,x,y,t,w=110,h=3.44,line=6,col=INK,f='c',align='l'):
        for q in split(t,w,h,f):
            self.label(x,y,q,h,col,f,align,maxw=w);y-=line
        return y
    def pathline(self,pts,col=INK,th=.264,fill=None,close=False,dash=None):
        a=self.c;a.saveState();a.setLineWidth(th)
        if dash:a.setDash(dash)
        if col:a.setStrokeColor(HexColor(col))
        if fill:a.setFillColor(HexColor(fill))
        p=a.beginPath();p.moveTo(*pts[0])
        for q in pts[1:]:p.lineTo(*q)
        if close:p.close()
        a.drawPath(p,stroke=bool(col and th),fill=bool(fill));a.restoreState()
    def line(self,x,y,u,v,col=INK,th=.24,dash=None):
        self.pathline([(x,y),(u,v)],col,th,dash=dash)
    def box(self,x,y,w,h,fill=INK,col=None,th=.25,r=0):
        if isinstance(fill,bool):fill=INK if fill else None
        a=self.c;a.saveState();a.setLineWidth(th)
        if fill:a.setFillColor(HexColor(fill))
        if col:a.setStrokeColor(HexColor(col))
        a.roundRect(x,y,w,h,r,stroke=bool(col),fill=bool(fill));a.restoreState()
    def circle(self,x,y,r,fill=INK,col=None,th=.26):
        a=self.c;a.saveState();a.setLineWidth(th)
        if fill:a.setFillColor(HexColor(fill))
        if col:a.setStrokeColor(HexColor(col))
        a.circle(x,y,r,fill=bool(fill),stroke=bool(col));a.restoreState()
    def image(self,path,x,y,w,h,fit='cover',pin=(.5,.5)):
        src=ImageReader(str(path));W,H=src.getSize()
        rw,rh=w/W,h/H;t=min(rw,rh)if fit=='contain'else max(rw,rh)
        self.c.saveState();p=self.c.beginPath();p.rect(x,y,w,h);self.c.clipPath(p,stroke=0)
        self.c.drawImage(src,x+(w-W*t)*pin[0],y+(h-H*t)*pin[1],W*t,H*t,mask='auto');self.c.restoreState()
    def link(self,x,y,w,h,url):
        self.c.linkURL(url,(x,y,x+w,y+h),relative=1,thickness=0)
    def table(self,x,y,cols,headers,rows,h=3.22,dy=5.03,pad=2.2,mono=(),headcol=INK,low=14):
        def drawrow(row,head,alt,y):
            seq=[]
            for j,(c,v)in enumerate(zip(cols,row)):
                f='b'if head else ('m'if j in mono and str(v).isascii()else 'c')
                seq.append((f,split(v,c-2*pad,h,f)))
            total=max([len(t)for _,t in seq]+[1])*dy+2*pad
            if y-total<low:raise ValueError(('table overflow',self.path,self.n,row,y,total,low))
            self.box(x,y-total,sum(cols),total,headcol if head else (SNOW if alt else WHITE))
            if not head:self.line(x,y-total,x+sum(cols),y-total,ASH,.12)
            x0=x
            for j,((f,t),c)in enumerate(zip(seq,cols)):
                for i,v in enumerate(t):self.label(x0+pad,y-pad-h-i*dy,v,h,WHITE if head else (STEEL if j in mono else INK),f,maxw=c-2*pad)
                if j:self.line(x0,y-total+1,x0,y-1,MUTED if head else '#D7DEDA',.135)
                x0+=c
            return y-total
        y=drawrow(headers,True,False,y)
        for j,row in enumerate(rows):y=drawrow(row,False,j%2,y)
        return y
def idstrip(p,suffix,xx=13,y=13):
    p.label(xx,y,'12',6,CLAY,'n')
    p.label(xx+11,y+.37,'十二号站    /    02',3.48,INK,'b')
    p.label(p.w-xx,y+.55,suffix,2.96,MUTED,'m','r')
def mini(p,title,code,eng,caption='联合排演草案    /    不可用于施工、接线或载人运行'):
    p.mark(title)
    p.box(0,p.h-2,p.w,2,CLAY)
    p.label(14,p.h-13.1,eng.upper(),3.12,MUTED,'m')
    p.label(14,p.h-26.4,title,7.77,INK,'t',maxw=p.w-57)
    p.label(p.w-14,p.h-25.7,code,5.34,CLAY,'n','r')
    p.line(14,p.h-32.3,p.w-14,p.h-32.3,INK,.37)
    p.line(14,18.63,p.w-14,18.63,ASH,.22)
    p.label(14,11,'十二号站    /    02',3.41,INK,'b');p.label(51,11,caption,2.824,MUTED)
    p.label(p.w-14,10.57,'%03d'%p.n,3.4,CLAY,'n','r')
    return p.h-41
