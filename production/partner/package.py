"""Minimal offline meeting bundle. Write only selected assets, without local metadata."""
from reelplan import *
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0,str(ROOT/'production'))
from handoff import produce, screening_files
BUNDLE=DEST/'十二号站_离线放映包.zip'
def entries(p):
    text=p.read_text(encoding='utf-8-sig')
    cues=[]
    for i,s in enumerate(re.split(r'\n\n+',text.strip()),1):
        nr,span,body=s.split('\n',2)
        assert int(nr)==i and body
        def pos(q):
            h,m,s,ms=map(int,re.split('[:,]',q))
            return h*3600000+m*60000+s*1000+ms
        a,b=[pos(n)for n in span.split(' --> ')]
        assert 0<=a<b<=360000 and (not cues or cues[-1][1]<=a)
        cues.append((a,b,body))
    return cues
def manuscript():
    subs=DEST/'字幕'/(NAME+'.srt')
    a=entries(subs)
    b=entries(FILM.with_suffix('.srt'))
    assert len(a)==93 and len(b)==42
    assert [(s+24000,t+24000,c)for s,t,c in b]==[u for u in a if 24000<=u[0]<204000]
    with (DEST/'演示索引.csv').open('r',encoding='utf-8-sig') as h:
        rows=list(csv.DictReader(h))
    assert len(rows)==19 and sum(int(q['时长秒'])for q in rows)==360
    assert all(q['开始']==mm(u[0]) and q['内容']==u[1] and q['观看重点']==u[2] for q,u in zip(rows,CHAPTERS))
    print('93 text cues, 42 original captions and 19 chapter anchors verified.')
    return subs
def pack():
    sub=manuscript()
    group = list(screening_files())
    assert SEND in group and sub in group
    txt=(DEST/'index.html').read_text()
    assert SEND.name in txt and '封面.jpg' in txt and '@ROWS@' not in txt and txt.count('data-start=')==19
    with TemporaryDirectory(dir=WORK/'media') as folder:
        tmp = Path(folder) / BUNDLE.name
        produce(tmp, '十二号站_合作放映', ((p, p.relative_to(DEST)) for p in group),
                timestamp=(2026,12,16,0,0,0))
        tmp.replace(BUNDLE)
if __name__=='__main__':pack()
