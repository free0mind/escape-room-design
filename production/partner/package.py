"""Minimal offline meeting bundle. Write only selected assets, without local metadata."""
from reelplan import *
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
import hashlib,shutil,unicodedata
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
    group=[DEST/'index.html',DEST/'封面.jpg',SEND,DEST/'演示索引.csv',sub]
    txt=(DEST/'index.html').read_text()
    assert SEND.name in txt and '封面.jpg' in txt and '@ROWS@' not in txt and txt.count('data-start=')==19
    for p in group:assert p.is_file()and not p.is_symlink()
    tmp=WORK/'media/package.zip'
    with ZipFile(tmp,'w') as bundle:
        for p in group:
            arc=unicodedata.normalize('NFC','十二号站_合作放映/'+str(p.relative_to(DEST)))
            q=ZipInfo(arc,date_time=(2026,12,16,0,0,0))
            q.compress_type=ZIP_STORED if p.suffix in ('.mp4','.jpg')else ZIP_DEFLATED
            q.external_attr=0o100644<<16
            with p.open('rb')as f,bundle.open(q,'w')as out:shutil.copyfileobj(f,out,1048576)
    with ZipFile(tmp)as z:
        assert z.testzip()is None
        assert len(z.namelist())==5
        for p,a in zip(group,z.namelist()):
            with z.open(a)as f,p.open('rb')as r:
                assert hashlib.file_digest(f,'sha256').digest()==hashlib.file_digest(r,'sha256').digest()
    tmp.replace(BUNDLE)
    print(BUNDLE.name,BUNDLE.stat().st_size,'bytes')
if __name__=='__main__':pack()
