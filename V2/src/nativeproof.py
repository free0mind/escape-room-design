"""Independent read-only Blender 5.2 inspection. No edits to an open desktop.
blender -b --factory-startup -t 2 --python-exit-code 1 -P V2/src/nativeproof.py -- export
Omit export to check without replacing the register.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
from collections import Counter
import bpy as b
import csv,hashlib,time
from finishcards import edits
P=D['04']
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect(project,z,register):
    path=project.relative_to(OUT).as_posix();key=z and z['id']
    b.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
    assert not b.data.libraries,path
    scenes=list(b.data.scenes)
    nodes=tuple(b.data.objects)
    meshes=[o for o in nodes if o.type=='MESH']
    skins=[o for o in nodes if o.type=='ARMATURE']
    rigs=[len(k.data.bones)for k in skins]
    imgs=[u for u in b.data.images if u.source=='FILE'and u.filepath]
    cams=[o for o in nodes if o.type=='CAMERA']
    ext=0
    for im in imgs:
        assert im.filepath.startswith('//'),(project.name,im.name,'absolute')
        if im.packed_file:assert im.packed_file.size>0
        else:
            ext+=1;file=Path(b.path.abspath(im.filepath)).resolve()
            assert file.is_file()and file.is_relative_to(OUT)and file.stat().st_size,(project.name,im.name)
    name=project.stem
    assert scenes and meshes,(path,len(scenes),len(meshes))
    for scn in scenes:
        assert scn.frame_end>=scn.frame_start and scn.render.fps==24 and scn.render.fps_base==1,(name,scn.render.fps,scn.render.fps_base)
    total=sum(len(o.data.vertices)for o in meshes)
    tri=sum(len(o.data.loops)-2*len(o.data.polygons)for o in meshes)
    uv=sum(1 for o in meshes if len(o.data.uv_layers)>0)
    digest=sha(project)
    if z:
        assert len(scenes)==1 and scenes[0].camera and scenes[0].get('origin_id')==key,(name,key)
        assert z['bytes']==project.stat().st_size and digest==register[key]['SHA256'],key
        assert total==z['verts'] and tri==z['tris'] and uv==len(meshes),(name,total,tri,z['verts'],z['tris'],uv,len(meshes))
        assert rigs==([37]if key in ('V','N','M','L','U')else[]),key
        root=next(o for o in nodes if o.get('asset')==key)
        assert root.location.length<.0001 and abs(root.rotation_euler.z)<.0001,key
        if key in edits:assert any(im.filepath.endswith('/'+edits[key][1])for im in imgs),key
        if skins:
            assert all(k in skins[0].data.bones for k in ('hips','spine','hand.L','hand.R','tip2.L','foot.R'))
            assert any(any(m.type=='ARMATURE'and m.object==skins[0] for m in o.modifiers)and len(o.vertex_groups)>30 for o in meshes)
    if name=='十二号站_制作总工程':
        assert (len(scenes),len(b.data.armatures),len(imgs),ext)==(11,35,73,0),(len(scenes),len(b.data.armatures),len(imgs),ext)
        assert all(len(v.bones)>=37 for v in b.data.armatures)
        assert all(v.camera for v in scenes)
        assert sum(v.frame_end==100800 for v in scenes)==3
        assert all(any(im.filepath.endswith('/'+f)for im in imgs)for _,f in edits.values()),[f for _,f in edits.values()if not any(im.filepath.endswith('/'+f) for im in imgs)]
    if name.startswith('走位全程_'):assert scenes[0].frame_end==100800
    if name.startswith('机电演示_'):assert scenes[0].frame_end==480
    if name.startswith('十二号站_02_'):
        assert scenes[0].frame_end==1920
        for i in range(8):
            scenes[0].frame_set(240*i+118)
            assert scenes[0].camera.name.startswith('CAM-POV %02d'%(i+1))
    return [key or '—',name,path,len(scenes),len(cams),len(b.data.armatures),len(skins),sum(rigs),len(meshes),uv,total,tri,len(imgs)-ext,ext,min(v.frame_start for v in scenes),max(v.frame_end for v in scenes),project.stat().st_size,digest]
def publish(book=False):
    t=time.time()
    with (P/'单体总索引.csv').open(newline='',encoding='utf-8-sig')as f:register={r['号']:r for r in csv.DictReader(f)}
    inv={}
    for tag in ('inventory','手持与替件','片场道具'):
        for k,v in json.loads((P/(tag+'.json')).read_text()).items():
            assert v['id']==k
            inv[P/v['file']]=v
    assert len(inv)==len(register)==232
    targets=sorted(OUT.rglob('*.blend'),key=lambda x:(x in inv,x))
    assert len(targets)==247 and all(p in targets for p in inv)
    papers=[]
    for i,p in enumerate(targets):
        row=inspect(p,inv.get(p),register);papers.append(row)
        if i<16 or i%25==23:print('NATIVE',i+1,p.name,row[3:7],round(time.time()-t,2),flush=True)
    assert sum(r[11]for r in papers if r[0]!='—')==1360982
    dest=P/'原生工程回读.csv' if book else TEMP/'native-log.csv'
    with dest.open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f)
        w.writerow(['独立编号','文件','交付目录下路径','场景','相机对象','不同骨架数据','骨架对象','骨骼累计','网格对象','带UV网格','顶点累计','原网格三角面累计','内嵌图像','相对图像','最小起帧','最大止帧','字节','SHA256'])
        w.writerows(papers)
    print('NATIVE ALL OK',len(papers),round(time.time()-t,2),flush=True)
if __name__=='__main__':publish('export'in sys.argv)
