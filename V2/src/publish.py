"""Prepare clean, local-origin object scenes, complete hero assemblies and inventory.
The two full assemblies embed all maps. Independent pieces use one relative texture
library in the adjacent directory to avoid repeating identical 1K textures.
"""
import os,sys,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier as a
a.init()
from atelier import *
from cues import *
import cinema as ci,rooms,people,measure,performance as pf
P=D['04'];texdir=P/'贴图'
DATA=TEMP/'native'
DATA.mkdir(parents=True,exist_ok=True)
def core():
    b.context.preferences.filepaths.save_version=0
    rooms.studio();ci.lights();pf.charmap();pf.bake()
    ci.dim('B');s.frame_set(0)
    for k in ci.EYES:ci.shot(k)
    for k,v in dict(plaster='879083',dark='786154',clinic='638e87',ochre='c3945c',tilewall='6f998c',tile='978d73',slab='655f57',rustfloor='545250',board='936346',pine='815632').items():
        MATS[k].diffuse_color=(*lin(v),1)
    measure.survey()
    for k,r in ASSETS.items():
        c='演员'if r['category']=='演员' else '道具'
        r['file']=c+'/'+k+'_'+r['title'].replace(' · ','_').replace(' / ','-').replace('/','-')+'.blend'
        r['chapter']=r['zone']
        for actual,ks in {'L':'H15 H16 H18','K':'B01 B13 B19 B23 B25','P':'R09 R10','T':'C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C15 C16 C17 C19','F':'H21'}.items():
            if k in ks.split():r['zone']=actual
    savej(P/'inventory.json',ASSETS)
    savej(TEMP/'geom.json',ASSETS)
    print('ASSETS',len(ASSETS),flush=True)
def makeset():
    # Separate orbit camera at frame 0, then eight marked POV shots.
    s.frame_set(0);aim=(7.5,5.,1.045)
    c=cam('00 · 总装',(10.8,-4.2,26.4),aim,30,26.4)
    m=s.timeline_markers.new('00 · 掀顶总装',frame=0);m.camera=c
    s.camera=c
    light('survey.middle',(6.35,-2.3,15.8),aim,2250,(1,.82,.65),10,groupname='00 总览 / 顶光')
    light('survey.fill',(11.28,11.1,9.4),aim,889,(.63,.82,1),8,groupname='00 总览 / 顶光')
    for k,g in list(groups.items()):
        hide=k.startswith(('95 ','96 '))
        if not hide and not k.startswith('00 总览'):continue
        for o in list(g.all_objects):
            if o.type not in ('LIGHT','MESH'):continue
            for flag in ['hide_render','hide_viewport']:
                key(o,0,flag,hide);key(o,1,flag,not hide)
    s.render.image_settings.file_format='PNG';s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.filepath='//renders/ST12_';s.render.fps=24
    s['edition']='ST12 / 02';s['scale']='m';s['role']='玩家视角走台预演。禁止导出为机械控制。'
    read=b.data.texts.new('00 打开阅读.txt')
    read.write('十二号站  |  02\n\n总装检视为第 0 帧。顶棚于第 1 帧装回。F12 渲染当前摄影机。\n'
               '第 1 至 1920 帧为八个独立的玩家视角片段，每段 10 秒。请在时间线上跳到片段首帧。\n'
               '物件 LOC 是原点，GEO 是可编辑网格，RIG 是演员骨架。05 舞台机关，04 体感，95/96 顶部。\n'
               '总装内嵌全部纹理。独立文件的贴图从相邻的贴图目录读取。未评定承载、疏散、控制或材料安全。\n\n'
               +'\n'.join('%04d–%04d    %s    %s'%(pf.fro(n),pf.fro(n)+239,v[2],v[0])for n,v in enumerate(CUTS,1)))
    read.use_fake_user=True
    return c
def mapfiles(target):
    texdir.mkdir(exist_ok=True)
    props=[]
    for img in list(b.data.images):
        if img.source!='FILE' or not img.filepath:continue
        src=Path(b.path.abspath(img.filepath));dst=texdir/('1990.png'if src.name=='1990_合影.png'else 'family.png'if src.suffix=='.png'else src.name)
        assert src.is_file(),src
        if not dst.exists()or dst.stat().st_size!=src.stat().st_size:shutil.copyfile(src,dst)
        img.name='ST12-'+dst.name
        props.append((img,dst))
    # Blender may retain trailing bytes in a shorter path. Blank old strings with an ASCII path.
    for img,dst in props:
        if target=='props':
            img.filepath_raw='//'+('x'*252)
            img.filepath_raw='//../贴图/'+dst.name
        else:
            # Image.pack(data=) builds a compact embedded payload, no dependencies on workstation paths.
            img.filepath_raw='//'+('x'*252)
            img.filepath_raw='//贴图/'+dst.name
            raw=dst.read_bytes()
            img.pack(data=raw,data_len=len(raw))
            assert img.packed_file and img.packed_file.size==len(raw)
            for v in img.packed_files:v.filepath='//贴图/'+dst.name
    print('MAPS',len(props),target,flush=True)
def viewport(origin,size,camera=False):
    for screen in b.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active
                sp.overlay.show_overlays=False
                sp.clip_start=.01;sp.clip_end=200
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.shading.show_shadows=True
                sp.region_3d.view_rotation=Euler((.446 if camera else .87,0,.266)).to_quaternion()
                sp.region_3d.view_distance=size
                sp.region_3d.view_location=origin
                sp.region_3d.view_perspective='CAMERA'if camera else 'ORTHO'
                sp.region_3d.view_camera_zoom=8
def publish_scene():
    c=makeset()
    mapfiles('embed')
    for mode,path in [('B','十二号站_02_总装.blend'),('D','十二号站_02_压光预演.blend')]:
        if mode=='D':
            import fingers
            fingers.install()
        ci.dim(mode)
        s.name='ST12  ·  '+('掀顶总装' if mode=='B'else '压光预演')
        s.frame_set(0 if mode=='B'else 1612)
        if mode=='B':s.camera=c
        s.render.fps=24;s.cycles.samples=24
        viewport((7.5,5,1.15),16.5,True)
        for ob in b.context.selected_objects:ob.select_set(False)
        b.context.view_layer.objects.active=None
        b.ops.wm.save_as_mainfile(filepath=str(P/path),relative_remap=False,compress=True)
        print(path,(P/path).stat().st_size,len(s.objects),len(b.data.images),flush=True)
def study_eye(c,sc,code,coords):
    def simpleC(n,data,p):
        ob=b.data.objects.new(n,data);ob.location=p;sc.objects.link(ob);return ob
    lo,hi=coords;cen=(lo+hi)/2;dim=hi-lo
    # Rotated props have already been reset to a zero yaw datum.
    d=max(.041 if code=='Y04'else .12,dim.length)
    heading=V((.46,-1,.38))
    if dim.z<max(dim.x,dim.y)*.35:heading=V((.27,-.61,.861))
    if code in ['V','M','L','U','N']:heading=V((.17,-1,.023))
    if code.startswith('T')or code=='C01':heading=V((-.527,1,.467))
    if code.startswith('LP-'):heading=V((.337,-.753,-.464))
    ob=simpleC('STUDIO · F12',b.data.cameras.new('CAM-'+code),cen+heading.normalized()*d*1.62)
    ob.rotation_euler=(cen-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.data.lens=48;ob.data.clip_start=max(.0005,.002*d);ob.data.clip_end=25*d
    scn=c
    scn.camera=ob
    for j,(v,c0,amp) in enumerate([((-.54,-.68,.84),(1,.76,.57),21),((.81,-.44,.34),(.65,.83,1),11),((.614,.604,.791),(1,.861,.59),27)]):
        da=b.data.lights.new('STUDIO · %s %d'%(code,j+1),'AREA')
        da.shape='DISK';da.size=d*.566;da.energy=d*d*amp;da.color=c0
        q=simpleC(da.name,da,cen+V(v)*d*.981)
        q.rotation_euler=(cen-q.location).to_track_quat('-Z','Y').to_euler()
    return cen,d
def one(code,z,write=True):
    coll=parts[code]
    root=ROOTS[code]
    ns=b.data.scenes.new(code+' · '+z['title']);ns.world=b.data.worlds.new('工作台')
    ns.world.use_nodes=True
    bg=next(n for n in ns.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.106,.149,.193,1);bg.inputs[1].default_value=.281
    ns.render.engine='CYCLES';ns.cycles.samples=16;ns.cycles.use_denoising=True
    ns.render.resolution_x=960;ns.render.resolution_y=960;ns.render.resolution_percentage=100;ns.render.fps=24
    ns.view_settings.look='AgX - Medium High Contrast'
    ns.render.filepath='//renders/'+code+'_';ns.render.image_settings.file_format='PNG'
    grip=b.data.collections.new('STUDIO · 检视灯和相机')
    ns.collection.children.link(grip)
    # Use a temporary duplicate of this asset only. Clear world-space blocking.
    cc=b.data.collections.new('ASSET · '+code);ns.collection.children.link(cc)
    obs=list(coll.all_objects)
    dup={ob:ob.copy()for ob in obs}
    for ob,temp in dup.items():
        cc.objects.link(temp)
        if ob.parent:temp.parent=dup[ob.parent]
        for mod in temp.modifiers:
            if mod.type=='ARMATURE':mod.object=dup[mod.object]
        if ob.type=='ARMATURE' or ob==root or not code.startswith(('T','J','DR-')):
            temp.animation_data_clear()
        if ob==root:
            temp.location=(0,0,0);temp.rotation_euler=(0,0,0);temp.scale=(1,1,1)
        if ob.type=='ARMATURE':people.idle(temp)
        # Copies receive the original IDs in an isolated file without stale .001 labels.
    ns['origin_id']=code;ns['station_xy']=z['anchor'][:2];ns['yaw_deg']=z['yaw']
    ns['exhibit']='系列 02 · 毫米图纸对应米制资产。仅用作场景设计与走台。'
    pivot=root.matrix_world.inverted()
    points=[pivot@ob.matrix_world@V(p) for ob in obs if ob.type=='MESH' for p in ob.bound_box]
    lo=V([min(v[j]for v in points)for j in range(3)])
    hi=V([max(v[j]for v in points)for j in range(3)])
    cen,dist=study_eye(ns,grip,code,(lo,hi))
    part={'J1':1,'J2':8,'J3':4,'J4':5,'J5':2,'J6':3}.get(code)
    if code.startswith(('T1','DR-')):part=2
    if code.startswith('T2'):part=7
    ns.frame_start=0;ns.frame_end=(pf.fro(part)+239)if part else 1
    ns.frame_current=0
    if part:
        ns.timeline_markers.new('00 · 检视',frame=0)
        ns.timeline_markers.new('01 · 演示起点 '+CUTS[part-1][0],frame=pf.fro(part))
        ns.use_preview_range=True;ns.frame_preview_start=pf.fro(part);ns.frame_preview_end=pf.fro(part)+239
    ns['focus_radius_m']=dist
    ns.view_layers[0].update()
    if write:
        dst=P/z['file']
        dst.parent.mkdir(parents=True,exist_ok=True)
        b.data.libraries.write(str(dst),{ns},compress=True,path_remap='NONE',fake_user=True)
        z['bytes']=dst.stat().st_size
        print(code,z['bytes'],len(obs),flush=True)
    return ns
def props():
    s.frame_set(0)
    mapfiles('props')
    # Each library has exactly one scene and contains no dependency on a larger blend.
    for code,z in ASSETS.items():
        ns=one(code,z)
        children=[o for o in ns.objects]
        b.data.scenes.remove(ns)
        for ob in children:b.data.objects.remove(ob,do_unlink=True)
    savej(P/'inventory.json',ASSETS)
if __name__=='__main__':
    stage=sys.argv[sys.argv.index('--')+1]
    core()
    if stage=='props':props()
    elif stage=='full':publish_scene()
    elif stage=='test':
        mapfiles('props')
        for k in ['C03','T1a','J3','M','H14']:one(k,ASSETS[k])
