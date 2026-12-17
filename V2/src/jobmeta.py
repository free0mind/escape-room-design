"""Keep rendering workstation metadata out of distributable stills.
Drop Blender job comments from JPEG headers only. Entropy-coded samples,
color profiles, quantizers and tables are byte-for-byte preserved.
"""
from plan import D,OUT,BASE,TEMP
from pathlib import Path
import os,sys,io,hashlib,base64,json,collections
from PIL import Image
def jpg(src):
    if b'Blender:' not in src[:16384]:return src
    assert src[:2]==b'\xff\xd8'
    head=bytearray(src[:2]);at=2
    while src[at:at+2]not in (b'\xff\xda',b'\xff\xd9'):
        assert src[at]==255
        kind=src[at+1]
        n=int.from_bytes(src[at+2:at+4],'big')
        stop=at+2+n;assert n>=2
        if kind!=0xfe or not src[at+4:stop].startswith(b'Blender:'):head.extend(src[at:stop])
        at=stop
    out=bytes(head)+src[at:]
    assert b'Blender:File:'not in out[:16384]
    with Image.open(io.BytesIO(src))as prev,Image.open(io.BytesIO(out))as ready:
        assert (prev.mode,prev.size)==(ready.mode,ready.size)
        assert prev.tobytes()==ready.tobytes()
    return out
def pixels(folder):
    n=0
    for p in sorted(folder.rglob('*.jpg')):
        if '.build'in p.parts:continue
        a=p.read_bytes();clean=jpg(a)
        if clean!=a:
            archive=TEMP/'job-stamps'/p.relative_to(BASE);archive.parent.mkdir(parents=True,exist_ok=True)
            if not archive.is_file():archive.write_bytes(a)
            p.write_bytes(clean);n+=1
    print('Headers stripped, pixel fingerprints identical',n,flush=True)
def docs(apply=False,reprints=None):
    """When provided, reprints maps exact, clean JPEG digests to re-rendered
    JPEGs of identical dimensions. All text, page geometry and links stay put."""
    if reprints is None:reprints={}
    from pypdf import PdfReader,PdfWriter
    count=0;seen=[]
    for p in sorted(OUT.rglob('*.pdf')):
        pdf=PdfReader(p)
        found=[]
        for j in pdf.xref.get(0,{}):
            if j==0:continue
            o=pdf.get_object(j)
            if not isinstance(o,dict)or o.get('/Subtype')!='/Image':continue
            if '/DCTDecode'not in str(o.get('/Filter')):continue
            data=o.get_data()
            count+=1
            new=jpg(data)
            if reprints:
                new=reprints.get(hashlib.sha256(new).digest(),new)
                im=Image.open(io.BytesIO(new))
                assert im.size==(o['/Width'],o['/Height'])
            assert os.fsencode(Path.home())not in new and b'.build/v2/'not in new
            if new!=data:found.append((j,data,new))
        if not found:continue
        seen.append((p.name,len(found)))
        if not apply:continue
        # The JPEG stream is a terminal DCTDecode stream. Re-wrap only the
        # header-cleaned bytes in the pre-existing ASCII85 filter, if present.
        for j,old,new in found:
            obj=pdf.get_object(j)
            if '/ASCII85Decode'in str(obj['/Filter']):
                obj._data=base64.a85encode(new,adobe=False)+b'~>'
            else:
                assert str(obj['/Filter'])=='/DCTDecode'
                obj._data=new
            obj.decoded_self=None
            assert obj.get_data()==new
        back=TEMP/'job-stamps'/p.relative_to(BASE);back.parent.mkdir(parents=True,exist_ok=True)
        if not back.exists():back.write_bytes(p.read_bytes())
        out=TEMP/'job-stamps'/'polished.pdf';writer=PdfWriter(clone_from=pdf)
        writer.write(out)
        cmp=PdfReader(out)
        assert len(pdf.pages)==len(cmp.pages)and len(pdf.outline)==len(cmp.outline)
        for x,y in zip(pdf.pages,cmp.pages):
            assert x.get_contents().get_data()==y.get_contents().get_data()
            assert x.extract_text()==y.extract_text()
            assert len(x.get('/Annots',[]))==len(y.get('/Annots',[]))
        assert {hashlib.sha256(a[2]).digest()for a in found}.issubset({hashlib.sha256(t.get_data()).digest()for k in cmp.xref[0]if k>0 for t in [cmp.get_object(k)]if isinstance(t,dict)and t.get('/Subtype')=='/Image'and '/DCTDecode'in str(t.get('/Filter'))})
        out.replace(p)
    print('PDF JPEG samples',count,'change',seen,flush=True)
    return seen
if __name__=='__main__':
    args=sys.argv[1:]
    if 'apply'in args:
        pixels(OUT);docs(True)
    assert not docs(False)
