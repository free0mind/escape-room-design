"""Final in-world paperwork, linked to the 6 corresponding native assets and
the web texture library. Keep the original shoot files for colour matching.
 -P V2/src/finishcards.py -- native       create staging copies & thumbnails
 python V2/src/finishcards.py prepare      create the staged WebGL bank
 python V2/src/finishcards.py publish      verify and copy only this set
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import hashlib,shutil,os
P=D['04']
PAR=TEMP/'cards'
edits={'H17':('sign06','P19.jpg'),'A20':('sign03','P20.jpg'),'H19':('page1','P07.jpg'),
       'A15':('page2','P04.jpg'),'B06':('page1','P01.jpg'),'B07':('photo','1990.png')}
def hashfile(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def native():
    import bpy as b
    import native,portable
    source=P/'贴图'
    p=PAR/'04'
    for z in ('道具','预览'):(p/z).mkdir(parents=True,exist_ok=True)
    shutil.copytree(source,p/'贴图',dirs_exist_ok=True)
    inv=json.loads((P/'inventory.json').read_text())
    b.context.preferences.filepaths.save_version=0
    for key,(old,now)in edits.items():
        item=inv[key];dest=p/item['file']
        native.P=P;native.check(P/item['file'],item)
        sc=b.context.scene
        oldfile=('family.png' if old=='photo'else old+'.jpg')
        candidates=[im for im in b.data.images if Path(im.filepath).name in (oldfile,now)]
        assert len(candidates)==1,(key,[im.filepath for im in b.data.images])
        im=candidates[0]
        if Path(im.filepath).name!=now:
            im.filepath_raw='//../贴图/'+now
            im.name=now
            im.reload()
        assert im.size[0]>120 and im.size[1]>120
        b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
        portable.pack(dest)
        native.P=p;native.check(dest,item)
        assert any(x.filepath.endswith('/'+now) for x in b.data.images)
        if 'force' not in native.args:native.args.append('force')
        native.poster(key)
        inv[key]['bytes']=dest.stat().st_size
    savej(p/'inventory.json',inv)
def update(h,b):
    """Attribute 13 indexes a shared material for the WebGL mesh. Clone
    when another prop (e.g. the photo on the desk) still uses the original."""
    import numpy as np
    byname={u['name']:idx for idx,u in enumerate(h['materials'])}
    for k,(orig,photo)in edits.items():
        name='finish.'+Path(photo).stem
        if name in byname:continue
        j=byname[orig];i=len(h['materials']);assert i<255
        if photo not in h['tex']:h['tex'].append(photo)
        h['materials'].append(dict(h['materials'][j],name=name,tex=h['tex'].index(photo),i=i,rough=.59))
        vert=np.frombuffer(b,dtype=np.uint8,count=h['nv']*16).reshape(-1,16)
        face=np.frombuffer(b,dtype='<u4',offset=16*h['nv'])
        ids=np.unique(np.concatenate([face[a:a+n] for tag,_,_,a,n,_,_ in h['parts'] if tag==k]))
        assert j in vert[ids,13]
        selected=ids[vert[ids,13]==j]
        vert[selected,13]=i
        print('PRINT',k,orig,photo,len(selected))
def prepare():
    import webdata,base64,gzip
    def read(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
    d=PAR/'04/交互';d.mkdir(exist_ok=True,parents=True)
    h=read(P/'交互/geometry.js')
    t=read(P/'交互/surfaces.js')
    b=bytearray(gzip.decompress(base64.b64decode(h.pop('assetPayload'))))
    before=bytes(b)
    update(h,b)
    for name in h['tex'][len(t):]:
        t.append(webdata.udata(P/'贴图'/name))
    for i in range(16):
        if i!=13:assert b[i::16]==before[i::16]
    assert b[16*h['nv']:]==before[16*h['nv']:]
    assert len(t)==len(h['tex'])
    h['assetPayload']=webdata.pack(b)
    webdata.asjs(d/'geometry.js','StationGeo',h)
    webdata.asjs(d/'surfaces.js','StationTex',t)
    print('materials',len(h['materials']),'textures',len(t))
def publish():
    from jobmeta import jpg
    import subprocess,base64,gzip,re
    root=PAR/'04'
    inv=json.loads((root/'inventory.json').read_text())
    paths=[Path(x) for x in ['inventory.json','交互/geometry.js','交互/surfaces.js']]
    for k,(source,name)in edits.items():
        ob=Path(inv[k]['file']);p=root/ob
        buf=subprocess.check_output(['zstd','-qdc',str(p)])
        assert buf.startswith(b'BLENDER')and name.encode()in buf
        assert os.fsencode(Path.home())not in buf and b'.build/'not in buf
        assert p.stat().st_size==inv[k]['bytes']
        pr=Path('预览')/(k+'.jpg');f=root/pr
        f.write_bytes(jpg(f.read_bytes()))
        paths.extend((ob,pr))
    for p in paths:assert (root/p).is_file()and (P/p).is_file()
    for p in paths:
        if hashfile(root/p)==hashfile(P/p):continue
        back=PAR/'original'/p
        if not back.is_file():
            back.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(P/p,back)
        shutil.copyfile(root/p,P/p)
    print('Finished',len(paths))
if __name__=='__main__':
    if 'native'in sys.argv:native()
    if 'prepare'in sys.argv:prepare()
    if 'publish'in sys.argv:publish()
