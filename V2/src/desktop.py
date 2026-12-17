"""Store a working viewport in each small native model, re-centred on the asset.
This second pass preserves local texture references and provides a quiet open.
"""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy as b
from plan import *
from mathutils import Vector
P=D['04'];temp=TEMP/'standalone';temp.mkdir(exist_ok=True)
b.context.preferences.filepaths.save_version=0
which=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
meta={k:v for tag in (which or ['inventory'])for k,v in json.loads((P/(tag+'.json')).read_text()).items()}
for k,z in meta.items():
    file=P/z['file']
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    ns=b.context.scene;ns.frame_set(0)
    cam=ns.camera
    assert cam and ns.get('origin_id')==k
    ob=next(o for o in ns.objects if o.get('asset')==k)
    for o in ns.objects:
        o.select_set(False)
        o.name=re.sub(r'\.\d{3}$','',o.name)
    b.context.view_layer.objects.active=ob
    for screen in b.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active
                sp.overlay.show_overlays=False
                sp.clip_start=.0005;sp.clip_end=200
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
                sp.camera=cam;d=ns['focus_radius_m']
                sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_distance=d*1.62
                sp.region_3d.view_location=cam.location+(cam.rotation_euler.to_quaternion()@Vector((0,0,-d*1.62)))
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4
    dest=temp/z['file'];dest.parent.mkdir(parents=True,exist_ok=True)
    b.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True,copy=True)
print('REWROTE',len(meta),flush=True)
