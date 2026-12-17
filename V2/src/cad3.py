"""CAD mesh assembly at real size, centred on the same XY grid as the plans.
Keep a named BLOCK and a true insertion transform for each of the 180 models
and every environmental assembly. No graphics file is referenced at runtime.
"""
from draft import *
from elevation import raw
from ezdxf.entities.mesh import MeshData
import numpy as np
from collections import defaultdict
import sys,gc
MASTER=D['03']/'AX3_native_mesh.dxf'
def layer3(k):
    for p,c,n in [
        ('BASE',8,'00-DATUM'),('FL-',8,'01-FLOOR'),('RF-',9,'97-ROOF'),('PIP-',5,'96-OVERHEAD'),('LP-',31,'95-LAMP'),
        ('WL-',7,'02-WALL'),('OP-V',4,'03-WINDOW'),('OP-G',4,'04-PASSAGE'),('OP-D',3,'05-EXIT'),('OP-',6,'06-BACK'),
        ('DR-',30,'07-CURTAIN'),('ST-',4,'08-FIXED'),('T1',1,'09-T1'),('T2',1,'10-T2'),('J',30,'11-STAGE')]:
        if k.startswith(p):return c,n
    if len(k)==1:return 6,'94-CAST'
    return 34,'12-SCENE-'+geom[k]['chapter']
def build():
    head,xyz,mtl,tri=raw()
    d=drawing()
    for layer in list(d.layers):
        if not layer.dxf.name in ['Defpoints','0']:d.layers.remove(layer.dxf.name)
    d.appids.add('ST12')
    m=d.modelspace()
    d.header['$INSBASE']=(0,0,0)
    groups=defaultdict(list)
    for k,label,name,b,n,sc,clear in head['parts']:
        groups[k].append((name,b,n,sc,clear))
    registry=[]
    for j,(k,vals) in enumerate(groups.items()):
        info=head['objects'][k]
        aci,nm=layer3(k)
        layer='3D-'+nm
        if layer not in d.layers:
            l=d.layers.new(layer,dxfattribs={'color':aci})
            if nm[:2] in ('94','95','96','97'):l.off()
        block=d.blocks.new('ST12-'+k)
        anchor=np.round(np.array(info['anchor']),5)
        yaw=round(info['yaw'],4)
        t=radians(yaw)
        iv=np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
        nfaces=0;nv=0
        for name,b,n,sc,clear in vals:
            ids=tri[b:b+n]
            points=xyz[ids].astype(float)/sc+[7.5,5.,1.5]
            if name in head['sheet']:
                z0=head['sheet'][name][2];points[:,2]=z0+(points[:,2]-z0)*.007
            flat=np.round((points-anchor)@iv*1000,3)
            v,f=np.unique(flat,axis=0,return_inverse=True)
            f=f.reshape(-1,3)
            # Do not emit invalid triangulations where submillimetre seams weld.
            distinct=np.all(np.diff(np.sort(f,axis=1),axis=1)>0,axis=1)
            tri0=f[distinct]
            if not len(tri0):continue
            mesh=block.add_mesh(dxfattribs={'layer':'0','color':153 if clear else 0,'subdivision_levels':0})
            q=MeshData(mesh);q.vertices=v.tolist();q.faces=tri0.tolist();mesh.set_data(q)
            if name:mesh.set_xdata('ST12',[(1000,name)])
            nv+=len(v);nfaces+=len(tri0)
        ref=m.add_blockref('ST12-'+k,tuple(anchor*1000),dxfattribs={'layer':layer,'rotation':yaw})
        ref.set_xdata('ST12',[(1000,k),(1000,info['title']),(1000,'02')])
        registry.append([k,info['title'],layer,ref.dxf.name,*np.round(anchor*1000,3).tolist(),yaw,nv,nfaces,'OFF'if d.layers.get(layer).is_off()else'ON'])
    d.set_modelspace_vport(height=12600,center=(7500,5000))
    d.header['$LIMMIN']=(-800,-800);d.header['$LIMMAX']=(15800,10800)
    d.saveas(MASTER)
    csvfile(D['03']/'表格/08_立体图块.csv','ID 名称 层 块 Xmm Ymm Zmm 角度 顶点 细分前面数 默认图层'.split(),registry)
    print('CAD3',len(registry),sum(r[-2]for r in registry),MASTER.stat().st_size,flush=True)
    assert MASTER.stat().st_size<95e6
def validate():
    d=ezdxf.readfile(MASTER)
    m=d.modelspace();b=m.query('INSERT')
    assert len(b)==len(raw()[0]['objects'])
    a=d.audit();assert not a.errors
    total=0;emax=0;bounds={}
    inventory=json.loads((D['04']/'inventory.json').read_text())
    for r in b:
        k=r.dxf.name[5:]
        assert k in raw()[0]['objects']
        block=d.blocks.get(r.dxf.name)
        assert len(block)
        t=radians(r.dxf.rotation)
        iv=np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
        ext=[]
        for z in block:
            assert z.dxftype()=='MESH'
            pts=z.vertices.values
            j=np.array(pts).reshape(-1,3)@iv.T+np.array(r.dxf.insert)
            ext.extend([j.min(0),j.max(0)])
            assert np.isfinite(j).all()
            total+=len(z.faces)
        if k in inventory:
            dmm=np.array([np.min(ext,axis=0),np.max(ext,axis=0)])-np.array(inventory[k]['bbox'])*1000
            bounds[k]=float(np.abs(dmm).max())
            assert bounds[k]<.55,(k,dmm)
        if k in geom:emax=max(emax,math.dist([v*1000 for v in geom[k]['anchor']],r.dxf.insert))
    assert emax<.01 and len(bounds)==len(inventory)
    out=dict(meshes=len(b),blocks=len(b),faces=total,repaired=len(a.fixes),unit=d.units,anchor_error_mm=emax,extents_checked=len(bounds),bbox_error_mm=max(bounds.values()),bytes=MASTER.stat().st_size)
    savej(TEMP/'cad3.json',out)
    print('readback',out)
if __name__=='__main__':
    if 'check'not in sys.argv:build()
    gc.collect()
    validate()
