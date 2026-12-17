"""Twelve editorial tracks through the illuminated empty house. The lens moves in
the actual scenery and foreground props occlude it. The fan guards stay still."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
import cinema as ci
from complete import decorate
from plates import intact
from cues import CUTS
P=D['04']
file=P/'空场摄影_02.blend'
source=json.loads((P/'inventory.json').read_text())
out=TEMP/'render'/'tracks'
# room, title, camera endpoints, aim endpoints, lens, aperture, focus offsets
travels=[
 ('H','风沙嵌进木窗',(3.945,.53,1.169),(2.769,1.001,1.624),(1.318,2.981,1.378),(2.301,3.479,1.668),22,22,3.8,0,0),
 ('F','风斗的叶轮',(5.344,2.619,1.53),(4.798,1.694,1.162),(5.162,.316,1.283),(5.005,.254,1.195),26,32,3.2,.04,-.04),
 ('X','返程仍是这里',(7.886,.602,1.117),(6.827,1.227,1.537),(7.532,3.204,1.514),(8.431,3.238,1.678),21,22,4.2,0,-.06),
 ('E','回风窗之前',(8.993,5.739,1.468),(7.914,6.633,1.318),(7.622,7.749,1.426),(7.507,8.843,1.616),20.6,23,3.1,0,-.1),
 ('E','还在走的带子',(6.435,6.157,1.363),(6.011,5.967,1.17),(6.163,5.447,.91),(5.845,5.44,.907),45,46,5.6,-.041,-.014),
 ('E','藏在头顶的记号',(5.681,5.844,1.008),(5.539,5.738,.983),(5.602,5.318,.981),(5.573,5.289,.918),62,61,6.4,-.02,-.009),
 ('W','西折廊',(4.709,4.123,1.492),(3.03,5.356,1.262),(2.38,5.487,1.37),(.84,5.31,1.46),18.9,22,3.4,0,.32),
 ('A','洗印室',(2.912,6.49,1.216),(1.998,6.38,1.536),(2.409,8.81,1.415),(2.157,9.049,1.36),19,22,3.4,.25,.09),
 ('A','松脱的胶片',(1.055,7.914,1.115),(1.899,8.313,1.631),(1.676,9.45,1.181),(1.608,9.315,1.463),33,42,3.53,0,.013),
 ('R','东岔廊',(9.911,4.18,1.476),(10.752,4.967,1.48),(11.04,5.905,1.361),(12.258,6.13,1.677),17.64,21,4.5,-.57,-.12),
 ('B','留在枕套上的印',(14.183,6.961,1.58),(12.434,7.628,1.27),(12.362,8.814,1.286),(12.136,9.037,.917),18,25,3.2,-.18,-.074),
 ('C','空下来的照片',(11.304,1.966,1.236),(11.408,3.741,1.309),(13.804,2.659,1.191),(14.15,2.291,1.091),21,25.5,3.4,0,.1)
]
def rotor(k):
    items=b.data.collections[source[k]['collection']].all_objects
    body=next(o for o in items if o.type=='MESH')
    # Keep UV loops and material slots intact. Original loose shells have no welded edges.
    if k!='A02':
        rules=[('叶片',(0,-.105,.003),lambda c,m:m=='mint',.53 if k=='F02'else .22)]
    else:
        def wheel(j):
            return lambda c,m:m in ('silver','steel','nickel','brass','black')and c.x*j>0 and c.z>.403 and c.y<-.2
        rules=[('供片',(-.239,-.259,.628),wheel(-1),.411),('收片',(.239,-.259,.628),wheel(1),.411)]
    for name,origin,f,speed in rules:
        ob=body.copy();ob.data=body.data.copy()
        ob.name=k+' / '+name
        body.users_collection[0].objects.link(ob)
        nm=[m.name[4:]for m in ob.data.materials]
        start=len(body.data.polygons)
        def isolate(o,neg):
            bm=bmesh.new();bm.from_mesh(o.data)
            remove=[g for g in bm.faces if bool(f(g.calc_center_median(),nm[g.material_index]))==neg]
            bmesh.ops.delete(bm,geom=remove,context='FACES')
            bm.to_mesh(o.data);bm.free()
        isolate(ob,False);isolate(body,True)
        assert len(ob.data.polygons)>100 and len(body.data.polygons)+len(ob.data.polygons)==start
        ob.data.transform(M.Translation(-V(origin)))
        ob.location+=V(origin)
        ob.rotation_mode='XYZ'
        for t in (1,1440):turn(ob,t,(0,-speed*tau*(t-1)/24,0))
        for q in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action,'fcurves')else ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for pt in q.keyframe_points:pt.interpolation='LINEAR'
        print('Rotor',ob.name,len(ob.data.polygons),flush=True)
def build():
    s.frame_set(0);b.context.view_layer.update()
    s.timeline_markers.clear();b.context.preferences.filepaths.save_version=0
    for ob in list(s.objects):
        if ob.animation_data:ob.animation_data_clear()
        if ob.data and getattr(ob.data,'animation_data',None):ob.data.animation_data_clear()
    ci.dim('B')
    for g in b.data.collections:
        if not g.name.startswith(('95 ','96 ','00 总览')):continue
        sort=g.name.startswith('00 ')
        for ob in g.all_objects:
            if ob.type in ('MESH','LIGHT'):ob.hide_render=sort;ob.hide_viewport=sort
    # Empty-set photography specifically excludes all off-duty characters.
    for k in 'VNLMU':
        coll=b.data.collections[source[k]['collection']]
        for ob in list(coll.all_objects):b.data.objects.remove(ob,do_unlink=True)
    for ob in list(s.objects):
        if ob.type=='CAMERA':b.data.objects.remove(ob,do_unlink=True)
    decorate(b,s)
    for k in ['F02','W09','R03','X05','K01','A02']:rotor(k)
    s.frame_start=1;s.frame_end=120*len(travels);s.render.fps=24
    s.name='12 个空场镜头';s.render.filepath='//renders/travel_'
    s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
    # Physically small motion along the optical axis, little or no zoom.
    for i,(code,title,e0,e1,t0,t1,l0,l1,stop,d0,d1)in enumerate(travels):
        mark='%02d · '%(i+1)+code+'  '+title
        eye=cam('室内 '+mark,e0,t0,l0);eye.rotation_mode='QUATERNION'
        if i==0:s.camera=eye
        mk=s.timeline_markers.new(mark,frame=120*i+1);mk.camera=eye
        eye.data.dof.use_dof=True;eye.data.dof.aperture_fstop=stop;eye.data.dof.aperture_blades=7
        last=None
        for fr in [*range(0,118,3),119]:
            j=120*i+fr+1
            p=fr/119;t=.69*p+.31*p*p*(3-2*p)
            a=V(t0).lerp(V(t1),t);x=V(e0).lerp(V(e1),t)
            x.z+=.026*sin(pi*t)if l0<30 else .004*sin(pi*t)
            put(eye,j,x)
            q=(a-x).to_track_quat('-Z','Y')
            if last and last.dot(q)<0:q.negate()
            key(eye,j,'rotation_quaternion',q);last=q.copy()
            key(eye.data,j,'lens',l0*(1-t)+l1*t)
            key(eye.data.dof,j,'focus_distance',(a-x).length+d0*(1-t)+d1*t)
    s.frame_set(1);s.cycles.samples=16;s.cycles.max_bounces=4
    tx=b.data.texts.get('00 打开阅读.txt')
    if tx:tx.clear();tx.write('十二号站   /   空场摄影     12 个五秒运镜，时间标记自动切换。风机、卷盘和镜头均可编辑。\n\n'+'\n'.join('%04d–%04d    %s    %s'%(1+120*i,120*(i+1),v[0],v[1])for i,v in enumerate(travels)))
    for screen in b.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera;ar.spaces.active.region_3d.view_perspective='CAMERA'
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    b.ops.wm.save_as_mainfile(filepath=str(file),relative_remap=False,compress=True)
    print('WINGS',file.stat().st_size,flush=True)
def render(args):
    test='proof'in args
    w=720 if test else 1920
    s.render.resolution_x=w;s.render.resolution_y=w*9//16;s.render.resolution_percentage=100
    s.cycles.use_denoising=True;s.cycles.use_animated_seed=False;s.cycles.seed=757
    s.render.use_persistent_data=True;s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=2;s.cycles.sample_clamp_indirect=5.5
    gpu(4 if test else 10)
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
    ids=[int(v)for v in args if v.isdigit()]or list(range(1,13))
    dest=TEMP/'travelproof'if test else out
    dest.mkdir(exist_ok=True,parents=True)
    for num in ids:
        start=(num-1)*120+1
        for j in ([0,119]if test else range(120)):
            f=start+j;path=dest/('%04d.jpg'%f)
            if not test and intact(path):continue
            t=time.time();s.frame_set(f);assert ('%02d · '%num)in s.camera.name
            s.render.filepath=str(dest/'tmp.jpg')
            b.ops.render.render(write_still=True)
            Path(s.render.filepath).replace(path)
            print('SET',num,f,round(time.time()-t,3),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if 'build'in a:build()
    if 'proof'in a or 'render'in a:render(a)
