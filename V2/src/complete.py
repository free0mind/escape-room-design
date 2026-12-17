
"""One-file artist's edition. All eleven scenes are local and editable.
Identical photographic sources are stored once. Mesh, action, materials and
scene settings stay with each scene so changes do not leak between versions.
"""
import sys,json,re,hashlib,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from plan import *
root=D['04']
path=root/'十二号站_制作总工程.blend'
modules=[
    ('01 · 检视总装',root/'十二号站_02_总装.blend',1920,'从 0 帧看全站。1–1920 八个镜头，每段 240 帧。'),
    ('02 · 极暗预演',root/'十二号站_02_压光预演.blend',1920,'从底片前的实演开始，可跳到 1–1920 的每一段。'),
    ('03 · 演出换件台',root/'演出换件台_02.blend',101,'28 组可替换的贴身物和过手件。在各个机位旁查看。'),
    ('04 · 旧卷摄影',root/'旧卷摄影_02.blend',4056,'19 个摄影机。Z01–Z24 为画内摄影景，和主站分开。'),
    ('05 · 井舱升沉',D['05']/'机电演示_T1.blend',480,'T1，90 帧看拆解。180–420 看同步回转和导向。'),
    ('06 · 放映席俯仰',D['05']/'机电演示_T2.blend',480,'T2，90 帧看拆解。180–420 看铰点和俯仰。'),
    ('07 · 全程走位 · 贯通',root/'走位全程_02.blend',100800,'有北、东外廊时的路线。场内秒数 × 24 + 1 为帧号。'),
    ('08 · 全程走位 · 北侧',root/'走位全程_北侧_02.blend',100800,'只用北侧外廊的版本。配套调度、台本和换装表请同时切换。'),
    ('09 · 全程走位 · 内循环',root/'走位全程_内循环_02.blend',100800,'演员在主题内转场的版本。真实建筑的出口、场控和设备仍需另计。'),
    ('10 · 展示摄影',root/'展示摄影_02.blend',696,'1–288 全景。289–504 角色。505–696 物证桌。'),
    ('11 · 空场摄影',root/'空场摄影_02.blend',1440,'12 个场景运镜，单镜五秒。每 120 帧切换一台相机。')]
def maps(b):
    found={};files=0;stored=0;dedup=0
    for im in list(b.data.images):
        if im.source!='FILE' or not im.filepath:continue
        assert im.packed_file,(im.name,im.filepath)
        raw=im.packed_file.data
        tag=(hashlib.sha256(raw).digest(),im.colorspace_settings.name,im.alpha_mode)
        if tag not in found:
            found[tag]=im
            stored+=len(raw)
            n='//贴图/'+Path(im.filepath).name
            im.filepath_raw='//'+('x'*252);im.filepath_raw=n
            for v in im.packed_files:
                v.filepath='//'+('x'*252);v.filepath=n
        else:
            im.user_remap(found[tag]);b.data.images.remove(im)
            dedup+=len(raw)
        files+=1
    return (files,len(found),stored,dedup)
def decorate(b,scn):
    # Artwork finish on the two hero scenes. Identical geometry and film times.
    from atelier import mat,MATS
    bank={}
    punches={'H17':('sign06','P19'),'A20':('sign03','P20'),'A15':('page2','P04'),'B06':('page1','P01'),'H19':('page1','P07'),'B07':('photo','photoLast')}
    cards=[('P01','P01.jpg'),('P04','P04.jpg'),('P07','P07.jpg'),('P19','P19.jpg'),('P20','P20.jpg'),('photoLast','1990.png')]
    for k,f in cards:
        name='finish.'+k
        if not MATS.get(name):
            parent=root/'贴图';file=parent/f
            if not file.is_file():shutil.copyfile(D['06']/'凭证/底图'/f,file)
            m=mat(name,pat=file,rough=.59)
            im=next(t.image for t in m.node_tree.nodes if t.type=='TEX_IMAGE')
            raw=file.read_bytes();im.pack(data=raw,data_len=len(raw))
            im.filepath_raw='//'+('x'*248);im.filepath_raw='//贴图/'+f
            for w in im.packed_files:
                w.filepath='//'+('x'*248);w.filepath='//贴图/'+f
        bank[k]=MATS[name]
    changed=set()
    for ob in scn.objects:
        if ob.type!='MESH':continue
        u=ob
        while u and not u.get('asset'):u=u.parent
        if u is None or u.get('asset')not in punches:continue
        name=u.get('asset');mt,new=punches[name]
        for j,slot in enumerate(ob.data.materials):
            if re.fullmatch('MAT-'+mt+r'(\.\d+)?',slot.name):
                ob.data.materials[j]=bank[new];changed.add(name)
    assert set(punches)==changed,(set(punches)-changed)
def index(b):
    allcodes={}
    for i,(nm,f,length,comment) in enumerate(modules):
        scn=b.data.scenes.get(nm)
        assert scn and scn.frame_end==length and scn.render.fps==24 and scn.camera,(nm,scn)
        assets=[]
        for ob in scn.objects:
            code=ob.get('asset')
            if code:assets.append(code)
        allcodes[nm]=dict(frames=length,assets=sorted(set(assets)),cameras=sum(o.type=='CAMERA'for o in scn.objects),objects=len(scn.objects),memory=comment)
    assert len(allcodes)==len(b.data.scenes)
    library=set()
    for row in allcodes.values():library.update(row['assets'])
    for js in ('inventory','手持与替件','片场道具'):
        used=set(json.loads((root/(js+'.json')).read_text()))
        assert not used-library,sorted(used-library)
    return allcodes
def build(b):
    b.context.preferences.filepaths.save_version=0
    current=b.context.scene
    assert len(b.data.scenes)==1 and current.frame_end==1920
    for i,(name,f,length,comment)in enumerate(modules):
        if i==0:s=current
        else:
            with b.data.libraries.load(str(f),link=False)as (fr,to):
                assert len(fr.scenes)==1,(str(f),fr.scenes)
                to.scenes=[fr.scenes[0]]
            s=to.scenes[0]
        assert length==s.frame_end,(name,s.frame_end)
        s.name=name;s.use_fake_user=True;s['scene_index']=i+1;s['note']=comment
        s.render.filepath='//renders/'+str(i+1).zfill(2)+'_'
        if i<2:decorate(b,s)
        if i==1:s.frame_set(612)
        if i==3:s.frame_set(1)
        if i in (4,5):s.frame_set(90)
        if i>5:s.frame_set(1)
        print(name,s.frame_start,len(s.objects),'MAPS',maps(b),flush=True)
    for text in list(b.data.texts):
        if not text.name.startswith('00 '):continue
        text.name='01 '+text.name[3:]
    tx=b.data.texts.new('00 导览.txt')
    tx.use_fake_user=True
    tx.write('十二号站    /    制作总工程   02\n\n右上角 Scene 下拉切换十一个场景。按小键盘 0 切至当前场景摄影机，F12 检查一帧。\n'
             '十一个场景保留独立可编辑的模型和关键帧。图像数据在文件内共享，不依赖插件、脚本或网络。\n'
             '模型长度用米。总装可演示眼前的动作，全程分本按七人的点位走位，分不同时标。\n'
             'H17、A20、H19、A15、B06、B07 在 01、02、11 中采用第二轮印件。图册与影片保留原测光稿。\n\n'
             +'\n'.join(name+'    '+comment for name,f,length,comment in modules)+
             '\n\n只作设计与排练。没有载人许可、楼板核定或消防验收。')
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.overlay.show_overlays=False;v.clip_start=.005;v.clip_end=360
                v.use_local_camera=False;v.shading.light='STUDIO'
                v.shading.color_type='MATERIAL';v.camera=current.camera
    s=current;s.frame_set(0)
    info=index(b)
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for typ in ['scenes','meshes','images','actions','armatures','objects','collections','materials']:
        assert not any(v.library for v in getattr(b.data,typ)),typ
    for lib in list(b.data.libraries):b.data.libraries.remove(lib)
    assert not len(b.data.libraries),[v.name for v in b.data.libraries]
    savej(TEMP/'complete.json',info)
    b.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=True,compress=True)
    print('UNIFIED',path.stat().st_size,flush=True)
def read(b):
    assert b.context.scene.name==modules[0][0],b.context.scene.name
    assert len(b.data.libraries)==0
    assert json.loads((TEMP/'complete.json').read_text())==index(b)
    images=[im for im in b.data.images if im.source=='FILE' and im.filepath]
    assert all(im.packed_file and im.filepath.startswith('//') for im in images)
    for name,f,length,comment in modules:
        scene=b.data.scenes[name]
        b.context.window.scene=scene
        for fr in (scene.frame_start,(scene.frame_end-scene.frame_start)//2,scene.frame_end):
            scene.frame_set(fr)
            assert scene.camera and scene.camera.type=='CAMERA'
        print('RECALLED',name,len(scene.timeline_markers),scene.camera.name,flush=True)
    assert all(len(arm.bones)>=37 for arm in b.data.armatures)
    print('PASS',len(b.data.scenes),len(images),len(b.data.armatures),flush=True)
if __name__=='__main__':
    if 'clean'in sys.argv:
        # Local append data can retain optional source breadcrumbs. Keep each
        # original string slot the same size, with paths relative to this scene.
        import os,subprocess as sb
        raw=sb.check_output(['zstd','-qdc',str(path)])
        assert raw.startswith(b'BLENDER')and b'ENDB'in raw[-80:]
        n=len(raw)
        for _,p,_,_ in modules:
            src=os.fsencode(p)+b'\0'
            local=b'//'+os.fsencode(os.path.relpath(p,path.parent))
            assert len(local)<len(src)
            raw=raw.replace(src,local.ljust(len(src),b'\0'))
        home=os.fsencode(Path.home())+b'\0'
        raw=raw.replace(home,b'//'.ljust(len(home),b'\0'))
        assert len(raw)==n and b'/Users/'not in raw and b'.build/'not in raw
        dst=TEMP/'native'/'all-scenes.blend'
        dst.write_bytes(sb.check_output(['zstd','-qc','-7'],input=raw))
        assert sb.check_output(['zstd','-qdc',str(dst)])==raw
        shutil.copyfile(path,TEMP/'native'/'ten-before.blend')
        print('RELATIVE',n,dst.stat().st_size)
        os.replace(dst,path)
    else:
        import bpy
        if 'build'in sys.argv:build(bpy)
        else:read(bpy)
