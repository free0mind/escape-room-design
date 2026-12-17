"""One new Blender process performs a full native read-back for every entry."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import bpy as b
args=sys.argv[sys.argv.index('--')+1:]
P=D['04']
meta=json.loads((P/'inventory.json').read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check(path,z=None):
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    ns=b.context.scene
    assert len(b.data.scenes)==1 and ns.camera and ns.render.fps==24
    imgs=[im for im in b.data.images if im.source=='FILE'and im.filepath]
    for im in imgs:
        assert im.filepath.startswith('//'),im.filepath
        if z:
            p=Path(b.path.abspath(im.filepath)).resolve()
            assert p.is_relative_to(P) and p.is_file(),p
        else:assert im.packed_file and im.packed_file.size>0
    models=[ob for ob in ns.objects if ob.type=='MESH']
    rigs=[ob for ob in ns.objects if ob.type=='ARMATURE']
    assert models and all(len(o.data.uv_layers)>0 for o in models)
    for rig in rigs:
        assert len(rig.data.bones)>30
        assert all(n in rig.data.bones for n in ['hips','spine','head','fore.L','hand.R','tip2.L','foot.R'])
        assert any(any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)and len(o.vertex_groups)>30 for o in models)
    if z:
        assert z['id']==ns['origin_id']
        assert (1 if z['category']=='演员'else 0)==len(rigs)
        assert sum(len(o.data.vertices)for o in models)==z['verts'],path.name
        root=next(o for o in ns.objects if o.get('asset')==z['id'])
        assert root.location.length<.0001 and abs(root.rotation_euler.z)<.0001,(path,root.location)
        if ns.use_preview_range:
            ns.frame_set(ns.frame_preview_start+103);ns.frame_set(0)
    else:
        assert len(rigs)==5 and len(imgs)>55 and len(models)>300
        assert len(ns.timeline_markers)==9 and all(m.camera for m in ns.timeline_markers)
        for i in range(8):
            ns.frame_set(240*i+111)
            assert ns.camera.name.startswith('CAM-POV %02d'%(i+1)),ns.camera.name
        ns.frame_set(0)
        assert ns.camera.name.startswith('CAM-00')
    return dict(file=str(path.relative_to(P)),sha256=sha(path),meshes=len(models),textures=len(imgs),bones=sum(len(r.data.bones)for r in rigs))
def poster(k,size=512):
    path=P/'预览'/(k+'.jpg')
    if path.exists() and 'force' not in args:return
    ns=b.context.scene;ns.frame_set(0)
    ns.render.filepath=str(path)
    ns.render.resolution_x=size;ns.render.resolution_y=size
    ns.render.image_settings.file_format='JPEG';ns.render.image_settings.quality=93
    ns.cycles.samples=9;ns.cycles.max_bounces=3;ns.cycles.diffuse_bounces=1
    ns.render.threads_mode='FIXED';ns.render.threads=3;ns.cycles.device='CPU'
    ns.cycles.use_denoising=True;ns.render.use_persistent_data=False
    b.ops.render.render(write_still=True)
    assert path.is_file()
if __name__!='__main__':pass
elif args[0]=='test':
    for k in args[1:]:
        if k=="force":continue
        print(check(P/meta[k]['file'],meta[k]),flush=True)
        poster(k)
else:
    report=[]
    for f in sorted(P.glob('十二号站_02_*.blend')):report.append(check(f))
    for k,z in meta.items():
        report.append(check(P/z['file'],z))
        if args[0]=='thumb':poster(k,864 if z['category']=='演员'else 512)
    assert len(report)==len(meta)+2
    savej(TEMP/'native.json',report);print('READ OK',len(report),flush=True)
