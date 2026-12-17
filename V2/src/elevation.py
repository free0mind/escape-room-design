"""Precision vertical elevations and model plans. All vector strokes derived
from visible features in the exported 3D geometry, referenced to plan space.
The Z-buffer samples only occlusion. A measured point comes from a mesh, not
from its image. Primary dimensions use the analytic datum in plan.py."""
from plan import *
import numpy as np,hashlib,subprocess as sp,struct
from collections import defaultdict
import shapely as sh
from functools import lru_cache
from math import sin,cos,pi
BIND=TEMP/'silhouette'
CACHEDIR=TEMP/'ink'
CACHEDIR.mkdir(exist_ok=True,parents=True)
@lru_cache(None)
def raw(source=None):
    u=source or TEMP/'gpu'
    data=json.loads((u/'header.json').read_text())
    buf=(u/'gpu.bin').read_bytes()
    nv=data['nv']
    xyz=np.frombuffer(buf,dtype='<i2',count=8*nv).reshape(-1,8)[:,:3].astype('f')
    mat=np.frombuffer(buf,dtype=np.uint8,count=16*nv).reshape(-1,16)[:,13]
    idx=np.frombuffer(buf,dtype='<u4',offset=16*nv)
    return data,xyz,mat,idx
def pose(yaw=0,elev=0):
    i=pi/180;y=yaw*i;h=elev*i
    return [(cos(y),sin(y),0),(-sin(y)*sin(h),cos(y)*sin(h),cos(h)),(sin(y)*cos(h),-cos(y)*cos(h),sin(h))]
def batch(ids,axes,base=None,part=None,shifts=None,skip=None,source=None):
    d,verts,mat,tri=raw(source)
    ids=ids.split()if isinstance(ids,str)else list(ids)
    ids=list(dict.fromkeys(ids))
    dat=[]
    r=np.array(axes,dtype='f')
    for k,label,name,offset,n,scale,clear in d['parts']:
        if k not in ids or clear or name in ['LOC-J2-Gate','LOC-J2-White'] or skip and label in skip:continue
        if part and not part(k,label,name):continue
        idx=tri[offset:offset+n]
        pts=verts[idx]/scale+np.array([7.5,5.,1.5],dtype='f')
        if shifts:
            xyz=shifts.get(label,shifts.get(k))
            if xyz is not None:
                if callable(xyz):pts=xyz(pts)
                else:pts+=np.array(xyz,dtype='f')
        if base is not None:pts-=np.array(base,dtype='f')
        b=np.empty((len(idx)//3,11),dtype='f');b[:,:9]=(pts@r.T).reshape(-1,9)
        b[:,9]=mat[idx[::3]]
        b[:,10]=ids.index(k)
        dat.append(b)
    return ids,np.concatenate(dat,axis=0)
def visible(ids,axes,base=None,window=None,ppm=800,short=1.56,tolerance=.97,**kw):
    ids,mesh=batch(ids,axes,base,**kw)
    if window is None:
        v=mesh[:,:9].reshape(-1,3)
        window=(*np.min(v[:,:2],axis=0)-.042,*np.max(v[:,:2],axis=0)+.042)
    points=struct.pack('<i6f',len(mesh),*window,ppm,short)+mesh.tobytes()
    tok=hashlib.sha256(points+str([tolerance,ids,BIND.stat().st_mtime]).encode()).hexdigest()[:24]
    savepath=CACHEDIR/(tok+'.json')
    if savepath.exists():return json.loads(savepath.read_text())
    f=sp.check_output([str(BIND)],input=points)
    segments=np.frombuffer(f,dtype='f').reshape(-1,6)
    out=[]
    for i,k in enumerate(ids):
        s=segments[segments[:,5]==i]
        if not len(s):continue
        for w in (1,2):
            a=s[s[:,4]==w]
            if not len(a):continue
            b=np.round(a[:,:4].reshape(-1,2,2).astype(float),5)
            # Collapse collinear fragments and very short bevels. Exact ends
            # are kept at the shared corners of visible edges.
            chain=sh.line_merge(sh.multilinestrings(sh.linestrings(b)))
            polys=sh.simplify(chain,tolerance/ppm,preserve_topology=False)
            for o in sh.get_parts(polys):
                if len(o.coords)<2:continue
                if len(o.coords)<3 and o.length<1.08*short/ppm:continue
                out.append((k,w,list(o.coords)))
    savepath.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
    return out
def linework(a,ids,axes=None,offset=(0,0),ppm=730,base=None,window=None,weight=1,layer=None,basic=False,**kw):
    from draft import col,INK,STEEL,MUTED,DUSK
    if axes==None:axes=pose(0,90)
    pieces=visible(ids,axes,base,ppm=ppm,window=window,**kw)
    for k,w,pts in pieces:
        h=layer or ('S-EQUIP' if k.startswith('J')else 'S-BED'if k.startswith(('ST-','T1','T2'))else 'P-CAST'if k in ('U','V','M','L','N')else 'A-PART'if k.startswith('OP-')else 'S-PROP')
        c=(INK if w==2 else MUTED)if basic or h in ['S-PROP','A-PART']else col(h)
        if not layer:h=h+('-OUT'if w==2 else '-IN')
        a.L([(u+offset[0],v+offset[1])for u,v in pts],h,(.221 if w==2 else .116)*weight,c)
    return len(pieces)
if __name__=='__main__':
    test=visible('E02 E03 E01 E05 E04 E06',pose(0,90))
    print(len(test),'edges')
