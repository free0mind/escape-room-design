"""ST12 | independent asset loader, catalogue and publicity survey.
Run on the factory startup with -- proof, -- cards, -- check, -- cast or -- all.
"""
import bpy as b,math,os,sys,json,time
from pathlib import Path
from mathutils import Vector as V,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BASE,DEPT,BUILD
arguments=sys.argv[sys.argv.index('--')+1:]
arg=arguments[0] if arguments else 'check'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES'
acc=os.environ.get('DEVICE','METAL')
if acc!='CPU':
    c=b.context.preferences.addons['cycles'].preferences
    try:
        c.compute_device_type=acc
        for d in c.get_devices_for_type(acc):d.use=d.type==acc
        s.cycles.device='GPU'
    except (ValueError,TypeError):s.cycles.device='CPU'
s.cycles.samples=int(os.environ.get('SAMPLES',10))
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=3;s.cycles.glossy_bounces=1
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
s.world=b.data.worlds.new('Studio');s.world.use_nodes=True
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.10,.18,.216,1);bg.inputs[1].default_value=.61
def add(name,data,p=(0,0,0)):
    o=b.data.objects.new(name,data);s.collection.objects.link(o);o.location=p;return o
def block(name,p,d,c,rough=.54):
    b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.name=name;o.scale=d
    mat=b.data.materials.new(name+' paint');mat.use_nodes=True
    bs=next(k for k in mat.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough
    o.data.materials.append(mat);return o
ground=block('Slate',(0,0,-.06),(95,95,.12),(.074,.107,.122),.37)
cam=add('Optical bench',b.data.cameras.new('Survey'));cam.data.type='ORTHO';s.camera=cam
cam.data.clip_start=.001;cam.data.clip_end=300
def gaze(o,p,target):
    o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
def soft(name,color):
    data=b.data.lights.new(name,'AREA');data.color=color;data.shape='DISK'
    return add(name,data)
left=soft('Casement',(.79,.92,1))
fill=soft('Fill',(1,.858,.71))
rim=soft('Backlight',(1,.258,.087))
cold=soft('Steel',(.42,.95,1))
def light(o,p,t,flux,w):
    gaze(o,p,t);o.data.energy=flux;o.data.size=w
def render(p,w,h):
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(p);b.ops.render.render(write_still=True)
def dimensions(c):
    vs=[o.matrix_world@V(pt) for o in c.all_objects if o.type in {'MESH','FONT','CURVE'} for pt in o.bound_box]
    mi=V(min(v[i] for v in vs) for i in range(3));ma=V(max(v[i] for v in vs) for i in range(3))
    return mi,ma,vs
out=DEPT['04'];thumb=out/'预览';thumb.mkdir(exist_ok=True)
temp=BUILD/'studio';temp.mkdir(parents=True,exist_ok=True)
items=json.loads((out/'inventory.json').read_text())
collections={};roots={};results={}
for code,it in items.items():
    f=out/it['file'];assert f.exists(),code
    with b.data.libraries.load(str(f),link=False) as (src,dst):
        assert len(src.scenes)==1,(code,src.scenes)
        assert len(src.collections)==1,(code,src.collections)
        assert len(src.cameras)==1 and len(src.lights)==2,(code,src.cameras,src.lights)
        dst.collections=list(src.collections)
    c=dst.collections[0];collections[code]=c
    s.collection.children.link(c)
    count=len(c.all_objects)
    assert count==it['objects'],(code,count)
    root=[o for o in c.all_objects if o.parent is None];assert len(root)==1,(code,root)
    a=root[0];roots[code]=a
    assert a.location.length<.00001,(code,a.location)
    if it['room']=='CAST':
        assert a.type=='ARMATURE' and len(a.data.bones)==16
        attached={o.parent_bone for o in c.all_objects if o.parent_type=='BONE'}
        assert all(k in attached for k in ('spine','head','upperarm.R','upperarm.L','palm.L','foot.L','foot.R'))
    results[code]=dict(count=count,bones=len(a.data.bones) if a.type=='ARMATURE' else 0,root=a.name)
b.context.view_layer.update()
for code,c in collections.items():
    mi,ma,vs=dimensions(c);ext=ma-mi
    assert max(abs(x-y) for x,y in zip(ext,items[code]['size_m']))<.00015,(code,mi,ma)
    results[code]['bbox_m']=[list(map(lambda f:round(f,4),v)) for v in (mi,ma)]
    s.collection.children.unlink(c)
assert len(results)==83
assert abs(results['M1']['bbox_m'][1][2]-2.5)<.001
assert not any(o.type=='FONT' for c in collections.values() for o in c.objects)
assert not any(o.library for c in collections.values() for o in c.objects)
assert all(not m.library for m in b.data.materials)
assert all(not m.library for m in b.data.meshes)
(temp/'checked.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('Verified',len(results),'files and',sum(d['bones'] for d in results.values()),'bones',flush=True)
def card(code):
    dest=(temp if arg=='proof' else thumb)/(code+'.jpg')
    if os.getenv('RESUME') and dest.exists() and dest.stat().st_size>1500:return
    c=collections[code];s.collection.children.link(c);b.context.view_layer.update()
    mi,ma,vs=dimensions(c);size=ma-mi;cnt=(mi+ma)/2;span=max(size)
    cast=items[code]['room']=='CAST'
    elev=.20 if cast else .46 if size.z>.51*span else .86
    camvec=V((.448,-1,elev));gaze(cam,cnt+camvec*span*3,cnt)
    b.context.view_layer.update();rot=cam.matrix_world.to_quaternion().inverted()
    mm=0
    for pt in vs:
        q=rot@(pt-cnt);mm=max(mm,abs(q.x),abs(q.y))
    cam.data.ortho_scale=mm*2.22
    ground.location.z=mi.z-.06
    def lights(o,vec,flux,w):light(o,cnt+V(vec)*span,cnt,flux*span**2,w*span)
    lights(left,(-.78,-1.41,1.42),88,1.30)
    lights(fill,(1.18,-.70,.62),29,.97)
    lights(rim,(-.64,.63,.81),29,.51)
    lights(cold,(.61,.79,1.18),75,.92)
    w=int(os.getenv('CARD_W',('1200' if cast else '720'))) if arg!='proof' else 460
    render(dest,w,w)
    s.collection.children.unlink(c)
if arg in ('all','cards','proof'):
    for code in (arguments[1:] or (['M1','L','F','P13','G6','H2','T2A'] if arg=='proof' else items.keys())):card(code)
if arg in ('all','cast','proof'):
    labels=['P','V','F','L0','L','M2','M1']
    for code,x,yaw in zip(labels,(-3.35,-2.38,-1.34,-.407,.81,2.13,3.38),(14,9,7,-6,-21,-15,-19)):
        s.collection.children.link(collections[code])
        roots[code].location.x=x;roots[code].rotation_euler.z=math.radians(yaw)
    ground.location.z=-.06
    ground.scale.y=199
    wall=block('Cycloscreen',(0,2.71,2.25),(30,.1,6),(.026,.056,.062),.84)
    for i in range(16):
        block('Measure',(0,2.64,i*.25),(19,.022,.012 if not i%2 else .004),(.141,.177,.170) if i!=10 else (.63,.127,.037))
        for x in [-4.15,4.15]:block('Mark',(x,2.62,i*.25),(.13,.026,.018),(.52,.64,.59))
    light(left,(-2.52,-3.12,5.52),(0,0,1.04),502,4.)
    light(fill,(3.9,-2.9,2.42),(1,0,.90),148,2.1)
    light(rim,(1.78,1.6,3.49),(1,0,.93),399,1.98)
    light(cold,(-2.89,1.7,3.44),(-1,0,1.21),568,1.95)
    gaze(cam,(0,-98,3.95),(0,0,1.22));cam.data.ortho_scale=8.40
    ww=1056 if arg=='proof' else 2880
    render(temp/'cast.jpg',ww,ww*9//16)
    if arg!='proof':
        for n in ('M1','L','P','F','V','L0','M2'):
            for code in labels:collections[code].hide_render=code!=n
            p=roots[n].location.copy()
            target=p+V((0,-.056,items[n]['size_m'][2]*.58))
            gaze(cam,p+V((7.23,-25.26,3.31)),target);cam.data.ortho_scale=items[n]['size_m'][2]*1.21
            light(left,p+V((-1,-2.6,3.37)),target,102,1.8)
            light(rim,p+V((1.32,.9,2.46)),target,140,1.05)
            light(fill,p+V((2,-1,1.8)),target,28,1.49)
            light(cold,p+V((-1.39,.73,2.86)),target,150,1.33)
            render(temp/(n+'hero.jpg'),1280,1440)
print('STUDIO END',flush=True)
