"""Small, single-file WebGL walkthrough for partner reviews.
Retain actual triangles, bone poses and contact data. Remove rehearsal-only
matrices, guest mesh and mechanical test stands. Recode the texture array
at the display resolution. Reversible planar deltas for vertex attributes.
"""
from plan import *
import struct,hashlib,re,gzip,base64,io,shutil,os
import numpy as np
from PIL import Image
from collections import Counter
Q=TEMP/'kit';Q.mkdir(exist_ok=True,parents=True)
P=D['04'];src=BASE/'src';destination=BASE/'合作演示'
target='十二号站_随身看景.html'
def data(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
def u(a):return base64.b64encode(a).decode()
def compact(q):return json.dumps(q,ensure_ascii=False,separators=(',',':'))
def zipit(z):return u(gzip.compress(z,compresslevel=6,mtime=0))
def raw(q):return gzip.decompress(base64.b64decode(q))
def image(b,w=512,quality=84):
    digest=hashlib.sha256(b+struct.pack('<II',w,quality)).hexdigest()
    cache=Q/(digest+'.webp')
    if not cache.exists():
        with Image.open(io.BytesIO(b))as a:
            a=a.convert('RGB');a.thumbnail((w,w),Image.Resampling.LANCZOS)
            a.save(cache,format='WEBP',method=5,quality=quality)
    return 'data:image/webp;base64,'+u(cache.read_bytes())
def mesh():
    h=data(P/'交互/geometry.js')
    buf=raw(h.pop('assetPayload'));motion=raw(h.pop('motionPayload'))
    v=np.frombuffer(buf,'u1',h['nv']*16).reshape(-1,16)
    ix=np.frombuffer(buf,'<u4',offset=h['nv']*16)
    drop={'G','DKT1','DKT2'}
    use=np.ones(h['nv'],bool);shown=np.ones(h['ni'],bool)
    for k in drop:
        a,n,j,q=h['objects'].pop(k)['range']
        use[a:a+n]=False;shown[j:j+q]=False
    h['parts']=[p for p in h['parts']if p[0]not in drop]
    light=np.cumsum(use,dtype='<u4')-np.uint32(1)
    pos=np.cumsum(shown,dtype='<u4')-np.uint32(1)
    for part in h['parts']:
        assert shown[part[3]:part[3]+part[4]].all()
        part[3]=int(pos[part[3]])
    for k,t in h['objects'].items():
        a,n,j,q=t.pop('range')
        if not n:continue
        assert use[a:a+n].all()and shown[j:j+q].all()
        if 'file'in t:
            # Only the in-page object selector consumes this flag.
            t['file']=True
        for field in ['notes','bbox','calls','shots','anchorRaw']:
            t.pop(field,None)
    assert sum(bool(q.get('file')) for q in h['objects'].values())==232
    assert use[ix[shown]].all()
    v=np.ascontiguousarray(v[use]);ix=light[ix[shown]]
    h['nv']=len(v);h['ni']=len(ix);assert sum(i[4]for i in h['parts'])==len(ix)
    # Retain only the solo character animation channels.
    buf=bytearray()
    for k in ['G']:
        h['bones'].pop(k);h['anim'].pop(k)
    for k,acts in h['anim'].items():
        for a,(i,n) in list(acts.items()):
            acts[a][0]=len(buf)//4
            buf.extend(motion[4*i:4*(i+n*592)])
    h['motionPayload']=zipit(bytes(buf))
    for k in ['survey','frames','rack','partsIndex','baseCount']:h.pop(k)
    h['motion']={}
    # Keep triangle order and all 16 attributes. Give neighbouring corners
    # successive vertex ids, so repeated edges remain short signed deltas.
    first=np.full(len(v),len(ix),dtype='<u4')
    np.minimum.at(first,ix,np.arange(len(ix),dtype='<u4'))
    order=np.argsort(first,kind='stable').astype('<u4')
    to=np.zeros(len(v),dtype='<u4');to[order]=np.arange(len(v),dtype='<u4')
    newv=v[order];newix=to[ix]
    for j in range(0,len(ix),120000):
        q=slice(j,j+120000)
        assert np.array_equal(v[ix[q]],newv[newix[q]])
    v=newv;ix=newix
    # Delta-encode the first five short fields and run-length-friendly bytes.
    v16=v.view('<u2').reshape(-1,8)
    diff=np.empty_like(v)
    diff.view('<u2').reshape(-1,8)[0,:5]=v16[0,:5]
    diff.view('<u2').reshape(-1,8)[1:,:5]=v16[1:,:5]-v16[:-1,:5]
    diff[:,10:]=v[:,10:]
    im=np.empty_like(ix);im[0]=ix[0];im[1:]=ix[1:]-ix[:-1]
    # Zigzag map signed differences. Small jumps stay in the first bytes.
    im=(im<<1)^(im.view('<i4')>>31).view('<u4')
    rawgeo=v.tobytes()+ix.tobytes()
    h['integrity']=hashlib.sha256(rawgeo).hexdigest()
    h['assetPayload']=zipit(diff.T.tobytes()+im.view('u1').reshape(-1,4).T.tobytes())
    print('MESH',h['nv'],h['ni']//3,len(h['assetPayload']),len(h['motionPayload']),flush=True)
    return h
def prepare():
    t=data(P/'交互/surfaces.js');h=mesh()
    local=[image(base64.b64decode(v.split(',')[1]),512,89 if not name.endswith('_h.jpg')else 80) for v,name in zip(t,h['tex'])]
    assert len(local)==len(t)==len(h['tex'])
    print('MAPS',len(local),sum(map(len,local)),flush=True)
    banner=compact(h)
    (Q/'data.inc').write_text('window.StationGeo='+banner+';window.StationTex='+compact(local)+';')
    savej(Q/'proof.json',dict(nv=h['nv'],ni=h['ni'],raw=h['integrity'],faces={k:v['tris']for k,v in h['objects'].items() if v.get('file')}))
if __name__=='__main__'and 'prepare'in sys.argv:prepare()

def code(f):return (src/f).read_text()
def bundle(dest):
    h=code('空场踏勘.html')
    header=h[:h.index('<script src=')]
    symbol=code('sign.svg').encode()
    header=header.replace('../界面/sign.svg','data:image/svg+xml;base64,'+u(symbol))
    header=re.sub(r'<link rel="stylesheet"[^>]+>','',header)
    header=header.replace('空场踏勘','随身看景').replace('SET SURVEY','FIELD KIT')
    header=header.replace('href="../index.html#stage"','href="#hall"')
    header=header.replace('title="返回总览"','title="十二号站"')
    header=re.sub('<nav>.*?</nav>','<nav><button class="pack-open" disabled>人物与道具 <b>232 ↗</b></button></nav>',header)
    header=header.replace('场景图/01_候车室_检视.jpg',image((P/'场景图/01_候车室_检视.jpg').read_bytes(),1056,73))
    header=re.sub(r'<a href="空场摄影_60秒.mp4".*?</a>','<small>单页离线版　/　请用支持 WebGL 2 的浏览器打开</small>',header)
    header=re.sub(r'<a href="\.\./08_预演/.*?</a>','完整版的玩家预演。',header)
    header=header.replace('href="三维图鉴.html" target="_blank" rel="noopener"','href="#cabinet"')
    header=header.replace('另开图鉴旋转检查','在本页旋转检查')
    header=header.replace('点墙上的物件','点右上角「人物与道具」浏览全部 232 件。点墙上的物件')
    header=header.replace('<span>点地行走</span>','<button class="pack-open" disabled>人物与道具 ↗</button>')
    css='\n'.join(code(t) for t in ('common.css','scout.css','cabinet_style.inc'))
    header=header.replace('</head>','<style>'+css+'</style></head>')
    header+=code('cabinet.inc')
    v=code('volume.js').replace("const where=new URL('.',document.currentScript.src).href;","const where='';")
    v=v.replace('expand(h.assetPayload)','expand(h.assetPayload).then(data=>unpackKit(h,data))')
    s=code('scout.js')
    s=s.replace('if(!ready||error||!mount.clientWidth','if(window.StationPocketOpen||!ready||error||!mount.clientWidth')
    s=s.replace("if(!ready||e.ctrlKey","if(window.StationPocketOpen||!ready||e.ctrlKey")
    s=s.replace("more.href='三维图鉴.html#id='+encodeURIComponent(id)","more.href='#cabinet'")
    s=s.replace("if(!ready||error||document.hidden)return;","if(!ready||error||document.hidden||window.StationPocketOpen)return;")
    scripts=[code('pocket_decode.inc'),(Q/'data.inc').read_text(),(P/'交互/关节.js').read_text(),
             (P/'交互/踏勘.js').read_text(),code('scoutlight.js'),v,s,code('drawer.inc')]
    assert all('</script' not in z.lower()for z in scripts)
    out=header+'\n'.join('<script>'+c+'</script>'for c in scripts)+'\n</body></html>\n'
    assert not re.findall(r'\b(?:href|src)="(?!data:|#)[^"]+"',header)
    assert not '<script src' in out
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(out)
    print(dest.name,dest.stat().st_size)
    assert dest.stat().st_size<22_000_000
if __name__=='__main__' and ('page'in sys.argv or 'publish'in sys.argv):
    bundle(Q/target)
    if 'publish'in sys.argv:
        destination.mkdir(exist_ok=True);shutil.copyfile(Q/target,destination/target)
