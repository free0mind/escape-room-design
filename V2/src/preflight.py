"""Read-only checks on a release or a working tree. The required root is V2.
Each UTF-8 manifest covers files beneath its folder, excluding the manifest
itself. ZIP assembly is a separate pass after all edits have been applied.
"""
from pathlib import Path
import sys,os,json,csv,re,io,hashlib,zipfile,subprocess as sp,unicodedata,collections
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
from functools import lru_cache
from plan import BASE,OUT,TEMP,D
from PIL import Image
from pypdf import PdfReader
from pypdf.errors import PdfReadError
TEMP.mkdir(exist_ok=True,parents=True)
TEAM=BASE/'合作演示'
HD='十二号站_合作伙伴介绍.mp4'
NAME='SHA256SUMS.txt'
args=sys.argv[1:]
strict='strict'in args
listed=lambda d,p:all(not (n.startswith('.')and n!='.agents')and n not in ['__pycache__','node_modules']for n in p.relative_to(d).parts)and p.is_file()and not p.name.endswith(('~','.blend1','.pyc','.zip'))
def files(folder,share=False):
    return sorted(p for p in folder.rglob('*')if listed(folder,p)and not(share and p.name==HD))
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checksums(folder,write=False):
    dst=folder/NAME;allp=files(folder,share=folder==TEAM)
    rows=[sha(f)+'  '+f.relative_to(folder).as_posix()for f in allp if f!=dst]
    signal='\n'.join(rows)+'\n'
    if write:dst.write_text(signal,encoding='utf-8',newline='\n')
    assert signal==dst.read_text()
    print(folder.name,'digests',len(rows),sha(dst)[:16],flush=True)
counter=collections.Counter()
report=[]
def rel(p):return p.relative_to(BASE).as_posix()
def issue(p,why,*detail):
    report.append([rel(p),why,*detail])
    print('ALERT',rel(p),why,*detail,flush=True)
def find(paths):
    ids={}
    for p in paths:
        assert not p.is_symlink()
        size=p.stat().st_size
        if not size:issue(p,'empty')
        if size>=98_000_000 and p.name!=HD:issue(p,'repo size',size)
        if len(rel(p))>168:issue(p,'checkout length')
        s=unicodedata.normalize('NFC',rel(p).casefold())
        if s in ids:issue(p,'case collision')
        if any(c in s for c in '<>:"|?*\\\r\n'):issue(p,'portable name')
        ids[s]=p
        if any(t.rstrip(' .')!=t for t in p.parts[-3:]):issue(p,'terminal space')
        if any(re.fullmatch(r'(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?',t,re.I)for t in s.split('/')):issue(p,'reserved name')
        counter[p.suffix]+=1
    print(len(paths),'files,',sum(q.stat().st_size for q in paths),'bytes',flush=True)
def private(paths):
    # ST12_EXCLUDE is supplied separately at release time. Do not store
    # private host paths or other account identifiers inside the package.
    host=os.fsencode(Path.home())
    excluded=[w.encode().lower()for w in os.environ.get('ST12_EXCLUDE','').split(',') if len(w)>3]
    def check(p,buf,lim=False):
        if not lim:
            if host in buf and host!=b'/':issue(p,'origin host path')
            if b'/Users/'+b'library/'in buf:issue(p,'private path')
            if b'.build/v2/'in buf or b'file:///'in buf:issue(p,'environment path')
        if excluded:
            small=buf.lower()
            if any(s in small for s in excluded):issue(p,'excluded account')
        if re.search(br'(?:ghp_|gho_|ghs_)[A-Za-z0-9]{33,}|github_pat_[A-Za-z0-9_]{35,}|xsec_token=[A-Za-z0-9_-]{12}',buf):issue(p,'credential-like string')
    for p in paths:
        is_src=p.is_relative_to(BASE/'src')
        if p.suffix=='.blend':
            z=sp.Popen(['zstd','-qdc',str(p)],stdout=sp.PIPE)
            with z.stdout as f:
                start=f.read(40);assert start.startswith(b'BLENDER'),p
                last=start
                while buf:=f.read(4<<20):
                    chunk=last[-180:]+buf
                    check(p,chunk);last=chunk[-180:]
                assert b'ENDB'in last,p
            assert z.wait()==0
        elif p.suffix=='.xlsx':
            with zipfile.ZipFile(p)as f:
                assert f.testzip()is None
                for key in f.namelist():check(p,f.read(key))
        elif p.suffix in ['.mp4','.m4a','.wav','.flac','.mid','.jpg','.jpeg','.png','.glb','.pdf','.dxf']:
            with p.open('rb')as f:
                last=b''
                while chunk:=f.read(2<<20):
                    check(p,last+chunk);last=chunk[-180:]
        else:check(p,p.read_bytes(),is_src)
    print('private data scan',len(paths),flush=True)
class Reader(HTMLParser):
    def __init__(self,data):
        super().__init__(convert_charrefs=True);self.destinations=[];self.tags=[]
        self.feed(data);self.close()
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href','poster')and v:self.destinations.append(v)
            if k=='id'and v:self.tags.append(v)
@lru_cache(None)
def html(path):return Reader(path.read_text())
def link(p,raw):
    if raw.startswith(('mailto:','data:')):return
    u=urlsplit(raw)
    if u.scheme or u.netloc:
        if p.suffix in ('.css','.html','.svg'):issue(p,'external resource',u.scheme)
        return
    q=(p.parent/unquote(u.path)).resolve()if u.path else p
    if not q.is_relative_to(BASE.parent):issue(p,'outside project',raw);return
    if not q.exists():
        # Git carries the full-length share encode. The local master is optional
        # only for the first <source> in this one viewer and only if it has
        # an actual alternate source. Text/other links never take this branch.
        if p==TEAM/'index.html' and q==TEAM/HD:
            share=HD[:-4]+'_分享版.mp4'
            if share in html(p).destinations and (TEAM/share).is_file():
                counter['optional HD fallbacks']+=1
                return
        if strict:issue(p,'missing link',raw)
        else:counter['deferred links']+=1
        return
    if p.is_relative_to(OUT)and not q.is_relative_to(OUT):issue(p,'outside offline folder',raw)
    if q.suffix=='.html'and u.fragment and '='not in u.fragment and unquote(u.fragment)not in html(q).tags:issue(p,'missing fragment',raw)
    counter['local links']+=1
def audit_files(paths):
    for p in paths:
        ext=p.suffix
        if ext=='.py':compile(p.read_bytes(),p.name,'exec')
        if p.is_relative_to(BASE/'src') and ext!='.md':continue
        if ext=='.html':
            h=html(p)
            if len(set(h.tags))<len(h.tags):issue(p,'repeated id',[k for k,n in collections.Counter(h.tags).items()if n>1])
            for uri in h.destinations:link(p,uri)
        if ext=='.css':
            for k in re.findall(r'url\(["'+"'"+r']?(.*?)["'+"'"+r']?\)',p.read_text()):link(p,k)
        if ext=='.md':
            for k in re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)',p.read_text()):link(p,k.split(' "')[0])
        if ext=='.json':json.loads(p.read_text(encoding='utf-8-sig'))
        if ext=='.svg':
            root=ET.parse(p)
            for element in root.iter():
                for k,v in element.attrib.items():
                    if k.endswith('href')and v and not v.startswith('#'):link(p,v)
        if ext in ('.jpg','.png'):
            with Image.open(p)as im:
                assert min(im.width,im.height)>0
                im.verify()
            with Image.open(p)as im:
                if im.getexif().get(34853):issue(p,'location metadata')
        if ext=='.csv':
            with p.open(encoding='utf-8-sig',newline='')as f:
                t=list(csv.reader(f))
            assert len(t)>1,p
            if any(len(r)!=len(t[0])for r in t):issue(p,'irregular row',collections.Counter(map(len,t)).most_common(5))
            counter['csv data rows']+=len(t)-1
        if ext=='.pdf':
            a=PdfReader(p)
            assert not a.is_encrypted and len(a.pages)>0
            counter['pdf pages']+=len(a.pages)
            for i,page in enumerate(a.pages):
                assert min(map(float,[page.mediabox.width,page.mediabox.height]))>100,(p,i)
                contents=page.get_contents()
                if contents is None or not contents.get_data().strip():issue(p,'empty page',i+1)
                letters=page.extract_text()
                if any(c in letters for c in '\x00\ufffd'):issue(p,'text extraction',i+1)
                if len(letters.strip())<6:issue(p,'very little text',i+1)
                for annot in page.get('/Annots',[]):
                    act=annot.get_object().get('/A')
                    if act and act.get('/S')in ['/Launch','/JavaScript']:issue(p,'active PDF content')
        if ext=='.xlsx':
            with zipfile.ZipFile(p)as z:
                assert z.testzip()is None
                n=0
                for fn in z.namelist():
                    if fn.endswith(('.xml','.rels')):
                        xml=ET.fromstring(z.read(fn))
                        if fn.startswith('xl/worksheets/sheet')and fn.endswith('.xml'):
                            n+=1
                            assert not any(c.get('t')=='e'for c in xml.iter()if c.tag.endswith('}c'))
                            counter['formulas']+=sum(1 for c in xml.iter()if c.tag.endswith('}f'))
                counter['sheets']=n
                assert n>=7,n
        if ext in ['.srt','.vtt']:
            data=p.read_text(encoding='utf-8-sig')
            marks=re.findall(r'(?m)^(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3})',data)
            if not marks:issue(p,'no caption times')
            for row in marks:assert tuple(map(int,row[:4]))<tuple(map(int,row[4:])),(p,row)
            counter['caption entries']+=len(marks)
    print('documents and links complete',flush=True)
def validatepaths(paths):
    p=OUT/'界面/目录.js';a=json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
    assert len(set(row[0]for row in a))==len(a)
    real=[[s.relative_to(OUT).as_posix(),s.stat().st_size]for s in files(OUT)if s not in (p,OUT/NAME)]
    if a!=real:issue(p,'catalog stale',len(real),len(a))
    if (TEAM/'交付清单.csv').exists():
        with (TEAM/'交付清单.csv').open(encoding='utf-8-sig',newline='')as f:
            rows=list(csv.reader(f))[1:]
        assert [[s,int(n)]for _,s,n in rows]==real
    for k,z in [('01','十二号站_玩家视角完整剧情')]:
        for suffix in ['md','pdf']:
            d=BASE/'output'/(z+'.'+suffix)
            if not d.is_file()and not strict:continue
            assert sha(d)==sha(D[k]/d.name),d.name
    print('catalogued',len(a),flush=True)
if __name__=='__main__':
    # The two manifests are linked from the guide. On a clean export create
    # them before auditing links and inventory, and compare again at the end.
    if 'write'in args:
        for folder in [OUT,TEAM]:checksums(folder,True)
    paths=files(BASE);find(paths)
    if 'private'in args:private(paths)
    if 'docs'in args:audit_files(paths)
    if 'catalog'in args:validatepaths(paths)
    if 'digest'in args:
        for folder in [OUT,TEAM]:checksums(folder)
    print(dict(counter))
    (TEMP/('scan-'+args[0]+'.json'if args else'scan.json')).write_text(json.dumps({'issues':report,'summary':dict(counter)},ensure_ascii=False,indent=1))
    assert not report,len(report)
