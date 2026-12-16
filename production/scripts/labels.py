"""Outline the few short labels used on the rehearsal model.
Only the text actually shown in the stage model is converted to curves. No font file is distributed.
"""
from plan import DEPT,BUILD
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from pathlib import Path
import json,math,os
from itertools import groupby
d=json.loads((DEPT['03']/'走位点列.json').read_text())
def layout():
    words={}
    for a,title in [('title','十二号站'),('minor','全场走位排演'),('caution','动线示意　/　演出分秒'),('line1','警察'),('line2','姐姐'),('line3','父亲'),('line4','莉达'),('line5','异变者'),('line6','跟尾'),('line7','学生 A'),('line8','学生 B'),('handoff','交接')]:
        words[a]=title
    for k in range(4,8):
        words['people'+str(k)]=str(k)+' 人场'
    for k in range(10):words['clock'+str(k)]=str(k)
    for key in [*d['doors'],*d['windows'],'M1','M2','L','LA','P','V','F','TA','TB','ST.12','00','70','K','N','W','E','A','B','G1','G2','G3','G4','G5','G6','FIX','A1','A2','A3','B1','B2','B3','B4',':','T1','T2','1m']:words[key]=key
    for k in range(5,70,5):words['tick'+str(k)]=str(k).zfill(2)
    for k,rm in d['rooms'].items():words['zone'+k]=k+'  '+rm[0]
    for n,rows in groupby(d['cues'],lambda c:c[0]):
        rr=list(rows)
        words['q'+str(n)]='  /  '.join((q[3]+'  ' if len(rr)>1 else '')+q[4]for q in rr)
        words['id'+str(n)]=rr[0][2][:5]
    for t,a,b,u in d['passes']:words['hand'+str(t)]=u
    return words
class Outlines(BasePen):
    def __init__(self,g):
        super().__init__(g);self.curves=[];self.p=[]
    def put(self,p):
        self.p.append([int(round(v))for v in p])
    def _moveTo(self,p):
        self.p=[];self.put(p)
    def _lineTo(self,p):
        self.put(p)
    def _qCurveToOne(self,u,b):
        a=self._getCurrentPoint();samples=5 if math.dist(a,b)>190 else 3
        for i in range(1,samples+1):
            x=i/samples;y=1-x
            self.put(tuple(y*y*c+2*x*y*d+x*x*e for c,d,e in zip(a,u,b)))
    def _curveToOne(self,u,v,b):
        a=self._getCurrentPoint()
        for i in range(1,6):
            x=i/5;y=1-x
            self.put(tuple(y**3*c+3*x*y*y*d+3*y*x*x*e+x**3*f for c,d,e,f in zip(a,u,v,b)))
    def _closePath(self):
        if len(self.p)>1 and self.p[-1]==self.p[0]:self.p.pop()
        if len(self.p)>=3:self.curves.append(self.p)
        self.p=[]
    def _endPath(self):self._closePath()
def generate():
    fntdir=Path(os.environ.get('FONTBASE','/System/Library/Fonts'))
    cn=TTFont(fntdir/'STHeiti Medium.ttc',fontNumber=1)
    ascii_face=TTFont(fntdir/'Menlo.ttc',fontNumber=1)
    def word(t):
        out=[];x=0
        for ch in t:
            f=ascii_face if ord(ch)<128 else cn
            scale=f['head'].unitsPerEm
            cmap=f.getBestCmap()
            glyph=f.getGlyphSet();name=cmap[ord(ch)]
            pen=Outlines(glyph);glyph[name].draw(pen)
            for c in pen.curves:
                out.append([[round(x+u*1000/scale),round(v*1000/scale)]for u,v in c])
            x+=glyph[name].width*1000/scale
        return out
    paths={k:[v,word(v)] for k,v in layout().items()}
    (BUILD/'labels.json').write_text(json.dumps(paths,ensure_ascii=False,separators=(',',':')))
    print('Labels',len(paths))
if __name__=='__main__':generate()
