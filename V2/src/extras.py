
"""Offline baked contact shading for 52 small supplemental models.
For this bake only, uniformly scale and separate the pieces in a virtual grid."""
import numpy as np,subprocess as sp
from plan import *
d=TEMP/'gpu/desk'
def schedule():
    h=json.loads((d/'header.json').read_text())
    data=bytearray((d/'ao.f32').read_bytes())
    a=np.frombuffer(data,dtype='<f4',count=h['nv']*7).reshape(-1,7)
    for k,z in enumerate(h['objects'].values()):
        i,n,_,_=z['range']
        a[i:i+n,:3]=(a[i:i+n,:3]-[7.5,5.,1.5])*1.256/max(z['size'])+[k%8*2,4+k//8*2,4]
        a[i:i+n,6]=2
    (d/'study.f32').write_bytes(data)
    sp.run([str(d.parent/'contact'),str(h['nv']),str(h['ni']),str(d/'study.f32'),str(d/'contact.u8')],check=True)
def combine(h,b,d=d):
    meta=json.loads((d/'header.json').read_text())
    n=meta['nv'];g=(d/'gpu.bin').read_bytes()
    vv=bytearray(g[:16*n]);ix=np.frombuffer(g,dtype='<u4',offset=16*n)
    src=(d/'contact.u8').read_bytes()[:n] if (d/'contact.u8').is_file()else bytes([245])*n
    vv[15::16]=src
    lut=[]
    for row in meta['materials']:
        for k in ['tex','height']:
            if row[k]>=0:
                layer=meta['tex'][row[k]]
                if layer not in h['tex']:h['tex'].append(layer)
                row[k]=h['tex'].index(layer)
        found=next((j for j,m in enumerate(h['materials'])if m['name']==row['name']),None)
        if found is None:
            row['i']=found=len(h['materials']);h['materials'].append(row)
        else:assert h['materials'][found]==dict(row,i=found),(row,h['materials'][found])
        lut.append(found)
    assert len(h['materials'])<256
    vv[13::16]=bytes(lut[v] for v in vv[13::16])
    nv=h['nv'];ni=h['ni']
    b=b[:16*nv]+vv+b[16*nv:]+(ix+nv).tobytes()
    assert len(b)==16*(nv+n)+4*(ni+len(ix))
    h['nv']+=n;h['ni']+=len(ix)
    for oid,q in meta['objects'].items():
        assert oid not in h['objects']
        q['range'][0]+=nv;q['range'][2]+=ni
        h['objects'][oid]=q
    for z in meta['parts']:
        z[3]+=ni;h['parts'].append(z)
    print('Extended totals',len(h['objects']),h['ni']//3,'materials',len(h['materials']),'textures',len(h['tex']))
    return b
if __name__=='__main__':schedule()
