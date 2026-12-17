"""Deliver the 7 vertical camera takes as seven local Blender scenes.
Their timelines keep the native shot frame numbers (before the edit).
"""
import sys,os,csv,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import vertical as neg
from complete import maps
dest=D['04']/'先导摄影_02.blend'
files={'K':D['04']/'空场摄影_02.blend','D':D['04']/'十二号站_02_压光预演.blend'}
shots=[('K5','电话',60),('D2','井口',150),('K9','胶片',270),('D4','床单',330),('K7','转角',390),('D1','衣架',450),('D3','百叶',510)]
def scene_name(id):
    k,q,_=shots[id];return f'{id+1:02}  /  {k}  {q}'
def source(r,k):
    n=(int(k[1:])-1)*(120 if k[0]=='K'else 240)+1
    return next(m.camera for m in r.timeline_markers if m.camera and m.frame==n)
def sample(s,c):
    return [*[n for v in c.matrix_world for n in v],c.data.lens,c.data.shift_x,c.data.shift_y,c.data.dof.focus_distance]
def pack():
    import subprocess as sp,shutil
    raw=sp.check_output(['zstd','-qdc',str(dest)])
    assert raw.startswith(b'BLENDER')and b'ENDB'in raw[-80:]
    count=len(raw)
    for path in files.values():
        absolute=os.fsencode(path)+b'\0'
        relative=b'//'+os.fsencode(path.name)
        raw=raw.replace(absolute,relative.ljust(len(absolute),b'\0'))
    home=os.fsencode(Path.home())+b'\0'
    raw=raw.replace(home,b'//'.ljust(len(home),b'\0'))
    assert len(raw)==count and os.fsencode(Path.home())not in raw and b'.build/'not in raw
    tmp=TEMP/'native'/'vert-local.blend';tmp.parent.mkdir(parents=True,exist_ok=True)
    tmp.write_bytes(sp.check_output(['zstd','-qc','-6'],input=raw))
    assert sp.check_output(['zstd','-qdc',tmp])==raw
    shutil.copyfile(dest,TEMP/'native'/'vert-append.blend')
    print('RELATIVE',count,tmp.stat().st_size)
    os.replace(tmp,dest)
def build(b):
    b.context.preferences.filepaths.save_version=0
    assert len(b.data.scenes)==1
    templates={'K':b.context.scene}
    with b.data.libraries.load(str(files['D']),link=False)as (fr,to):to.scenes=fr.scenes
    templates['D']=to.scenes[0];clip=testdata={};guide=[]
    lights=maps(b)
    print('TALL · SHARED',lights,flush=True)
    for j,(k,title,base)in enumerate(shots):
        s=templates[k[0]];b.context.window.scene=s;b.context.view_layer.update()
        first,ct,*x=neg.FRAMING[k];cam=source(s,k)
        data=[];frames=[]
        for i in range(ct):
            f,m,a,bp=neg.calc(k,i);s.frame_set(f)
            t=sample(s,cam)
            data.append(t[:-4]+[t[-4]*m,a,bp,t[-1]]);frames.append(f)
        start=frames[0];stop=frames[-1]
        q=s.copy()
        q.name=scene_name(j);q.use_fake_user=True
        q.timeline_markers.clear()
        q.render.resolution_x=1080;q.render.resolution_y=1920;q.render.resolution_percentage=100
        q.render.image_settings.file_format='JPEG';q.render.image_settings.quality=97
        q.render.filepath='//renders/9_16/'+k+'-'
        q.cycles.samples=10 if k.startswith('K')else 11
        q.cycles.use_adaptive_sampling=False;q.cycles.use_denoising=True;q.cycles.max_bounces=4
        q.cycles.diffuse_bounces=2;q.cycles.transmission_bounces=2;q.cycles.use_animated_seed=False
        q.cycles.seed=7192;q.cycles.sample_clamp_indirect=5.2
        clone=cam.copy();clone.data=cam.data.copy();q.collection.objects.link(clone)
        clone.data.animation_data_clear();clone.name='竖屏 / '+k+'  '+title;clone.data.name='竖屏焦距 / '+k
        # Keep the pose independent of the original location and rotation channels.
        if clone.animation_data and clone.animation_data.action:clone.animation_data.action=clone.animation_data.action.copy()
        for f,a in zip(frames,data):
            clone.data.lens=a[-4];clone.data.shift_x=a[-3];clone.data.shift_y=a[-2];clone.data.dof.focus_distance=a[-1]
            for key in ['lens','shift_x','shift_y','dof.focus_distance']:clone.data.keyframe_insert(data_path=key,frame=f)
        q.camera=clone;q.frame_start=start;q.frame_end=stop;q.use_preview_range=False;q.frame_step=1
        q['片名']=title;q['原始机位']=k;q['成片入点帧_0']=base;q['镜头时长']=ct/24
        q.timeline_markers.new(k+'  入',frame=start).camera=clone
        q.timeline_markers.new(k+'  出',frame=stop)
        q.frame_set(start)
        clip[k]=data
        guide.append([scene_name(j),k,files[k[0]].name,start,stop,base,base+ct-1,ct,ct/24])
        print('GATE',guide[-1],flush=True)
    b.context.window.scene=b.data.scenes[scene_name(0)]
    for s in templates.values():b.data.scenes.remove(s)
    assert len(b.data.scenes)==7
    for sc in b.data.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active;v.use_local_camera=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=-12
    for block in list(b.data.texts):b.data.texts.remove(block)
    tx=b.data.texts.new('00 先导摄影.txt');tx.use_fake_user=True
    tx.write('十二号站    /    先导摄影    02\n\n场景下拉菜单共有七个竖屏镜头。时间轴已截到可用的素材区间。按数字小键盘 0 看当前摄影机，按 F12 渲染。\n'
             '保留原工程的绝对帧号。焦距、水平和垂直移轴及对焦距离分别烘成逐帧通道。镜头按成片顺序排列。\n'
             '模型、演出和灯光在同一来源下共享。改网格前如需隔离其他镜头，请先独立化对象与数据。\n'
             '这里是 20 秒的七个原始摄影镜头。片头、字卡、尾版和配乐等剪辑说明在 07_海报。成片 30 秒。\n\n' +
             '\n'.join(f'{v[0]}   {v[3]}–{v[4]}   /   {v[7]} 帧'for v in guide))
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for lib in list(b.data.libraries):b.data.libraries.remove(lib)
    with (D['07']/'先导片摄影表.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['场景顺序','机位','原始场景','镜头首帧 1','镜头末帧 1','成片入帧 0','成片末帧 0','帧数','秒']);w.writerows(guide)
    savej(TEMP/'gate.json',testdata)
    b.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=True,compress=True)
    print('GATE SIZE',dest.stat().st_size,flush=True)
def test(b):
    master=json.loads((TEMP/'gate.json').read_text())
    assert len(b.data.scenes)==7 and not b.data.libraries
    assert b.context.scene.name==scene_name(0)
    for img in b.data.images:
        if img.source=='FILE'and img.filepath:
            assert img.filepath.startswith('//')and img.packed_file,img.name
    n=0
    for j,(k,label,base)in enumerate(shots):
        q=b.data.scenes[scene_name(j)];b.context.window.scene=q;b.context.view_layer.update()
        assert q.render.resolution_x==1080 and q.render.resolution_y==1920 and q.render.fps==24
        cam=q.camera;d=master[k];assert len(d)==q.frame_end-q.frame_start+1
        peaks=[0.,0.,0.]
        for offset,t in enumerate(d):
            f=offset+q.frame_start;q.frame_set(f);assert q.camera==cam
            now=sample(q,cam)
            diff=[abs(a-r)for a,r in zip(now,t)]
            for z,v in enumerate([max(diff[:16]),diff[16],max(diff[17:])]):peaks[z]=max(peaks[z],v)
            n+=1
        print('CROSS',k,len(d),peaks,flush=True)
        assert max(abs(u-v)for u,v in zip(d[0][:16],d[-1][:16]))>.00001,(k,d[0][:4])
        assert max(peaks)<.0001
    assert n==480
if __name__=='__main__':
    if 'clean'in sys.argv:pack()
    else:
        import bpy as b
        if 'create'in sys.argv:build(b)
        else:test(b)
