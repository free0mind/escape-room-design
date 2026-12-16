"""Orthographic projection of the actual seven panel belt in each direction.
Open the master first. No modifications to the master are saved.
"""
from pathlib import Path
import bpy as b,sys,os
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD
D=BUILD/'rolling';D.mkdir(exist_ok=True)
main=b.context.scene
s=b.data.scenes.new('Projection tests');b.context.window.scene=s
s.render.engine='CYCLES';s.cycles.device='CPU'
s.render.threads_mode='FIXED';s.render.threads=3
s.render.image_settings.file_format='PNG'
s.render.resolution_percentage=100
s.render.resolution_x=1288;s.render.resolution_y=2100
s.render.film_transparent=False
s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=2
s.world=b.data.worlds.new('View slot');s.world.color=(.001,.002,.003)
s.view_settings.view_transform='AgX'
def make(name,data):
    o=b.data.objects.new(name,data);s.collection.objects.link(o);return o
camera=make('Belt proofs',b.data.cameras.new('1:1 orthographic'))
s.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=5.25
for name,sn,f in [('G2',1,241),('G5',-1,961)]:
    cached=D/(name+'.png')
    if os.getenv('RESUME') and cached.is_file() and cached.stat().st_size>4800:continue
    k=main.objects['Moving shaft '+str(sn)]
    assert len(k.children)==7
    s.collection.objects.link(k)
    for obj in k.children_recursive:s.collection.objects.link(obj)
    s.frame_set(f);b.context.view_layer.update()
    assert max(abs(q.location.z-(-1.19+j*.75)) for j,q in enumerate(sorted(k.children,key=lambda q:q.location.z)))<.001
    centre=k.location+V((0,0,1.06))
    camera.location=centre+V((0,-sn*4,0))
    camera.rotation_euler=V((0,sn,0)).to_track_quat('-Z','Y').to_euler()
    lights=[]
    for dx,dy,dz,hue,E in [(-2.7,1.3,.1,(.33,.63,.74),122),(.91,2.4,-1.6,(.94,.39,.16),30),(.21,3,1.1,(.75,.7,.54),75)]:
        o=make('Slit',b.data.lights.new('Slit','AREA'));lights.append(o)
        o.data.shape='RECTANGLE';o.data.size=1.44;o.data.size_y=6.4;o.data.color=hue;o.data.energy=E
        o.location=centre+V((dx,-sn*dy,dz));o.rotation_euler=(centre-o.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(D/(name+'.png'))
    assert 'FINISHED' in b.ops.render.render(write_still=True,scene=s.name)
    for obj in [*k.children_recursive,k,*lights]:s.collection.objects.unlink(obj)
    print('BELT',name,flush=True)

