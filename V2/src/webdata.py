"""Self-contained, local file friendly (no network/fetch) reusable viewer bank."""
from plan import *
import gzip,base64,mimetypes
from book import *
from troupe import *
GR=TEMP/'gpu';P=D['04'];Y=P/'交互';Y.mkdir(exist_ok=True)
def asjs(path,name,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text('window.'+name+'='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
def udata(p):
    fn=Path(p)
    return 'data:'+mimetypes.guess_type(str(p))[0]+';base64,'+base64.b64encode(fn.read_bytes()).decode()
def pack(b):
    return base64.b64encode(gzip.compress(b,compresslevel=6,mtime=0)).decode()
def technical(h,b,poses):
    import numpy as np
    aux=TEMP/'bench'
    h['partsIndex']={}
    h['rack']={}
    h['baseCount']=h['ni']//3
    for tag in ['T1','T2']:
        p=aux/tag
        meta=json.loads((p/'header.json').read_text())
        n=meta['nv'];g=(p/'gpu.bin').read_bytes()
        vv=bytearray(g[:16*n]);ix=np.frombuffer(g,dtype='<u4',offset=16*n)
        lut=[]
        for row in meta['materials']:
            for k in ['tex','height']:
                if row[k]>=0:row[k]=h['tex'].index(meta['tex'][row[k]])
            found=next((j for j,m in enumerate(h['materials'])if m['name']==row['name']),None)
            if found==None:
                row['i']=found=len(h['materials']);h['materials'].append(row)
            lut.append(found)
        assert len(h['materials'])<256
        vv[13::16]=bytes(lut[v] for v in vv[13::16])
        nv=h['nv'];ni=h['ni']
        b=b[:16*nv]+vv+b[16*nv:]+(ix+nv).tobytes()
        assert len(b)==16*(nv+n)+4*(ni+len(ix))
        h['nv']+=n;h['ni']+=len(ix)
        oid='DK'+tag
        q=meta['objects'][oid];q['file']='../05_机电/机电演示_'+tag+'.blend'
        q.update(range=[nv,n,ni,len(ix)],size=[2.025,1.07,1.43],target=[7.5,5,.62],tris=len(ix)//3)
        h['objects'][oid]=q
        for z in meta['parts']:
            z[3]+=ni;h['parts'].append(z)
        h['partsIndex'].update(meta['pieces'])
        buf=(p/'poses.f32').read_bytes()
        assert len(buf)==len(meta['pieces'])*481*16*4
        for i,k in enumerate(sorted(meta['pieces'])):h['rack']['RK-'+k]=len(poses)//4+i*481*16
        poses+=buf
    return b,poses
def models(study=None):
    h=json.loads((GR/'header.json').read_text());b=bytearray((GR/'gpu.bin').read_bytes())
    vert=h['nv'];assert len(b)==vert*16+h['ni']*4
    u=(GR/'sky.u8').read_bytes();assert len(u)==vert+540000
    b[15:16*vert:16]=u[:vert]
    a=json.loads((P/'inventory.json').read_text())
    for k,v in a.items():
        g=h['objects'][k]
        for key in ['bbox','file','tris','verts','bones','notes','nominal_height']:
            if key in v:g[key]=v[key]
        g['size']=[j-i for i,j in zip(*v['bbox'])]
        g['target']=[(i+j)*.5 for i,j in zip(*v['bbox'])]
    h['survey']=json.loads((P/'场景图/视点.json').read_text())
    h['frames']=CUTS
    f=GR/'poses.f32'
    b,poses=technical(h,b,f.read_bytes())
    from extras import combine
    b=combine(h,b)
    if study is None:study=TEMP/'gpu/players'
    if (study/'G.npz').exists():
        b=combine(h,b,study)
        meta=json.loads((study/'header.json').read_text())
        h['objects']['G'].update(bbox=[[-.292,-.236,0],[.292,.180,1.713]],size=[.584,.416,1.713],target=[0,0,.872],file='实习生_视线标样.blend',shelf=True)
        h['bones']['G']=meta['bones']['G']
        h['anim']={}
        import numpy as np
        for k in 'GVNLMU':
            z=np.load(study/(k+'.npz'));h['anim'][k]={}
            for act,seq in z.items():
                assert seq.shape[1:]==(37,4,4)
                assert np.isfinite(seq).all()
                h['anim'][k][act]=[len(poses)//4,len(seq)]
                poses+=seq.astype('<f4').tobytes()
    from finishcards import update
    b=bytearray(b);update(h,b)
    types=['asset','motion','shadow']
    for k,r in zip(types,(b,poses,u[vert:])):h[k+'Payload']=pack(r)
    asjs(Y/'geometry.js','StationGeo',h)
    asjs(Y/'surfaces.js','StationTex',[udata(P/'贴图'/f)for f in h['tex']])
    print('OFFLINE BANK',[(p.name,round(p.stat().st_size/1e6,2))for p in Y.glob('*.js')])
def run():
    h=get();a=json.loads((D['02']/'走位/轨迹.json').read_text())
    h['plot']={k:v for k,v in a.items()if k in ('paths','team','stats','view')}
    h['plot'].update(json.loads((D['02']/'走位/视线与朝向.json').read_text()))
    extra=TEMP/'deltas.json'
    if extra.is_file():h['editions']=json.loads(extra.read_text())
    h.update(polys=ZONES,cx=centres,seats=seats,barriers=walls,portals=gaps)
    h['pivots']={k:{x:v[x]for x in ('title','zone','anchor','low','file','yaw','chapter','tris','bbox','category')}for k,v in assets().items()}
    for name in ['手持与替件','片场道具']:
        for k,z in json.loads((P/(name+'.json')).read_text()).items():
            h['pivots'][k]={i:z.get(i)for i in ('title','zone','anchor','file','yaw','tris','bbox','category','notes','calls','shots','verts')}
            h['pivots'][k].update(shelf=True)
    h['contacts']=json.loads((D['01']/'取放与触点.json').read_text())['editions']
    asjs(D['02']/'production.js','StationBook',h)
if __name__=='__main__':
    if 'data'not in sys.argv[1:]:models()
    run()
