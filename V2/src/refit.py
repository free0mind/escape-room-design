"""Batch-refit previously exported 02 files in a review directory.
Native work runs only on saved copies; Blender -P refit.py -- make.
Rebuilt characters already apply tailoring at construction in people.cast.
"""
from pathlib import Path
import sys,json,subprocess,shutil,hashlib,csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
P=D['04']
work=TEMP/'fit';kit=work/'native';old=TEMP/'gpu';gr=work/'gpu'
guest='实习生_视线标样.blend';front='十二号站_02_总装.blend'
master='十二号站_制作总工程.blend';dark='十二号站_02_压光预演.blend'
def data(f):return json.loads(f.read_text())
def sha(path):
    with path.open('rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
def modify():
    import bpy as b
    from people import dims
    from tailoring import fit,ROLES,hem
    seen={}
    for ob in b.data.objects:
        if ob.type!='MESH' or ob.data in seen:continue
        a=next((m.object for m in ob.modifiers if m.type=='ARMATURE'),None)
        if not a or a.get('tag')not in tuple(ROLES+'L'):continue
        t=a['tag']
        q=fit(ob,t,dims[t][3])
        if q:assert q['outside_after']==0,(ob.name,q)
        t2=hem(ob,t,dims[t][3],dims[t][7])
        if t2:
            if not q:q={'role':t,'vertices':len(ob.data.vertices)}
            seen[ob.data]=[ob.name,dict(q,**t2)]
    return list(seen.values())

def make():
    import bpy as b
    from portable import pack
    kit.mkdir(exist_ok=True,parents=True)
    shutil.copytree(P/'贴图',kit/'贴图',dirs_exist_ok=True)
    for f in [gr,gr/'players',kit/'演员',kit/'预览'] :f.mkdir(exist_ok=True,parents=True)
    inv=data(P/'inventory.json')
    items=[inv[k]['file']for k in 'VNL']+[guest,front,dark,master]
    if 'all' in sys.argv:
        items+=[p.name for p in sorted(P.glob('*.blend')) if p.name not in items]
    b.context.preferences.filepaths.save_version=0
    checks={}
    for n in items:
        src=P/n;dest=kit/n
        b.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
        before=[(s.name,s.frame_current,s.frame_start,s.frame_end,len(s.objects),len(s.timeline_markers))for s in b.data.scenes]
        stats=modify()
        if not stats:
            assert n not in items[:7],n
            continue
        print('REFIT',n,len(stats),stats[0],flush=True)
        checks[n]=dict(orig=sha(src),edits=stats)
        b.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True)
        pack(dest)
        b.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
        after=[(s.name,s.frame_current,s.frame_start,s.frame_end,len(s.objects),len(s.timeline_markers))for s in b.data.scenes]
        assert before==after,(before,after)
        assert not modify()
        checks[n]['sha']=sha(dest)
        for im in b.data.images:
            if im.source=='FILE' and not im.packed_file and im.filepath:
                q=Path(b.path.abspath(im.filepath))
                assert q.is_file(),(n,im.name,im.filepath)
        if n in [guest,front]:
            import extract as ex
            ex.S=b.context.scene;ex.CHANNELS.clear();ex.MATS.clear();ex.TEX.clear()
            ex.ROOT=gr/'players'if n==guest else gr
            ex.CHAR='G'if n==guest else 'VNLMU'
            if n==guest:ex.export(dict(G=dict(title='实习生视线样人',zone='Z',category='视线检查',anchor=[0,0,0],yaw=0)))
            else:ex.export()
        if n.startswith('演员/'):
            import native
            k=Path(n).stem[0];inv[k]['bytes']=dest.stat().st_size
            native.P=kit
            native.check(dest,inv[k])
            if 'force'not in native.args:native.args.append('force')
            native.poster(k,864)
    savej(kit/'inventory.json',inv)
    savej(work/'fits.json',checks)
    print('staged',len(checks),flush=True)
if __name__=='__main__' and 'make'in sys.argv:make()

def gpu_review():
    """Repeat the exact mesh sampling, preserve baked clocks and rig offsets."""
    import numpy as np
    for a,z,keep in [(old,gr,'VNL'),(old/'players',gr/'players','G')]:
        h=data(a/'header.json');s=data(z/'header.json')
        for k,v in h.items():
            if k not in ('bones','motion'):assert v==s[k],k
        savej(z/'header.json',h)
        m=h['nv']
        x,y=[np.fromfile(p/'gpu.bin',dtype='u1')for p in (a,z)]
        assert len(x)==len(y)==m*16+4*h['ni']
        for key,o in h['objects'].items():
            i,j,k,l=o['range']
            vs=slice(i*16,(i+j)*16);ts=slice(m*16+k*4,m*16+(k+l)*4)
            if key not in tuple(keep):
                assert np.array_equal(x[vs],y[vs])and np.array_equal(x[ts],y[ts]),key
                continue
            p,q=[v[vs].reshape(-1,16)for v in (x,y)]
            def sorted_components(v):
                d=v[:,[6,7,8,9,13]].copy().view('V5').ravel()
                return np.sort(d)
            assert np.array_equal(sorted_components(p),sorted_components(q)),key
            names=h['bones'][key]
            def groups(p):
                r=np.bincount(p[:,14],minlength=len(names))
                return {k:v for k,v in zip(names,r)if k not in ('hips','thigh.L','thigh.R')}
            assert groups(p)==groups(q) and set(p[:,14])==set(q[:,14])
            xyz=[a[:,:6].copy().view('<i2')for a in (p,q)]
            assert all(np.array_equal(f(xyz[0],0),f(xyz[1],0))for f in (np.min,np.max)),key
            print('UNCHANGED',key,'placement, bounds, triangle count, bone set, materials & UVs',flush=True)
    for path in ('poses.f32','bind.json','T1-exchange.json','T2-exchange.json','props-exchange.json'):
        shutil.copyfile(old/path,gr/path)
    for z in (old/'players').glob('*.npz'):shutil.copyfile(z,gr/'players'/z.name)
    meta=data(old/'header.json')
    out=gr/'sky.u8'
    if not out.is_file() or (gr/'ao.f32').stat().st_mtime>out.stat().st_mtime:
        subprocess.run([str(old/'contact'),str(meta['nv']),str(meta['ni']),str(gr/'ao.f32'),str(out)],check=True)
    assert out.read_bytes()[-540000:]==(old/'sky.u8').read_bytes()[-540000:]
def web_review():
    import webdata
    from base64 import b64decode
    import gzip
    webdata.GR=gr;webdata.Y=kit/'交互'
    webdata.models(gr/'players')
    def js(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
    a,z=(js(d/'交互/geometry.js')for d in [P,kit])
    before,after=[gzip.decompress(b64decode(h.pop('assetPayload')))for h in [a,z]]
    assert a==z,[k for k in a if a[k]!=z.get(k)]
    assert sha(P/'交互/surfaces.js')==sha(kit/'交互/surfaces.js')
    import numpy as np
    x,y=[np.frombuffer(v,'u1')for v in (before,after)]
    m=a['nv'];index=16*m
    assert len(x)==len(y)==index+4*a['ni']
    changed=np.where(x!=y)[0]
    # Inspect each material/triangle partition, including desktop attachments.
    for key,part,ch,i,n,prec,clear in a['parts']:
        if key in ('N','V','G','L'):continue
        assert np.array_equal(x[index+4*i:index+4*(i+n)],y[index+4*i:index+4*(i+n)]),key
        ids=np.frombuffer(before,'<u4',count=n,offset=index+4*i)
        assert np.array_equal(x[:index].reshape(-1,16)[ids],y[:index].reshape(-1,16)[ids]),key
    print('OFFLINE VIEW',len(changed),'bytes changed, actor vertices and indices only')
def gltf_review():
    import exchange
    from exchange import create
    exchange.GP=gr
    sub=exchange.DEST=kit/'通用模型';sub.mkdir(exist_ok=True)
    for kind in ('base','cast'):create(kind)
    exchange.readings()
    import checkexchange
    out=[]
    for kind,name in exchange.FILES.items():
        if kind in ('base','cast'):
            checkexchange.GP=gr;checkexchange.DEST=sub
        else:
            checkexchange.GP=old;checkexchange.DEST=P/'通用模型'
        checkexchange.checks(kind,name,out)
    with (sub/'交换回读.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['模型','段落','矩阵或网格数','量项','最大差']);w.writerows(out)
if __name__=='__main__':
    if 'review'in sys.argv:gpu_review();web_review();gltf_review()
    if 'web'in sys.argv:web_review()
    if 'glb'in sys.argv:gltf_review()

def publish():
    """Install a reviewed batch only if the destination still matches the source."""
    from jobmeta import jpg
    fits=data(work/'fits.json')
    assert len(fits)==14 and all(x in fits for x in (guest,front,dark,master))
    roles={}
    for name,u in fits.items():
        assert sha(kit/name)==u['sha'] and sha(P/name)in (u['orig'],u['sha']),name
        for ident,vals in u['edits']:
            key=vals['role']
            if name.startswith('演员/') or name==guest:roles[key]=vals
        assert (kit/name).stat().st_size<98_000_000
    assert set(roles)==set('VNGL')
    assert all(len([v for x,v in fits[master]['edits']if v['role']==k])==7 for k in 'VNL')
    for p in (kit/'预览').glob('*.jpg'):p.write_bytes(jpg(p.read_bytes()))
    changed=[p.relative_to(kit)for p in kit.rglob('*')if p.is_file()and '贴图'not in p.parts and sha(p)!=sha(P/p.relative_to(kit))]
    def install(src,dest,bck):
        if sha(src)==sha(dest):return
        if not bck.exists():
            bck.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(dest,bck)
        tmp=work/(src.name+'.export')
        shutil.copyfile(src,tmp);assert sha(tmp)==sha(src)
        tmp.replace(dest)
    archive=work/'initial'
    for name in ['gpu.bin','sky.u8','ao.f32','players/gpu.bin','players/ao.f32','base-exchange.json','cast-exchange.json']:
        install(gr/name,old/name,archive/'gpu'/name)
    for name in changed:install(kit/name,P/name,archive/'native'/name)
    with (P/'服装复核.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['编号','检查对象','原生顶点数','静态内层修整点','修前越出点','修后越出点','修后最小水平余量mm','左侧下摆随动点','右侧下摆随动点','领口调整点','适用范围'])
        for k,title in [('V','维克托'),('N','阿妮亚'),('L','莉达'),('G','学生视线样人')]:
            v=roles[k]
            w.writerow([k,title,v['vertices'],*[v.get(what,'')for what in ['adjusted','outside_before','outside_after','low_after_mm','hem_left','hem_right','collar']],
                        '自然站姿内层顶点按水平径向检视，动作另查'if k!='L'else '开放式布条随动，非闭合外套'])
    print('INSTALLED',len(changed),'art files and web export sources')
if __name__=='__main__' and 'publish'in sys.argv:publish()

def update_prints():
    """Install the second photography of the affected 7 setups.
    Update exact full-resolution JPEG references in existing PDF page layouts.
    """
    import jobmeta,io
    from PIL import Image
    fresh=work/'updated'
    archive=work/'initial/native'
    views=Path('场景图')
    expected={'02','03','04','05','11','12','16'}
    shots=sorted(fresh.glob('*.jpg'))
    assert len(shots)==14 and {p.name[:2]for p in shots}==expected
    assert data(fresh/'视点.json')==data(P/views/'视点.json')
    before={}
    for src in shots:
        dest=P/views/src.name
        original=archive/views/src.name
        if not original.exists():
            original.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(dest,original)
        payload=jobmeta.jpg(src.read_bytes())
        with Image.open(io.BytesIO(payload))as im:
            assert im.size==Image.open(original).size and im.mode=='RGB'
            im.load()
        before[hashlib.sha256(jobmeta.jpg(original.read_bytes())).digest()]=payload
        dest.write_bytes(payload)
    for code in 'VNL':
        pr=Path('预览')/(code+'.jpg')
        before[hashlib.sha256(jobmeta.jpg((archive/pr).read_bytes())).digest()]=(P/pr).read_bytes()
    jobmeta.docs(True,before)
    for p in (BASE/'output').glob('*玩家视角完整剧情.pdf'):
        if sha(p)!=sha(D['01']/p.name):shutil.copyfile(D['01']/p.name,p)
    import fiction
    fiction.publish()
if __name__=='__main__' and 'prints'in sys.argv:update_prints()
