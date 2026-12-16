"""Mesh stream shared between the static layout and the kinematic review."""
import numpy as np
# 16 byte aligned vertex. Positions go to signed normalized local coordinates, separate per-group scale.
layout=np.dtype([('p','<i2',(3,)),('n','i1',(3,)),('albedo','u1',(3,)),('params','u1',(4,))])
def encoder(dg,items,pack,output):
    def encode(key,label,group,center=None):
        group=list(group)
        parts=[];mats=set();acc=0
        original=np.asarray(center.matrix_world,dtype=np.float64) if center else np.eye(4)
        inverse=np.linalg.inv(original)
        for raw in group:
            if raw.type not in ('MESH','CURVE','FONT') or raw.hide_render:continue
            ob=raw.evaluated_get(dg)
            mat=ob.active_material
            if mat is None:continue
            m=ob.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
            try:
                m.calc_loop_triangles()
                nl=len(m.loops);nt=len(m.loop_triangles);nv=len(m.vertices)
                if nt==0:continue
                vs=np.zeros(nv*3,dtype=np.float32);norm=np.zeros(nl*3,dtype=np.float32)
                idx=np.zeros(nt*3,dtype=np.int32);loop=np.zeros(nt*3,dtype=np.int32)
                m.vertices.foreach_get('co',vs);m.corner_normals.foreach_get('vector',norm)
                m.loop_triangles.foreach_get('vertices',idx);m.loop_triangles.foreach_get('loops',loop)
                xf=inverse@np.asarray(ob.matrix_world,dtype=np.float64)
                po=(vs.reshape((-1,3))[idx]@xf[:3,:3].T+xf[:3,3]).astype(np.float32)
                normal=norm.reshape((-1,3))[loop]@np.linalg.inv(xf[:3,:3])
                normal/=np.maximum(.00001,np.linalg.norm(normal,axis=1)[:,None])
                rgb=np.clip(np.asarray(mat.diffuse_color[:3],dtype=np.float32),0,1)**(1/2.2)
                n=mat.name[4:];mats.add(n)
                params=(mat.metallic,mat.roughness,1 if n in ('Caged bulbs','Tube glass','Amber lens','Signal','P31 CRT','Exit','Letter') else 0,.6 if n in ('Watermarked mineral plaster','Oil paint · hospital turquoise','Dusty concrete','Oxide') else .08)
                parts.append((po,np.int8(np.rint(np.clip(normal,-1,1)*127)),np.uint8(np.rint(rgb*255)),np.uint8(np.rint(np.asarray(params)*255))))
                acc+=nt
            finally:ob.to_mesh_clear()
        if not acc:return
        mi=np.min(np.stack([np.min(row[0],axis=0) for row in parts]),axis=0)
        ma=np.max(np.stack([np.max(row[0],axis=0) for row in parts]),axis=0)
        mid=(mi+ma)*.5;span=float(max(ma-mi)*.50001)
        verts=np.empty(acc*3,dtype=layout)
        i=0
        for po,n,albedo,params in parts:
            k=len(po);block=verts[i:i+k];i+=k
            block['p']=np.rint((po-mid)*32767/span).astype(np.int16);block['n']=n;block['albedo']=albedo;block['params']=params
        meta={**items.get(key,{}),'name':label,'first':len(output)//16,'total':i,'tris':acc,'matrix':np.round(original.T.flatten(),6).tolist(),'c':mid.tolist(),'r':span,'min':mi.tolist(),'max':ma.tolist(),'mats':sorted(mats),'root':center.name if center else ''}
        if center and center.type=='ARMATURE':
            meta['rig']=[[q.name,*q.head_local,*q.tail_local] for q in center.data.bones]
            meta['nominal']=center.get('reference_m')
        pack[key]=meta;output.extend(verts.tobytes())
        print(key,acc,len(parts),flush=True)
    return encode
