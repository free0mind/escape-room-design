"""Operational camera survey. Build offline from the actual shipped meshes.
No path or light generated here controls the real show or its mechanisms.
Run the normal portal publisher afterwards to refresh the directory.
"""
from plan import *
import numpy as np,cv2 as cv,base64,gzip,subprocess,struct,io,hashlib,collections,csv
from PIL import Image
cv.setNumThreads(1)
P=D['04']
source=P/'交互'
folder=TEMP/'scout'
folder.mkdir(parents=True,exist_ok=True)
S=50
width,height=S*15,S*10
SIDE=256
# hue is warm versus cool. Each point is below its actual luminaire.
ROOM_POWER={
 'H':(4.5,2.87,1.58),'X':(2.1,3.21,3.52),'W':(2.55,3.08,2.47),
 'A':(4.31,1.62,.73),'B':(1.76,3.45,3.47),'C':(3.61,2.63,1.77),
 'F':(2.48,1.38,.91),'K':(3.76,2.14,1.44),'T':(4.17,2.69,1.61),
 'R':(2.86,2.38,1.76),'E':(3.94,2.99,1.94)}
# accent / colour / range. These extra practicals belong to the inspection
# rig. The rehearsal playback and the CAD light schedule remain independent.
ACCENT=[
 ('W2',(5.94,3.89,2.21),(1.34,1.96,1.93),2.95),
 ('R2',(9.94,4.56,2.11),(2.11,.63,.24),2.62),
 ('A2',(2.41,9.45,1.78),(1.91,1.28,.97),2.76),
 ('B2',(11.34,9.06,2.05),(.63,1.13,1.24),2.65),
 ('E2',(6.09,5.93,1.66),(.99,.64,.36),1.99),
 ('X2',(7.85,4.22,2.24),(.64,1.19,1.51),2.51),
 ('H2',(2.81,3.88,2.06),(1.82,.82,.43),2.98)]
# point of departure, eye height and visual target. XY snapped into the
# connected part of the empty audience floor, independently from the cast.
GUIDES=[
 ('H','候车室','衣架后面',(3.83,.53,1.55),(1.78,2.94,1.37)),
 ('F','风斗','两道门错开',(5.21,.91,1.58),(5.81,2.42,1.37)),
 ('X','升降井','砌死的井口',(7.29,1.63,1.51),(7.94,3.54,1.46)),
 ('W','西折廊','转角藏住的门',(5.24,4.14,1.6),(1.51,5.31,1.29)),
 ('E','值班厅','昨夜的电话',(6.61,6.41,1.45),(5.98,5.43,.954)),
 ('A','洗印室','放映机与底片',(1.71,7.63,1.41),(1.37,9.51,1.14)),
 ('B','隔离病房','空枕头',(12.48,7.53,1.46),(11.76,9.05,.965)),
 ('R','东岔廊','两端换向',(10.02,4.59,1.54),(13.54,6.07,1.33)),
 ('C','放映厅','窗里还有一间房',(11.87,3.22,1.47),(13.98,2.32,1.34))]
def compact(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def b64(a):return base64.b64encode(a).decode('ascii')
def zipped(a):return b64(gzip.compress(a,compresslevel=6,mtime=0))
def area(m):
    return '{} × {} / {:.3f} ㎡'.format(m.shape[1],m.shape[0],np.count_nonzero(m)/(S*S))
def model():
    gfile=source/'geometry.js'
    h=json.loads(gfile.read_text().split('=',1)[1].strip().rstrip(';'))
    b=gzip.decompress(base64.b64decode(h.pop('assetPayload')))
    n=h['nv']
    assert len(b)==16*n+4*h['ni']
    v=np.frombuffer(b,dtype='<i2',count=8*n).reshape(n,8)[:,:3].astype('f')
    m=np.frombuffer(b,dtype='u1',count=16*n).reshape(n,16)[:,13]
    faces=np.frombuffer(b,dtype='<u4',offset=16*n)
    obstacles=np.zeros((height,width),dtype=np.uint8)
    shades=[];lookup={};flaps={}
    objects=h['objects']
    allowed=set()
    for k,name,ch,start,count,prec,glass in h['parts']:
        ob=objects[k]
        if k in h['bones'] or k.startswith('DK')or ob.get('shelf')or ch in h['sheet']:continue
        allowed.add(k)
        ids=faces[start:start+count].reshape(-1,3)
        if k in ('H17','A20','A15','B06','B07','H19'):
            lookup[k]=[h['materials'][i]['name']for i in np.unique(m[ids])]
        verts=v[ids]/prec+np.array(h['origin'],'f')
        if k in ('DR-G3','DR-G4'):
            # Gather each cloth panel at its own jamb, leaving the opening clear.
            xx=verts[:,:,0]
            anchor=xx.min()if xx.mean()<ob['anchor'][0]else xx.max()
            scale=.086
            xx[:]=(xx-anchor)*scale+anchor
            flaps[name]=[round(float(anchor),6),scale]
        if not glass and not k.startswith('LP-'):shades.append(verts)
        if k.startswith(('RF-','FL-','LP-','PIP-')):continue
        hit=verts[(verts[:,:,2].max(1)>.093)&(verts[:,:,2].min(1)<1.955)]
        xy=np.ascontiguousarray(np.rint(hit[:,:,:2]*S).astype('i4'))
        for tri in xy:cv.fillConvexPoly(obstacles,tri,1)
    assert len(flaps)==4 and len(allowed)>230
    for k,name in gaps.items():
        if name['kind']!='g':
            a,b=[tuple(np.rint(np.array(name[key])*S).astype(int))for key in ('a','b')]
            cv.line(obstacles,a,b,1,5)
    for w in walls:
        a,b=[tuple(np.rint(np.array(w[key])*S).astype(int))for key in ('a','b')]
        cv.line(obstacles,a,b,1,round(w['t']*S))
    cv.rectangle(obstacles,(0,0),(width-1,height-1),1,3)
    cv.imwrite(str(folder/'barriers.png'),np.flipud(236-200*obstacles))
    clear=cv.distanceTransform(1-obstacles,cv.DIST_L2,cv.DIST_MASK_PRECISE)
    floor=(clear>=.205*S).astype('u1')
    n,lab,stat,cent=cv.connectedComponentsWithStats(floor,4)
    print('compartments',sorted(stat[1:,4],reverse=True)[:8])
    keep=lab==np.argmax(stat[1:,4])+1
    free=np.where(keep,np.minimum(100,np.rint(clear*2)),0).astype('u1')
    mask=free>0
    guide=[]
    y,x=np.nonzero(free>=31)
    pic=np.where(obstacles,39,np.where(mask,177,89)).astype('u1')
    pic=cv.cvtColor(pic,cv.COLOR_GRAY2BGR)
    for k,name,title,eye,target in GUIDES:
        score=((x/S-eye[0])**2+(y/S-eye[1])**2)
        ind=np.argmin(score)
        xy=(int(x[ind]),int(y[ind]))
        aim=[round(x[ind]/S,2),round(y[ind]/S,2),eye[2]]
        print(k,aim,round(float(math.sqrt(score[ind])),3),'m moved')
        guide.append([k,name,title,aim,target])
        cv.circle(pic,xy,7,(41,114,249),-1)
        cv.line(pic,xy,tuple(np.rint(np.array(target[:2])*S).astype(int)),(41,114,249),2)
    cv.imwrite(str(folder/'path.png'),np.flipud(pic))
    print(area(free),len(allowed))
    lamps=[]
    for k,c in ROOM_POWER.items():
        x0,y0,z0=objects['LP-'+k]['anchor']
        lamps.append(('LP-'+k,(x0,y0,round(z0-.172,4)),c,4.72 if k not in 'FR'else 3.7))
    lamps+=ACCENT
    cover=art(lookup,h)
    return (dict(width=width,height=height,s=S,depth=SIDE,spots=guide,doors=flaps,lamps=lamps,
              keyart=cover,free=zipped(free.tobytes()),shell=zipped(np.packbits(obstacles).tobytes()),
              zones={k:z[1]for k,z in ZONES.items()},objects=sorted(allowed),sha256=hashlib.sha256(gfile.read_bytes()).hexdigest()),
             np.vstack(shades).astype('<f4'))
def art(lookup,h):
    # Bring the six late paper substitutions in the main .blend into this page.
    m={v['name']:i for i,v in enumerate(h['materials'])}
    out={}
    for k,(base,tag) in dict(H17=('sign06','P19'),A20=('sign03','P20'),H19=('page1','P07'),A15=('page2','P04'),B06=('page1','P01'),B07=('photo','1990')).items():
        if 'finish.'+tag in lookup[k]:continue
        assert base in lookup[k],(k,lookup[k])
        dest=P/'贴图'/(tag+('.png'if tag=='1990'else'.jpg'))
        with Image.open(dest)as im:
            a=im.convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
            f=io.BytesIO();a.save(f,'JPEG',quality=93,subsampling=0,optimize=True)
        out[k]=[m[base],tag,'data:image/jpeg;base64,'+b64(f.getvalue())]
    return out
def depth(data,tris):
    cfg=folder/'lamps.bin';exe=folder/'lamps';out=folder/'depth.bin'
    sources=[Path(__file__).with_name(f)for f in ('lamps.cpp','contactlight.cpp')]
    src=sources[0]
    with cfg.open('wb')as f:
        f.write(struct.pack('<3i',len(tris),len(data['lamps']),SIDE))
        f.write(np.array([row[1]for row in data['lamps']],dtype='<f4').tobytes())
        f.write(tris.tobytes())
    subprocess.run(['c++','-std=c++17','-O3',str(src),'-o',str(exe)],check=True)
    subprocess.run([str(exe),str(cfg),str(out)],check=True)
    atlas=np.fromfile(out,dtype='<u2').reshape(-1,6,SIDE,SIDE)
    for r,cube in zip(data['lamps'],atlas):
        print(r[0],'distances',np.round(np.percentile(cube,[1,25,50,95])/4096,2).tolist())
    data['shadow']=zipped(atlas.tobytes())
    print('depth',len(data['shadow']))
if __name__=='__main__':
    result,occluders=model()
    if 'test' not in sys.argv:
        depth(result,occluders)
        file=source/'踏勘.js'
        file.write_text('window.StationScout='+compact(result)+';\n')
        print(file.name,file.stat().st_size)
