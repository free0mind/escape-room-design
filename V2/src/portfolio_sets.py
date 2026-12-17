"""ST12 / Model workbook views. Isolated Blender sessions reading the individual
assets. Place a portable floor and four lights. Publish only views, never
change the model or write a Blender preference."""
import math,sys,json,time,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import D,TEMP
import bpy as b
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=D['04']
index={}
for f in ['inventory','手持与替件','片场道具']:index.update(json.loads((P/(f+'.json')).read_text()))
def focus(ob,x):ob.rotation_euler=(V(x)-ob.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,scene,pos,at,col,amt,w,h):
    light=b.data.lights.new('folio '+name,'AREA')
    light.shape='RECTANGLE';light.size=w;light.size_y=h;light.energy=amt;light.color=col
    ob=b.data.objects.new('work light '+name,light);scene.collection.objects.link(ob)
    ob.location=pos;focus(ob,at)
    return ob
def bb(scene):
    dg=b.context.evaluated_depsgraph_get()
    allp=[]
    for obj in scene.objects:
        if obj.type!='MESH':continue
        q=obj.evaluated_get(dg)
        allp.extend([q.matrix_world@vert.co for vert in q.data.vertices])
    lower=V([min(t[j]for t in allp)for j in range(3)])
    upper=V([max(t[j]for t in allp)for j in range(3)])
    return lower,upper,allp
def studio(scene,lo,hi,code,update):
    for ob in scene.objects:
        if ob.type=='LIGHT':ob.hide_render=True
    full=hi-lo;lim=(max(full.x,full.y,full.z));mid=(lo+hi)*.5
    if code in 'VNLMU':mid=V((0,0,(hi.z+lo.z)/2))
    # Unitless swept paper floor, running behind the figure.
    raw=[(-5,0),(-.15,0),(.85,0)]
    for i in range(1,42):
        ang=i/41*math.pi/2
        raw.append((.85+math.sin(ang)*.6,.60-math.cos(ang)*.60))
    raw.extend([(1.45,2.9),(1.45,5.5)])
    verts=[(mid.x+x*lim,mid.y+y*lim,lo.z+z*lim-.001*lim)for y,z in raw for x in (-7.,7.)]
    faces=[(j,j+1,j+3,j+2)for j in range(0,len(verts)-2,2)]
    floor=b.data.meshes.new('table');floor.from_pydata(verts,[],faces);floor.update()
    for pg in floor.polygons:pg.use_smooth=True
    mat=b.data.materials.new('darkroom');mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.024,.043,.046,1);bs.inputs['Roughness'].default_value=.55
    floor.materials.append(mat)
    paper=b.data.objects.new('paper',floor);scene.collection.objects.link(paper)
    def add(n,pos,vec,c,p,w,h):
        return lamp(n,scene,mid+V(pos)*lim,mid+V(vec)*lim,c,p*(lim**2),w*lim,h*lim)
    add('warm',(-.72,-.68,.72),(-.04,-.11,.185),(1,.771,.612),20.7,.55,.41)
    add('ring',(.68,.49,.59),(0,.01,.044),(.53,.827,1),46.6,.114,.729)
    add('blue',(.78,-.55,.055),(0,-.013,.10),(.69,.807,1),6.3,.48,.972)
    add('strip',(-.606,.468,.036),(-.26,.08,.0),(1,.497,.248),7.6,.088,.935)
    # A pale pool on the background is made with a barndoor facing away.
    bar=add('rear',(.09,.671,.540),(-.002,1.45,.0),(.40,.805,.845),8.21,.721,.170)
    bar.data.spread=1.157;bar.visible_camera=False;bar.visible_glossy=False
    scene.render.engine='CYCLES';scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=98
    scene.cycles.use_denoising=True;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.cycles.samples=21 if update else 3;scene.render.use_persistent_data=True
    scene.cycles.sample_clamp_indirect=5.2;scene.cycles.use_adaptive_sampling=False;scene.cycles.seed=232
    scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.08
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.168,.264,.313,1);bg.inputs[1].default_value=.30
    return lim,mid
def shoot(code,pa,update,only):
    middata=index[code]
    b.ops.wm.open_mainfile(filepath=str(P/middata['file']),load_ui=False,use_scripts=False)
    sc=b.context.scene;sc.frame_set(0);sc.render.use_file_extension=True;b.context.view_layer.update()
    lo,hi,pts=bb(sc)
    for img in b.data.images:
        if img.source=='FILE'and img.filepath:assert img.packed_file or Path(b.path.abspath(img.filepath)).exists()
    lim,mid=studio(sc,lo,hi,code,update)
    R=sc.render;cam=sc.camera;cam.data.sensor_fit='AUTO';cam.data.clip_start=lim*.00048;cam.data.clip_end=lim*25
    cam.data.shift_x=cam.data.shift_y=0;cam.data.dof.use_dof=False
    def view(suffix,w,h,aim,pos,size,lens=0,automatic=False):
        if only and suffix not in only:return
        img=pa/f'{code}-{suffix}.jpg';meta=img.with_suffix('.json')
        if 'redo'not in args and img.exists()and meta.exists():return
        ratio=1 if update else .3125
        R.resolution_x=round(w*ratio);R.resolution_y=round(h*ratio)
        cam.data.type='PERSP' if lens else 'ORTHO'
        if lens:cam.data.lens=lens
        else:cam.data.ortho_scale=size
        aim=V(aim);cam.location=aim+V(pos).normalized()*(lens*size/36 if lens else lim*3.87)
        focus(cam,aim);b.context.view_layer.update()
        if automatic:
            assert not lens
            box=cam.matrix_world.inverted()
            coords=[box@p for p in pts]
            ends=[(min(g[j]for g in coords),max(g[j]for g in coords))for j in range(2)]
            z=V([(lo+hi)*.5 for lo,hi in ends]+[0]);cam.location+=cam.matrix_world.to_3x3()@z
            cam.data.ortho_scale=1.131*max((b-a)*max(w,h)/r for(a,b),r in zip(ends,(w,h)))
            b.context.view_layer.update()
        def uv(p):
            u,v,_=world_to_camera_view(sc,cam,p)
            return [round(u,7),round(v,7)]
        bones={}
        for arm in sc.objects:
            if arm.type!='ARMATURE':continue
            for bone in arm.pose.bones:
                a=arm.matrix_world@bone.head;c=arm.matrix_world@bone.tail
                bones[bone.name]=[uv(a),uv(c)]
        packed={'id':code,'view':suffix,'bones':bones,'dimensions':[list(lo),list(hi)],'lens':lens,'matrix':[list(r)for r in cam.matrix_world],'width':R.resolution_x,'height':R.resolution_y}
        R.filepath=str(img);start=time.time()
        b.ops.render.render(write_still=True)
        meta.write_text(json.dumps(packed))
        print('SHEET',img.name,len(bones),list(round(j,5)for j in hi-lo),'%.2f'%(time.time()-start),flush=True)
    if code in 'VNLMU':
        side={'V':.33,'N':-.22,'M':.375,'L':-.23,'U':.29}[code]
        look=.066 if code!='U'else .082
        view('front',976,1616,mid,(side,-1.,look),lim,automatic=True)
        view('side',976,1616,mid,(-.868,-.461,.027),lim,automatic=True)
        (x,y,z),w,q,tilt={
          'V':((-.011,-.042,1.557),.60,-.45,.042),'N':((0,-.05,1.487),.587,.466,.061),
          'M':((.0,-.021,2.152),1.28,-.38,-.32),'L':((-.036,-.073,1.789),.84,.594,-.07),
          'U':((-.031,-.397,1.147),.753,-.680,-.26)}[code]
        view('portrait',1552,1232,(x,y,z),(q,-1.,tilt),w,68)
    else:
        low=hi.z-lo.z<.32*lim
        dc={
          'A02':(-.399,-1.,.285),'E02':(.382,-1.,.455),'C03':(-.596,-1.,.231),
          'Y21':(-.391,-1.,.077),'Y25':(-.361,-.42,.844),'Y22':(.313,-1.,.16),'Y04':(.39,-.667,.802),'Y05':(-.248,-.887,.42),
          'Y19':(-.411,-.899,.188),'Y23':(.442,-.867,.221),'Y28':(-.236,-1.,.229),'Y18':(.58,-.74,.374)}
        view('desk',1296,1008,mid,dc.get(code,(.354,-.745,.862 if low else .311)),lim,automatic=True)
args=sys.argv[sys.argv.index('--')+1:]
update='print' in args
pa=TEMP/('setphotos'if update else'testphotos')
pa.mkdir(exist_ok=True)
only=[item[1:]for item in args if item.startswith('+')]
for code in args:
    if code in index:shoot(code,pa,update,only)
