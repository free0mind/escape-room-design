"""Make an editable studio .blend per prop and performer.
Run after portable install. All study cameras and lights remain outside the asset collection.
This builds copies and never overwrites the existing asset files.
"""
import bpy as b,math,os,sys,json
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
D=DEPT['04']; dest=BUILD/'studio-files'/D.name
items=json.loads((D/'inventory.json').read_text())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def aim(o,p,t):
    o.location=p;o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
def link(token,data):
    o=b.data.objects.new(token,data);s.collection.objects.link(o);return o
for code,it in items.items():
    if args and code not in args:continue
    p=D/it['file']
    b.ops.wm.read_factory_settings(use_empty=True)
    assert b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)=={'FINISHED'}
    s=b.context.scene
    s.name=code+'  ·  '+it['name']
    assert len(s.collection.children)==1
    c=s.collection.children[0]
    assert len(c.all_objects)==it['objects']
    for o in list(s.collection.objects):
        assert o.type in ('CAMERA','LIGHT')
        b.data.objects.remove(o,do_unlink=True)
    b.data.orphans_purge(do_recursive=True)
    for im in b.data.images:
        if im.source!='FILE':continue
        assert im.packed_file and (D/'prints'/im.name).exists()
        assert im.filepath=='//../prints/'+im.name,im.filepath
    root=[o for o in c.all_objects if not o.parent]
    assert len(root)==1
    root=root[0]
    s.render.engine='CYCLES';s.cycles.device='CPU'
    s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=3
    s.render.resolution_percentage=100;s.render.resolution_x=s.render.resolution_y=1280
    s.render.image_settings.file_format='PNG';s.render.filepath='//renders/'+code+'_'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s.world=b.data.worlds.new('Studio');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.10,.18,.216,1);bg.inputs[1].default_value=.38
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    s.frame_set(1);b.context.view_layer.update()
    vs=[o.matrix_world@V(pt) for o in c.all_objects if o.type in {'MESH','CURVE'} for pt in o.bound_box]
    mi,ma=[V(fn(v[i] for v in vs) for i in range(3)) for fn in [min,max]]
    span=max(ma-mi);cnt=(mi+ma)/2;cast=it['room']=='CAST'
    elev=.20 if cast else .46 if ma.z-mi.z>.51*span else .86
    cam=link('Review · '+code,b.data.cameras.new('Single object'));s.camera=cam
    cam.data.type='ORTHO';cam.data.clip_start=.001;cam.data.clip_end=250
    aim(cam,cnt+V((.448,-1,elev))*span*3,cnt)
    b.context.view_layer.update()
    inv=cam.matrix_world.to_quaternion().inverted()
    r=max(max(abs(p.x),abs(p.y)) for p in (inv@(v-cnt) for v in vs))
    cam.data.ortho_scale=r*2.27
    for name,col,pos,e,w in [('Key',(.88,.95,1),(-.61,-1.33,1.27),128,1.50),('Edge',(1,.633,.33),(1.22,.31,.75),82,.93)]:
        lamp=b.data.lights.new(name,'AREA');lamp.shape='DISK';lamp.energy=e*span**2
        lamp.size=w*span;lamp.color=col
        l=link('Studio · '+name,lamp);aim(l,cnt+V(pos)*span,cnt)
    # Camera and two area lights only. Absolutely no extra meshes when isolating the asset.
    b.context.view_layer.objects.active=root;root.select_set(True)
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.overlay.show_overlays=False
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            v.region_3d.view_location=cnt;v.region_3d.view_distance=span*2
            v.region_3d.view_perspective='ORTHO'
            v.clip_start=.001;v.clip_end=250
            v.shading.type='MATERIAL';v.shading.use_scene_lights=True;v.shading.use_scene_world=True
    s['info']='ST12 / '+code+' / '+it['name']+' / 米。追加唯一集合即可装配。独立审图相机与两盏灯留在场景根部。'
    s['assembly_origin_m']=it['origin_m'];s['room']=it['room']
    target=dest/it['file'];target.parent.mkdir(exist_ok=True,parents=True)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('STUDIO',code,span,cam.data.ortho_scale,flush=True)

