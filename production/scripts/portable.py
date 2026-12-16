"""Prepare portable copies of ST12 Blender files in .build/port.
Only fixed-width filename buffers in this project's generated Zstandard-compressed
files are changed. Never write arbitrary .blend input. Test by loading in a
separate Blender process before allowing install. All originals are preserved.
"""
from pathlib import Path
import os,re,sys,json,shutil,hashlib,subprocess as sub
from plan import OUT,BASE,BUILD,DEPT
folder=BUILD/'port'
pack=DEPT['04']/'prints'
def digest(b):return hashlib.sha256(b).hexdigest()
def compress(b):
    return sub.check_output(['zstd','-q','-c','-5'],input=b)
def uncompress(p):
    return sub.check_output(['zstd','-q','-dc',str(p)])
def adjust(p,v):
    home=os.fsencode(Path.home());root=os.fsencode(BASE)
    assert v.startswith(b'BLENDER') and b'ENDB' in v[-100:]
    original=len(v)
    if home+b'\0' in v:
        # Factory file browser default folder. Change only its absolute C string.
        v=v.replace(home+b'\0',b'//'.ljust(len(home)+1,b'\0'))
    for i in [1,2,3,4]:
        f='stock-%d.png'%i
        tail=b'.build/'+f.encode()
        src=root+b'/'+tail;short=b'//../../'+tail
        dest=('//'+os.path.relpath(pack/f,p.parent)).encode()
        for a in (src,short):
            while a+b'\0' in v:
                offset=v.index(a+b'\0')
                rem=v[offset+len(a)+1:offset+len(src)]
                # Some relative paths retain the trailing part of the previous path after NUL.
                if a==short and rem and rem==src[-len(rem):]:width=len(src)
                else:width=len(a)
                assert len(dest)<=width
                v=v[:offset]+dest.ljust(width,b'\0')+v[offset+width:]
    assert len(v)==original and root not in v and home not in v and b'/.build/stock-' not in v,(p,original,len(v))
    return v
def prepare(studio=False):
    folder.mkdir(exist_ok=True)
    pack.mkdir(exist_ok=True)
    for i in range(1,5):shutil.copyfile(BUILD/f'stock-{i}.png',pack/f'stock-{i}.png')
    index={}
    previewroot=BUILD/'studio-files'
    paths=list((DEPT['04']).rglob('*.blend'))+list((DEPT['05']).glob('*.blend'))
    extra={'ST12_低照度预演.blend','ST12_走位排演.blend','ST12_回风替影.blend','ST12_竖版预告.blend'}
    assert len([p for p in paths if p.name not in extra])==87,len(paths)
    if 'extra' in sys.argv:paths=[p for p in paths if p.name in extra]
    for p in paths:
        source=(previewroot/p.relative_to(OUT)) if studio else p
        if studio and p.parent in (DEPT['04'],DEPT['05']):continue
        assert source.is_file(),source
        raw=uncompress(source)
        x=adjust(p,raw)
        if raw==x and not studio:continue
        rel=str(p.relative_to(OUT));q=folder/rel
        q.parent.mkdir(exist_ok=True,parents=True)
        q.write_bytes(compress(x))
        assert uncompress(q)==x
        index[rel]=[digest(p.read_bytes()),digest(q.read_bytes())]
    if studio:assert len(index)==83
    (folder/'candidates.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
    print('Portable candidates',len(index))
def install():
    index=json.loads((folder/'candidates.json').read_text())
    assert index==json.loads((folder/'loaded.json').read_text())
    for rel,(o,c) in index.items():
        p,q=OUT/rel,folder/rel
        assert p.resolve().is_relative_to(OUT) and q.resolve().is_relative_to(folder) and p.suffix=='.blend'
        assert digest(p.read_bytes())==o and digest(q.read_bytes())==c
    for rel,(o,c) in index.items():
        p,q=OUT/rel,folder/rel
        archive=BUILD/'orig'/o[:12]/rel
        archive.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,archive)
        tmp=BUILD/'portable-new.blend'
        shutil.copy2(q,tmp);os.replace(tmp,p)
    print('Replaced after native readback',len(index))
if __name__=='__main__':
    if 'install' in sys.argv:install()
    else:prepare('studio' in sys.argv)

