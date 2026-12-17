
"""Publish the offline reader. Normal <script> tags let the local reader
open without an HTTP service or cross-origin privileges. No trackers, no URLs."""
from plan import *
from book import *
from webdata import asjs
import shutil,csv,sys
SOURCE=BASE/'src'
AS=OUT/'界面';AS.mkdir(exist_ok=True)
def js(p):return json.loads(p.read_text())
def table(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def rel(p):return str(p.relative_to(OUT))
def bench():
    import numpy as np
    mapping={}
    for tag in ['T1','T2']:
        p=TEMP/'bench'/tag
        meta=js(p/'header.json')
        b=(p/'gpu.bin').read_bytes();nv=meta['nv']
        verts=np.frombuffer(b,'<i2',count=nv*8).reshape(-1,8)[:,:3]
        ids=np.frombuffer(b,'<u4',offset=16*nv)
        psets={}
        for obj,k,c,x,n,scale,clear in meta['parts']:
            psets.setdefault(k,[]).append(verts[ids[x:x+n]].astype(float)/scale+[7.5,5,1.5])
        for k,pts in psets.items():
            v=np.concatenate(pts);a,b=v.min(0),v.max(0)
            mapping[k]=dict(center=list((a+b)/2),extent=list(b-a),triangles=len(v)//3)
    assert len(mapping)==40
    return mapping
def pack():
    from screening import vname
    P=D['04'];A=D['02'];B=D['03'];C=D['05'];R=D['06'];S=D['01']
    vid=[]
    for n,(name,z,t,tech,desc)in enumerate(CUTS,1):
        vid.append(dict(id=n,name=name,zone=z,start=sec(t),clock=t,machine=tech,desc=desc,lane='B'if n==4 else'A',bright=rel(vname(n,'B')),dark=rel(vname(n,'D'))))
    survey=js(P/'场景图/视点.json')
    locations={k:{key:v[key]for key in('id','zone','title','notes','nominal_height','bones','verts')if key in v}for k,v in js(P/'inventory.json').items()}
    tech=js(C/'逻辑接口.json')
    import re
    tech.update(bounds=bench(),drawings=[re.search('<title>(.*?)</title>',f.read_text()).group(1)for f in sorted((C/'电气功能图').glob('E*.svg'))],bom=table(C/'两套详模部件.csv'),samples=table(C/'十秒刚体取样.csv'),plans=table(C/'机械图号索引.csv'),logic=table(C/'桌面状态推演.csv'))
    sound=js(R/'声场/录音与声库.json')
    curves=js(R/'声场/排练声场校验.json')if (R/'声场/排练声场校验.json').is_file()else{}
    for k,v in curves.items():v['wave']=[int(round(x))for x in v['wave']]
    # Normalise the strip for each variation separately; keep the audio unchanged.
    import wave,numpy as np
    for f in sound['fx']:
        f['traces']=[]
        for take in f['takes']:
            with wave.open(str(R/take),'rb')as inp:
                assert inp.getsampwidth()==2
                a=np.abs(np.frombuffer(inp.readframes(inp.getnframes()),'<i2').astype('i'))
            bins=186
            sample=np.pad(a,(0,(-len(a))%bins)).reshape(bins,-1).max(axis=1)
            f['traces'].append(np.rint(100*(sample/max(1,sample.max()))**.65).astype(int).tolist())
    sound['profile']=curves
    sound['cues']={l:dict(fx=table(R/f'声场/{l}_拟音落点.csv'),music=table(R/f'声场/{l}_配乐接点.csv')) for l in 'AB'}
    if (R/'声场/试听包络.json').exists():sound['contour']=js(R/'声场/试听包络.json')
    from spectators import S as seat_review
    stats=dict(notes=seat_review,stats=table(A/'走位/人物间距.csv'),views=table(A/'走位/窗口视线.csv'),cards=table(R/'凭证/印件.csv'),plans=table(B/'图纸索引.csv'),pose=table(S/'随身件与复位.csv'))
    fx=table(A/'声像提示.csv');sound['location']={row['场记']+'_'+row['秒']+'_'+row['声号']:row['主声像位置']for row in fx}
    w=table(B/'表格/05_声场影像环境与观察.csv')
    phys={r['编号']:dict(pos=[float(r[s])/1000. for s in ('Xmm','Ymm','Zmm')],zone=r['区'],type=r['功能'],name=r['说明'])for r in w}
    lights=table(A/'演出灯组.csv')
    beams={r['光位']:dict(pos=[float(r[s])for s in('X','Y','Z')],aim=[float(r['焦点 '+s])for s in('X','Y','Z')],palette=r['色组'])for r in lights}
    lightcue={r['场记']:r['关联光位'].split()for r in table(A/'演出光表.csv')}
    films=js(R/'放映/放映表.json')
    stills=js(R/'放映/摄影分镜.json')
    for k,s in stills.items():s['file']=rel(next((P/'片场照').glob('*_'+k+'_*.jpg')))
    for v in films:v['path']='06_素材/放映/'+v['file']
    contacts=table(S/'换装时间预算.csv')
    archive=dict(vid=vid,rooms=survey,locations=locations,tech=tech,sound=sound,cards=stats,media=films,stills=stills,
                 light=beams,lightcue=lightcue,physical=phys,dress=contacts,
                 photos=[rel(x)for x in sorted((R/'照片').glob('*.png'))])
    asjs(AS/'media.js','Records',archive)
    print('OFFLINE MEDIA',len(survey),len(phys),len(lights),len(films),len(stills),len(tech['samples']))
def index():
    excluded={'目录.js','SHA256SUMS.txt','.DS_Store'}
    paths=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file()or p.name in excluded or p.name.endswith('.blend1')or p.name.startswith('.'):continue
        paths.append([rel(p),p.stat().st_size])
    asjs(AS/'目录.js','Vault',paths)
    print('INDEX',len(paths),sum(t[1]for t in paths))
def publish():
    stitch=TEMP/'audience'/'hem.json'
    if stitch.is_file():
        raw=js(stitch)
        assert len(raw)==144 and all(len(x['bones'])==592 for x in raw)
        asjs(D['04']/'交互'/'灰巾.js','ST12_PASS',raw)
    sources={'index.html':OUT,'全场联排.html':D['02'],'空场踏勘.html':D['04'],'三维图鉴.html':D['04'],'逐人跟场.html':D['04'],'机电推演.html':D['05'],'两版对照.html':D['08'],'听排与录制.html':D['06'],'走位检查.html':D['03']}
    frames=D['08']/'选帧';frames.mkdir(exist_ok=True)
    for i,n in enumerate((163,112,155,156,96,114,161,76),1):
        img=TEMP/'render'/('B'+str(i))/('%04d.jpg'%n)
        if img.is_file():
            from jobmeta import jpg
            (frames/('%02d.jpg'%i)).write_bytes(jpg(img.read_bytes()))
    for path in SOURCE.glob('*.html'):
        if path.name in sources:shutil.copyfile(path,sources[path.name]/path.name)
    for ext in ('*.js','*.css','*.svg'):
        for p in SOURCE.glob(ext):
            if p.name=='volume.js':shutil.copyfile(p,D['04']/'交互'/p.name)
            else:shutil.copyfile(p,AS/p.name)
if __name__=='__main__':
    if 'quick'not in sys.argv:pack()
    publish();index()
