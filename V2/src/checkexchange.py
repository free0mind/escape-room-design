"""Decode the actual GLB files and compare rest, animated skin, camera and prop
coordinates with the master samples. No Blender or JS runtime required.
"""
from exchange import GP,DEST,FILES,js,TEMP,Bank
import json,struct,csv
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
basis=np.array([[1.,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]])
center=np.array([7.5,5.,0.])
def shift(t):
    a=np.eye(4);a[:3,3]=t;return a
def dev(M,N):
    # Bound displacement for each axis and origin of the compared frame.
    d=M-N
    assert np.all(np.isfinite(d))
    return np.linalg.norm(d[...,:3,:],axis=-2).max()*1e3
class Read:
    def __init__(self,f):
        raw=f.read_bytes()
        mg,v,size,n,code=struct.unpack('<4sIIII',raw[:20])
        assert mg==b'glTF'and v==2 and size==len(raw)and code==0x4e4f534a
        g=self.g=json.loads(raw[20:20+n])
        length,code=struct.unpack_from('<II',raw,20+n)
        assert code==0x004e4942 and n+28+length==size
        self.body=raw[28+n:]
        self.nodes=g['nodes']
        self.byname={row['name']:i for i,row in enumerate(self.nodes)}
        self.up={c:i for i,row in enumerate(self.nodes)for c in row.get('children',[])}
        self.assets={row['extras']['asset']:i for i,row in enumerate(self.nodes)if'asset'in row.get('extras',{})}
        assert all('uri'not in q for q in g['images']+g['buffers'])
        assert g.get('extensionsRequired',[])==[]
        for im in g['images']:
            bf=self.buf(im['bufferView'])
            assert bf[:2]in [b'\xff\xd8',b'\x89P']
        self.conn={};self.worlds={};self.n=1
        self.duration=None
    def buf(self,k):
        info=self.g['bufferViews'][k];i=info.get('byteOffset',0)
        assert 'byteStride' not in info
        return self.body[i:i+info['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i]
        dtype={5121:'B',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        s=np.frombuffer(self.buf(a['bufferView']),dtype=dtype).reshape(a['count'],-1)
        if a.get('normalized'):s=s.astype('d')/np.iinfo(s.dtype).max
        assert np.isfinite(s).all()
        return s
    def choose(self,j):
        a=self.g['animations'][j]
        counts={max(self.acc(q['input']).ravel()) for q in a['samplers']}
        assert len(counts)==1
        self.duration=counts.pop()
        seq=[self.acc(q['input']).ravel() for q in a['samplers']]
        grid=max(seq,key=len)
        self.n=len(grid)
        self.conn={};self.worlds={}
        for c in a['channels']:
            k=c['sampler'];t=seq[k];s=a['samplers'][k]
            v=self.acc(s['output']).astype('d')
            assert len(t)==len(v) and t[0]==0 and (np.diff(t)>0).all()
            if len(t)<self.n:
                assert len(t)==2 and np.max(abs(v[0]-v[-1]))<2.1e-6
                if v.shape[1]==4:
                    v=Slerp(t,Rotation.from_quat(v))(grid).as_quat()
                else:v=np.stack([np.interp(grid,t,column)for column in v.T],axis=1)
            else:assert np.array_equal(t,grid)
            x=c['target'];self.conn[x['node'],x['path']]=v
        return grid
    def world(self,i):
        if i not in self.worlds:
            item=self.nodes[i]
            def val(name,default):return np.broadcast_to(self.conn.get((i,name),item.get(name,default)),(self.n,len(default)))
            q=val('rotation',[0,0,0,1])
            assert np.allclose(np.linalg.norm(q,axis=1),1,atol=1.e-6)
            m=np.zeros((self.n,4,4));m[:,3,3]=1
            m[:,:3,:3]=Rotation.from_quat(q.copy()).as_matrix()*val('scale',[1.,1.,1.])[:,None,:]
            m[:,:3,3]=val('translation',[0.,0.,0.])
            if i in self.up:m=self.world(self.up[i])@m
            self.worlds[i]=m
        return self.worlds[i]
    def skin(self,k):
        skin=self.g['skins'][self.nodes[self.assets[k]]['skin']]
        js=skin['joints']
        inv=self.acc(skin['inverseBindMatrices']).reshape(-1,4,4).swapaxes(-1,-2)
        assert len(js)==len(inv)==37
        return np.stack([self.world(i)for i in js],axis=1)@inv
    def rawmesh(self):
        count=0
        for item in self.nodes:
            if 'mesh'not in item:continue
            for prim in self.g['meshes'][item['mesh']]['primitives']:
                attr=prim['attributes'];p=self.acc(attr['POSITION'])
                ind=self.acc(prim['indices']).reshape(-1,3)
                assert ind.max()<len(p)
                pt=p[ind].astype('d')
                assert np.linalg.norm(np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]),axis=1).min()>0
                assert np.allclose(np.linalg.norm(self.acc(attr['NORMAL']),axis=1),1.,atol=2e-6)
                if 'TANGENT'in attr:
                    tangent=self.acc(attr['TANGENT']);assert np.allclose(np.linalg.norm(tangent[:,:3],axis=1),1.,atol=2e-6)
                    assert (np.abs(tangent[:,3])==1.).all()
                if 'skin'in item:
                    assert np.allclose(self.acc(attr['WEIGHTS_0']).sum(1),1.)
                    assert self.acc(attr['JOINTS_0']).max()<37
                count+=len(ind)
        return count
    def points(self,node):
        return np.concatenate([self.acc(q['attributes']['POSITION'])for q in self.g['meshes'][self.nodes[node]['mesh']]['primitives']])
def local_frame(info,kind,k):
    if kind!='cast':return basis@shift(-center)
    orig=np.asarray(info['anchor'])
    facing=-info['yaw'];m=np.eye(4)
    m[:3,:3]=Rotation.from_euler('z',facing,degrees=True).as_matrix()
    x=dict(zip('GVNLMU',[-2.84,-1.89,-.921,.299,1.603,2.813]))[k]
    return shift([x,0,0])@basis@m@shift(-orig)
def checks(kind,file,report):
    gl=Read(DEST/file);meta=js(GP/(kind+'-exchange.json'))
    assert gl.rawmesh()==meta['tri'] and len(gl.assets)==meta['assets']
    base=kind=='base';cast=kind=='cast';rack=kind.startswith('T')
    bank=Bank(GP if base or cast else (TEMP/'bench'/kind if rack else GP/'desk'))
    pupil=Bank(GP/'players') if cast else None
    def source(k):return pupil if cast and k=='G'else bank
    def rec(title,num,measure,err):
        print(kind,title,num,measure,round(err,6),flush=True)
        assert err<.11,(title,err)
        report.append([file,title,num,measure,round(err,6)])
    mm=0.;total=0;centers={};bones=[];world={}
    for k,i in gl.assets.items():
        src=source(k)
        info=src.h['objects'][k];origin=np.array(info['anchor'])
        a=world[k]=local_frame(info,kind,k)
        if k in src.h.get('bones',{}):
            bones.append(k)
            err=dev(gl.skin(k),np.eye(4))
            assert err<.11,(k,err)
        for ch,parts in src.parts(k).items():
            actor=k in bones;dynamic=ch and not actor
            node=gl.byname[ch] if dynamic else i
            p=gl.points(node)
            ix=src.take(parts)[0]
            pts=src.xyz(np.unique(ix))
            if dynamic:
                pivot=(pts.min(0)+pts.max(0))/2.;centers[ch]=shift(pivot)@basis.T
                expected=(pts-pivot)@basis[:3,:3].T
            elif actor:expected=pts@a[:3,:3].T+a[:3,3]
            else:
                expected=(pts-origin)@basis[:3,:3].T
                if kind=='props':
                    # A shelf changes only parent scale and offset.
                    parent=gl.nodes[gl.up[i]]
                    size=parent['extras']['actualMetres']
                    assert np.max(abs(np.ptp(p,axis=0)-np.take(size,[0,2,1])))<1e-5
                else:assert dev(gl.world(i),shift((origin-center)@basis[:3,:3].T))<.01
            err=1e3*np.max(abs(np.array([p.min(0),p.max(0)])-np.array([expected.min(0),expected.max(0)])))
            mm=max(mm,err);total+=1
    rec('静态几何',total,'网格局部边界 / mm',mm)
    if not gl.g.get('animations'):return
    vals=bank.anim()if not cast else None
    for j,animation in enumerate(gl.g['animations']):
        title=animation['name']
        grid=gl.choose(j);count=0;mm=0.
        if base:
            row=bank.h['motion'][str(j+1)]
            assert np.allclose(grid*24,np.r_[np.arange(0,239,2),239,240])
            cn=next(i for i,v in enumerate(gl.nodes)if v.get('camera')==j)
            camera=np.asarray(row['cam'])[:,1:].reshape(-1,4,4).swapaxes(-1,-2)
            target=basis@shift(-center)@camera
            rec(title,len(grid),'相机中心 / mm',1e3*np.max(np.linalg.norm(gl.world(cn)[:,:3,3]-np.concatenate((target,target[-1:]))[:,:3,3],axis=-1)))
            assert dev(gl.world(cn),np.concatenate((target,target[-1:])))<.11
            for k,(m,ofs,n)in row['channels'].items():
                data=vals[ofs:ofs+n].reshape(-1,m,4,4).swapaxes(-1,-2)
                data=np.concatenate([data,data[-1:]])
                if k in bones:
                    a=world[k];ref=a@data@np.linalg.inv(a)
                    mm=max(mm,dev(gl.skin(k),ref));count+=len(data)*m
                else:
                    assert m==1
                    ref=basis@shift(-center)@data[:,0]@centers[k]
                    mm=max(mm,dev(gl.world(gl.byname[k]),ref));count+=len(data)
            for k in set(bones)-set(row['ids']):
                root=gl.g['skins'][gl.nodes[gl.assets[k]]['skin']]['skeleton']
                assert gl.world(root)[:,1,3].max()<0
        elif cast:
            key=['idle','step','look','touch','left','beckon','block','crouch','seat'][j]
            assert np.isclose(grid[-1],2.)
            for k in bones:
                with np.load(GP/'players'/(k+'.npz'))as align:
                    if key not in align:continue
                    d=align[key].swapaxes(-1,-2)
                a=world[k]
                mm=max(mm,dev(gl.skin(k),a@d@np.linalg.inv(a)));count+=len(d)*37
        else:
            frames=np.r_[np.arange(1,481),480] if j==0 else np.arange(180,421)
            assert np.max(abs(grid*24-np.arange(len(frames))))<.0001
            raw=vals.reshape(-1,481,4,4).swapaxes(-1,-2)
            for h,key in enumerate(sorted(bank.h['pieces'])):
                ch='RK-'+key
                met=gl.world(gl.byname[ch])
                ref=basis@shift(-center)@raw[h,frames]@centers[ch]
                ix=np.ones(len(grid),bool)
                if key[-2:] in ('04','05','21','23'):
                    ix=(frames<=116)|(frames>=428)
                    assert np.linalg.norm(met[(frames>=152)&(frames<=420),:3,:3],axis=1).max()<.0001
                if not ix.any():continue
                mm=max(mm,dev(met[ix],ref[ix]));count+=int(ix.sum())
        rec(title,count,'变换列差 / 千分值',mm)
if __name__=='__main__':
    report=[]
    for kind,file in FILES.items():checks(kind,file,report)
    with (DEST/'交换回读.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['模型','段落','矩阵或网格数','量项','最大差']);w.writerows(report)
