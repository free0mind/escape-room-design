"""Set the standalone player's manuscript. Read the nine sections from Markdown."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import re
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'output/十二号站_玩家视角完整剧情.md'
target=src.parent/'pdf'/(src.stem+'.pdf')
target.parent.mkdir(exist_ok=True,parents=True)
W,H=A4
L=51
R=W-L
width=R-L
for alias,path,idx in [('body','Supplemental/Songti.ttc',6),('head','Supplemental/Songti.ttc',1),
                       ('black','STHeiti Medium.ttc',1),('mono','Menlo.ttc',0),('number','Menlo.ttc',1)]:
    fm.registerFont(TTFont(alias,'/System/Library/Fonts/'+path,subfontIndex=idx))
ink='#172725'
petrol='#103d3d'
muted='#506d67'
rule='#c2cec4'
rust='#ac452c'
sea='#196a69'
paper='#fcfbf6'
badstart=set('，。！？；：”’、）》】」』…—％～,.?!:;)]')
badend=set('“‘（《【「『')
def lines(paragraph,sz,indent):
    # Keep a line from opening with a closing quote, a comma, a stop or half a word.
    tokens=re.findall(r'\d{4} 年 \d{1,2} 月 \d{1,2} 日|[0-9A-Za-z]+|……|.',paragraph)
    inc=[fm.stringWidth(c,'body',sz)for c in tokens]
    k=0;rows=[]
    while k<len(tokens):
        avail=width-(indent if not rows else 0)
        j=k
        used=0
        while j<len(tokens)and used+inc[j]<=avail+.03:
            used+=inc[j]
            j+=1
        while k<j<len(tokens)and(tokens[j][0]in badstart or tokens[j-1][-1]in badend):j-=1
        # Keep a few extra characters with the end of the paragraph.
        if 0<len(tokens)-j<5:
            j-=5-(len(tokens)-j)
            while j>k and (tokens[j][0]in badstart or tokens[j-1][-1]in badend):j-=1
        assert j>k
        rows.append(''.join(tokens[k:j]))
        k=j
    assert ''.join(rows)==paragraph
    return rows
def seconds(x):
    a,b=map(int,x.split(':'))
    return a*60+b
def pages():
    raw=src.read_text().strip().split('\n\n')
    assert raw.pop(0)=='# 十二号站'
    pages=[]
    for line in raw:
        if line.startswith('## '):
            m=re.fullmatch(r'## (\d\d:\d\d) - (\d\d:\d\d)　(.+)',line)
            a,b,t=m.groups();pages.append((a,b,t,[]))
        else:
            assert '\n'not in line
            pages[-1][3].append(line)
    assert len(pages)==9 and pages[2][:2]==pages[3][:2]==('23:00','35:30')
    for take in [2,3]:
        end=0
        for j,(a,b,t,q)in enumerate(pages):
            if j in (2,3)and take!=j:continue
            assert end==seconds(a)
            end=seconds(b)
        assert end==4200
    return pages
def plan(pars,sz):
    return [lines(p,sz,sz*2)for p in pars]
def typeset():
    parts=pages()
    fsize=12.6
    body_start=H-149
    bottom=69
    c=canvas.Canvas(str(target),pagesize=A4,pageCompression=1,invariant=1)
    c.setTitle('十二号站 · 玩家视角完整剧情')
    c.setAuthor('十二号站')
    c.setSubject('咸海东岸，2000 年 4 月 18 日')
    c.setCreator('СТАНЦИЯ 12')
    c.setViewerPreference('DisplayDocTitle','true')
    c.showOutline()
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
    def label(x,y,text,face,size,col,align='l'):
        c.setFont(face,size);c.setFillColor(HexColor(col))
        for ch in text:
            assert fm.getFont(face).face.charToGlyph.get(ord(ch)),(face,text,ch)
        {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,y,text)
    for i,(a,b,t,pars)in enumerate(parts,1):
        accent=sea if i==3 else rust if i==4 else petrol
        c.bookmarkPage('p'+str(i))
        c.addOutlineEntry(a+'   '+t,'p'+str(i))
        rect(0,0,W,H,paper)
        rect(L,H-50,3.8,14,accent if i in [3,4] else rust)
        label(L+13,H-48,'十二号站','black',13,petrol)
        label(L+81,H-47,'СТАНЦИЯ 12','mono',9,muted)
        label(R,H-47,'玩家视角完整剧情','black',9,muted,'r')
        rect(L,H-63,width,.68,rule)
        label(L,H-109,t,'head',25,accent)
        label(R,H-105,a+' - '+b,'number',11,accent if i in [3,4] else rust,'r')
        rows=plan(pars,fsize)
        nn=sum(map(len,rows))
        gaps=len(rows)-1
        lead=min(22.75,(body_start-bottom-4.6*gaps)/(nn-1))
        space=min(6.5,(body_start-bottom-lead*(nn-1))/gaps)
        print(i,t,sum(len(p)for p in pars),nn,round(lead,2),round(space,2),round(body_start-(nn-1)*lead-gaps*space,2))
        assert lead>=18.8
        y=body_start
        for para in rows:
            for j,row in enumerate(para):
                x=L+(fsize*2 if j==0 else 0)
                assert x+fm.stringWidth(row,'body',fsize)<R+.1
                assert y>=bottom-.2
                label(x,y,row,'body',fsize,ink)
                y-=lead
            y-=space
        rect(L,49,width,.57,rule)
        label(L,28,'2000.04.18','mono',8.5,muted)
        label(L+67,27.5,'咸海东岸','black',8.5,muted)
        # A and B travel the same twelve-and-a-half minutes on parallel paths.
        start,stop=L+168,R-108
        def px(v):return start+(stop-start)*v/4200
        y=31
        for aa,bb in [(0,1380),(2130,4200)]:
            rect(px(aa),y,px(bb)-px(aa),.9,rule)
        for off in (-2,2):rect(px(1380),y+off,px(2130)-px(1380),.9,rule)
        for p in (1380,2130):rect(px(p),y-2,.7,4.9,rule)
        y+=2 if i==3 else -2 if i==4 else 0
        rect(px(seconds(a)),y-.6,px(seconds(b))-px(seconds(a)),2.1,accent)
        label(R,28,f'{i:02d} / {len(parts):02d}','number',9,accent,'r')
        c.showPage()
    c.save()
    pdf=PdfReader(target)
    assert len(pdf.pages)==len(pdf.outline)==len(parts)
    norm=lambda a:re.sub(r'\s+','',a)
    for page,(_,_,t,pars) in zip(pdf.pages,parts):
        text=norm(page.extract_text())
        assert norm(t)in text and norm(''.join(pars)) in text,t
if __name__=='__main__':typeset()
