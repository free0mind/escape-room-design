"""Extract GPU geometry and articulated transforms at 12 Hz from the *delivered*
Blender scene. All worlds are right handed, +Z up. No runtime engine library."""
import sys,os,json,struct,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from plan import *
from cues import *
import bpy as b,numpy as np
from mathutils import Matrix
from collections import defaultdict,Counter
ROOT=TEMP/'gpu';ROOT.mkdir(exist_ok=True);S=b.context.scene
CHAR='VNLMU';moving=[[],'J1','J5 T1a T1b DR-G3 DR-G4 V','M J6','L J3 B04','L V J4','L M U','L N V T2a T2b','L N V J2']
MATS={};TEX=[];CHANNELS={};rigs={}
def layer(fn):
    if fn not in TEX:TEX.append(fn)
    return TEX.index(fn)
def paint(m):
    if m.name in MATS:return MATS[m.name]['i']
    key=m.name[4:]
    n=m.node_tree.nodes;bs=next(o for o in n if o.type=='BSDF_PRINCIPLED')
    def at(k):return round(float(bs.inputs[k].default_value),5)
    q=dict(i=len(MATS),name=key,tex=-1,height=-1,c=[round(x,6)for x in bs.inputs['Base Color'].default_value[:3]],metal=at('Metallic'),rough=at('Roughness'),alpha=at('Alpha'),glow=at('Emission Strength'))
    for a in n:
        if a.type=='TEX_IMAGE':
            fn=Path(a.image.filepath).name
            if fn.endswith('_h.jpg'):q['height']=layer(fn)
            else:q['tex']=layer(fn)
    MATS[m.name]=q
    return q['i']
def raw(mesh,key,num,dtype='f',columns=1):
    data=np.zeros(len(mesh)*columns,dtype)
    mesh.foreach_get(key,data)
    return data.reshape(-1,columns)if columns>1 else data
def member(o):
    par=o
    while par.parent:
        if par.get('asset'):break
        par=par.parent
    return par
def actor(p):return len(p)==1 and p in CHAR
def bones(arm):
    return [(arm.matrix_world@bn.matrix)for bn in arm.pose.bones]
def palette(o):
    if o.type=='ARMATURE':return bones(o)
    return [o.matrix_world.copy()]
def clean3(a):return np.round(a,6).tolist()
def export(aux=None):
    # At frame 0 roof-mounted luminaires are disabled in the viewport.
    # Cache the evaluated transforms while their parent chain is active.
    S.frame_set(1);b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    lamp={o.name:o.evaluated_get(dg).matrix_world.copy() for o in S.objects
          if o.type=='MESH' and str(member(o).get('asset','')).startswith('LP-')}
    S.frame_set(0);b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    jsonbank=json.loads((D['04']/'inventory.json').read_text())
    if aux is not None:jsonbank=aux
    pack={};info={};Nv=Ni=0;buf=bytearray();idx=bytearray();ao=bytearray();fancy={}
    mains=defaultdict(list)
    for o in S.objects:
        if o.type!='MESH':continue
        p=member(o)
        k=p.get('asset')
        if not k:
            print('OUT',o.name,p.name);continue
        mains[k].append(o)
    assert not set(jsonbank)-set(mains)
    dtype=np.dtype([('xyz','<i2',3),('uv','<f2',2),('norm','i1',3),('mtl','u1'),('bone','u1'),('ao','u1')])
    assert dtype.itemsize==16
    # Keep buffers contiguous by model. Only actor vertex groups need bone indices.
    for k in sorted(mains):
        root=member(mains[k][0])
        if k in jsonbank:
            info[k]=z=jsonbank[k]
        else:z=dict(title=root.get('name_cn',''),anchor=list(root.location),yaw=math.degrees(root.rotation_euler[2]),zone='',category='基建')
        first=Nv;start=Ni
        objects=sorted(mains[k],key=lambda o:o.name)
        for o in objects:
            ob=o.evaluated_get(dg);m=ob.data
            m.calc_loop_triangles()
            if len(m.loop_triangles)==0:continue
            mat=np.array(lamp.get(o.name,ob.matrix_world),dtype='f')
            pos=raw(m.vertices,'co',len(m.vertices),'f',3)@mat[:3,:3].T+mat[:3,3]
            tri=raw(m.loop_triangles,'loops',len(m.loop_triangles),'i',3)
            lut=raw(m.loops,'vertex_index',len(m.loops),'i')
            normals=raw(m.corner_normals,'vector',len(m.loops),'f',3)@np.linalg.inv(mat[:3,:3])
            normals/=np.maximum(.00001,np.linalg.norm(normals,axis=1,keepdims=True))
            uv=raw(m.uv_layers.active.data,'uv',len(m.loops),'f',2)
            mats=np.array([paint(mt)for mt in m.materials],dtype=np.uint8)
            bytri=mats[raw(m.loop_triangles,'material_index',len(m.loop_triangles),'i')]
            pm=bytri.repeat(3)
            # WebGL origin at middle of plan, 0.25 mm resolution; precision-sensitive
            # screen or cloth links taken out of display pose before quantising.
            vert=np.empty(len(lut),dtype=dtype)
            vert['ao']=255
            vert['mtl'][tri.ravel()]=pm
            vert['norm']=np.rint(normals*127)
            vert['uv']=uv
            vert['bone']=0
            chan=''
            if actor(k):
                arm=next(mod.object for mod in o.modifiers if mod.type=='ARMATURE')
                mask={j:h.name for j,h in enumerate(o.vertex_groups)}
                number={q.name:j for j,q in enumerate(arm.pose.bones)}
                boneset=np.fromiter((number[mask[x.groups[0].group]] if x.groups else 0 for x in o.data.vertices),dtype='u1')
                assert len(boneset)==len(pos)
                vert['bone']=boneset[lut]
                CHANNELS[k]=arm;chan=k
            elif any(k in s.split()for s in moving[1:]):
                a=o
                while a is not None:
                    if a.animation_data:
                        chan=a.name
                        CHANNELS[chan]=a
                        break
                    a=a.parent
            if chan in ('LOC-J2-Gate','LOC-J2-White'):
                # Present 1:1 open sheet to JS, where its true height is driven.
                origin=mat[:3,3].copy()
                pos[:,2]=origin[2]+(pos[:,2]-origin[2])/np.linalg.norm(mat[:3,2])
            xyz=pos[lut]
            center=np.array([7.5,5.,1.5],dtype='f')
            scale=4000.
            hi=abs(xyz-center).max()
            if k.startswith(('Y','Z'))and k[1:].isdecimal():scale=min(2600000,math.floor(32710/max(.001,hi)))
            if hi*scale>32766:scale=np.floor(32760./hi)
            vert['xyz']=np.rint((xyz-center)*scale)
            # Merge only exactly matching attributes; never weld UV seams.
            view=vert.view('V16').ravel()
            _,orig,inverse=np.unique(view,return_index=True,return_inverse=True)
            arrays=vert[orig].copy()
            index=inverse.ravel()[tri.ravel()].astype('<u4')+Nv
            if chan in ('LOC-J2-Gate','LOC-J2-White'):fancy[chan]=[round(float(v),5)for v in origin]
            name=o.name
            # high-level channels for scene breakdown and the seat mechanism.
            part=o.parent.name[4:] if o.parent else o.name
            matvals=vert['mtl'][orig]
            glass=next((v['i']for v in MATS.values()if v['name']=='glass'),-3)
            clip=int(k.startswith(('PIP-','LP-','RF-')))
            # Transparent large panes use a separate, last pass.
            pane=(pm[::3]==glass)
            if k.startswith(('Y','Z'))and k[1:].isdecimal():pane=np.isin(pm[::3],[v['i']for v in MATS.values()if v['alpha']<.97])
            for sel,clear in [(~pane,0),(pane,1)]:
                if not sel.any():continue
                ix=index.reshape(-1,3)[sel].ravel().copy()
                pack[str(len(pack))]=[k,part,chan,Ni,len(ix),int(scale),clear]
                idx+=ix.tobytes();Ni+=len(ix)
            aoxyz=xyz[orig]
            link=np.empty((len(aoxyz),7),dtype='<f4');link[:,:3]=aoxyz;link[:,3:6]=normals[orig]
            link[:,6]=100 if actor(k)else(0 if clip or k.startswith('FL-')or k in ('J2','BASE') else 1)
            ao+=link.tobytes()
            buf+=arrays.tobytes()
            Nv+=len(arrays)
        info[k]={j:z.get(j,None)for j in ['title','anchor','yaw','zone','category']}
        info[k]['range']=[first,Nv-first,start,Ni-start]
    db=dict(version=1,origin=[7.5,5.,1.5],stride=16,nv=Nv,ni=Ni,parts=list(pack.values()),objects=info,tex=TEX,materials=list(MATS.values()),sheet=fancy)
    assert len(MATS)<256
    print('BANK',Nv,Ni//3,len(mains),len(pack),len(MATS),len(TEX),'MB',len(buf+idx)/1e6,flush=True)
    (ROOT/'gpu.bin').write_bytes(buf+idx);(ROOT/'ao.f32').write_bytes(ao+idx)
    savej(ROOT/'header.json',db)
    return db
def motion(db):
    S.frame_set(0);b.context.view_layer.update()
    rest={k:[m.inverted_safe()for m in palette(v)]for k,v in CHANNELS.items()}
    for k in db['sheet']:
        if k in rest:
            m=CHANNELS[k].matrix_world.copy();m[2][2]=1;rest[k]=[m.inverted()]
    actions={}
    # Sample the 8 animations. Cameras are recorded as camera-to-world matrices.
    for n,s in enumerate(moving[1:],1):
        ids=s.split()
        use=set(p[2]for p in db['parts']if p[0]in ids and p[2])
        marks={x:[]for x in sorted(use)};eye=[]
        for fr in [*range(0,239,2),239]:
            S.frame_set((n-1)*240+1+fr)
            camera=S.camera
            eye.append([round(camera.data.lens,4),*np.array(camera.matrix_world).T.reshape(-1).round(6).tolist()])
            for k in marks:
                mat=[np.array(u@v,dtype=np.float32).T.flatten().tolist()for u,v in zip(palette(CHANNELS[k]),rest[k])]
                marks[k].append(mat)
        lin={}
        for k,val in marks.items():
            a=np.array(val,dtype='<f4')
            lin[k]=[a.shape[1],len(motionbuf)//4,a.size]
            motionbuf.extend(a.tobytes())
        actions[str(n)]={'ids':ids,'channels':lin,'cam':eye}
        print('ARM',n,len(marks),round(len(motionbuf)/1e6,2),flush=True)
    db['motion']=actions
    db['bones']={k:[v.name for v in arm.pose.bones]for k,arm in CHANNELS.items()if actor(k)}
    savej(ROOT/'header.json',db);(ROOT/'poses.f32').write_bytes(motionbuf)
motionbuf=bytearray()
if __name__=='__main__':db=export();motion(db)
