"""Self-contained glTF 2.0 exchange files from the archived Blender evaluations.
Each file uses core attributes only. No runtime decoder or network requests.
Units m, right-handed Y-up, North = -Z. Skin and camera motions in local TRS.
"""
from plan import *
from cues import CUTS
import numpy as np, struct,cv2 as cv,collections,hashlib,sys,math,re,csv
from functools import lru_cache
from scipy.spatial.transform import Rotation
cv.setNumThreads(1)
P=D['04'];GP=TEMP/'gpu';DEST=P/'通用模型';DEST.mkdir(exist_ok=True)
FILES={'base':'ST12_全站与八段演出.glb','cast':'CAST_体态和动作.glb','props':'DESK_替件和片场道具.glb','T1':'T1_井舱升沉.glb','T2':'T2_放映俯仰.glb'}
FINISH={'H17':('sign06','P19.jpg'),'A20':('sign03','P20.jpg'),'A15':('page2','P04.jpg'),'B06':('page1','P01.jpg'),'H19':('page1','P07.jpg'),'B07':('photo','1990.png')}
COLL={'cast':'人物','props':'替件与片场道具','T1':'T1 导柱升沉','T2':'T2 通轴俯仰','base':'十二号站'}
A=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,-1.,0.,0.],[0.,0.,0.,1.]])
I=np.eye(4);C=np.array([7.5,5.,0.])
def tr(pt):
    a=I.copy();a[:3,3]=pt;return a
def az(x):
    a=I.copy();a[:3,:3]=Rotation.from_euler('z',x,degrees=True).as_matrix();return a
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)
def align(a):return (-a)%4
def js(p):return json.loads(p.read_text())
def b4(b,pad=b'\0'):return b+pad*align(len(b))
def split(M):
    z=M[:3,:3];sc=np.linalg.norm(z,axis=0)
    assert sc.min()>1e-9
    r=z/sc
    assert abs(np.linalg.det(r)-1)<.00025,(np.linalg.det(r),M)
    return {k:np.round(v,8).tolist()for k,v in [('translation',M[:3,3]),('rotation',Rotation.from_matrix(r).as_quat()),('scale',sc)]}
def framepose(M):
    r=M[:,:3,:3];s=np.linalg.norm(r,axis=1)
    assert np.min(s)>1.e-8
    r=r/s[:,None,:]
    assert np.max(np.abs(np.linalg.det(r)-1))<.00035
    q=Rotation.from_matrix(r).as_quat()
    fix=np.cumprod(np.where(np.sum(q[1:]*q[:-1],axis=-1)<0,-1.,1.))
    q[1:]*=fix[:,None]
    return {'translation':M[:,:3,3],'rotation':q,'scale':s}
def y_up(v):return np.stack((v[...,0],v[...,2],-v[...,1]),axis=-1)
def tangents(p,n,uv,ix):
    a,b,c=ix.T;e1=p[b]-p[a];e2=p[c]-p[a]
    u,v=(uv[b]-uv[a]).T;w,k=(uv[c]-uv[a]).T
    det=u*k-v*w
    inv=np.where(abs(det)>1e-10,np.sign(det),0.)[:,None]
    s=(k[:,None]*e1-v[:,None]*e2)*inv
    t=(u[:,None]*e2-w[:,None]*e1)*inv
    def vertexsum(values):
        return np.stack([np.bincount(ix.ravel(),np.repeat(g,3),minlength=len(p))for g in values.T],axis=-1)
    s,t=[vertexsum(unit(x))for x in (s,t)]
    s-=n*np.einsum('ij,ij->i',n,s)[:,None]
    ii=np.linalg.norm(s,axis=1)<.00001
    tmp=np.abs(n[ii]);aux=np.eye(3)[np.argmin(tmp,axis=1)]
    s[ii]=np.cross(n[ii],aux)
    s=unit(s)
    sign=np.where(np.einsum('ij,ij->i',np.cross(n,s),t)<0,-1,1)
    return np.column_stack((s,sign)).astype('<f4')
def sampler_image(key):
    full=P/'贴图'/key
    assert full.is_file(),key
    if key.endswith('_h.jpg'):
        # Height field to tangent gradient. Account for a top-left UV origin.
        height=cv.imread(str(full))[:,:,2].astype('f')/255
        if max(height.shape)>1024:height=cv.resize(height,(1024,1024),interpolation=cv.INTER_AREA)
        du=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.91
        dv=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.91
        vec=unit(np.dstack([-du,-dv,np.ones_like(du)]))
        packed=np.clip(np.rint((vec[:,:,::-1]*.5+.5)*255.),0,255).astype('u1')
        return cv.imencode('.jpg',packed,[cv.IMWRITE_JPEG_QUALITY,92])[1].tobytes(),'image/jpeg'
    return full.read_bytes(),'image/png'if key.endswith('.png')else'image/jpeg'
DTYPE=np.dtype([('xyz','<i2',3),('uv','<f2',2),('norm','i1',3),('mtl','u1'),('bone','u1'),('ao','u1')])
class Bank:
    def __init__(self,p):
        self.p=p;h=self.h=js(p/'header.json')
        raw=(p/'gpu.bin').read_bytes();self.v=np.frombuffer(raw,dtype=DTYPE,count=h['nv']).copy()
        self.indices=np.frombuffer(raw,dtype='<u4',offset=16*h['nv'])
        assert len(self.indices)==h['ni']
        self.quant=np.zeros((len(self.v),1),dtype='d')
        for name,part,chan,at,count,scale,clear in h['parts']:
            axes=self.indices[at:at+count]
            assert not np.any((self.quant[axes]!=0)&(self.quant[axes]!=scale))
            self.quant[axes]=scale
        if p==GP:self.v['ao']=np.fromfile(p/'sky.u8',dtype='u1',count=h['nv'])
        elif p.name=='desk':self.v['ao']=np.fromfile(p/'contact.u8',dtype='u1',count=h['nv'])
    def parts(self,k):
        g=collections.defaultdict(list)
        for row in self.h['parts']:
            if row[0]==k:g[row[2]].append(row)
        return g
    def take(self,rows):
        assert rows
        ix=np.concatenate([self.indices[p[3]:p[3]+p[4]]for p in rows]).reshape(-1,3)
        uv=self.v['uv']
        k=self.v['mtl'][ix[:,0]]
        assert np.all(self.v['mtl'][ix]==k[:,None])
        return ix,k
    def xyz(self,ix):return self.v['xyz'][ix]/self.quant[ix]+np.asarray(self.h['origin'])
    def anim(self):
        return np.fromfile(self.p/'poses.f32',dtype='<f4')
class GLB:
    def __init__(self,kind):
        self.kind=kind
        self.bin=bytearray()
        self.d={k:[]for k in ['accessors','bufferViews','nodes','meshes','skins','materials','textures','images','scenes','cameras','animations']}
        self.d.update(asset={'version':'2.0','generator':'ST12 / free0mind 02','copyright':'free0mind / ST12'},scene=0)
        self.glow={};self.mats={};self.pics={};self.rigs={};self.chans={};self.root=[];self.overhead=[];self.clock={};self.audit=[];self.allkeys=set();self.tris=0
    def add(self,k,d):
        dst=self.d[k];dst.append(d);return len(dst)-1
    def node(self,label,parent=None,**attrs):
        i=self.add('nodes',dict(name=label,**attrs))
        if parent is not None:self.d['nodes'][parent].setdefault('children',[]).append(i)
        return i
    def blob(self,raw,tgt=0):
        n=len(raw)
        v=dict(buffer=0,byteOffset=len(self.bin),byteLength=n)
        if tgt:v.update(target=tgt)
        self.bin.extend(b4(raw))
        return self.add('bufferViews',v)
    def acc(self,x,dtype='<f4',tgt=34962,bounds=False,norm=False):
        a=np.ascontiguousarray(x,dtype=dtype)
        count=len(a);cols=a.size//count
        dt={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[cols]
        assert np.all(np.isfinite(a))
        typ={'<f4':5126,'u1':5121,'<u2':5123,'<u4':5125}[dtype]
        v=dict(bufferView=self.blob(a.tobytes(),tgt),componentType=typ,count=count,type=dt)
        if norm:v['normalized']=True
        if bounds:
            z=a.reshape(count,cols);v['min']=z.min(axis=0).tolist();v['max']=z.max(axis=0).tolist()
        return self.add('accessors',v)
    def texture(self,key):
        if key not in self.pics:
            raw,typ=sampler_image(key)
            k=key.replace('_h.jpg','_normal.jpg')
            n=self.add('images',dict(name=k,bufferView=self.blob(raw),mimeType=typ))
            self.pics[key]=self.add('textures',dict(source=n,name=k))
        return dict(index=self.pics[key])
    def paint(self,bank,no,asset):
        h=bank.h
        cc=h['materials'][no];mk=cc['name']
        extra=FINISH[asset][1]if asset in FINISH and FINISH[asset][0]==mk else None
        key=(str(bank.p),int(no),extra)
        if key not in self.mats:
            pbr=dict(metallicFactor=float(cc['metal']),roughnessFactor=float(cc['rough']),baseColorFactor=[*(cc['c']if not extra else [1.,1.,1.]),cc['alpha']])
            v=dict(name=extra or mk,pbrMetallicRoughness=pbr,doubleSided=True)
            if cc['tex']>=0:pbr['baseColorTexture']=self.texture(extra or h['tex'][cc['tex']])
            if cc['height']>=0 and not extra:
                v['normalTexture']=self.texture(h['tex'][cc['height']])
                v['normalTexture']['scale']=.83
            if cc['alpha']<.99:v['alphaMode']='BLEND'
            if cc['glow']>0:
                gain=min(1.,cc['glow']*.55);v['emissiveFactor']=[round(x*gain,4)for x in cc['c']]
                if pbr.get('baseColorTexture'):v['emissiveTexture']=pbr['baseColorTexture']
            self.mats[key]=self.add('materials',v)
        mt=self.mats[key]
        return mt,'normalTexture'in self.d['materials'][mt]
    def mesh(self,k,bank,parts,pivot,rig=False,orient=None):
        triangles,mats=bank.take(parts)
        # Tips of turned shapes and fine bevels can collapse to a point on the
        # 0.25 mm grid. Exclude only zero-area triangles in the exchange copy.
        pts=bank.xyz(triangles)
        keep=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=-1)>1.e-14
        triangles=triangles[keep];mats=mats[keep]
        assert len(triangles)>0,(k,parts[0][1])
        prims=[]
        for mid in np.unique(mats):
            mi,normal=self.paint(bank,int(mid),k)
            flat=triangles[mats==mid]
            keys,ix=np.unique(flat.ravel(),return_inverse=True)
            ix=ix.reshape(-1,3)
            v=bank.v[keys];pos=y_up(bank.xyz(keys)-pivot)
            n=unit(y_up(v['norm'].astype('f')))
            if orient is not None:
                pos=pos@orient.T;n=n@orient.T
            bad=np.linalg.norm(n,axis=-1)<.5
            if bad.any():n[bad]=[0,1,0]
            attr={'POSITION':self.acc(pos,bounds=True),'NORMAL':self.acc(n)}
            if bank.h['materials'][mid]['tex']>=0 or normal:
                uv=v['uv'].astype('f');uv[:,1]=1.-uv[:,1]
                attr['TEXCOORD_0']=self.acc(uv)
                if normal:attr['TANGENT']=self.acc(tangents(pos,n,uv,ix))
            if v['ao'].min()!=255:
                ao=np.round(255*(.38+.62*(v['ao']/255.)**.74))
                c=np.repeat(ao[:,None],4,axis=1);c[:,3]=255
                attr['COLOR_0']=self.acc(c,'u1',norm=True)
            if rig:
                assert v['bone'].max()<37
                js=np.zeros((len(v),4),dtype='u1');js[:,0]=v['bone']
                ww=np.zeros_like(js);ww[:,0]=255
                attr['JOINTS_0']=self.acc(js,'u1')
                attr['WEIGHTS_0']=self.acc(ww,'u1',norm=True)
            itype='<u2'if len(keys)<65535 else'<u4'
            prims.append(dict(attributes=attr,indices=self.acc(ix.ravel(),itype,34963),material=mi))
            self.tris+=len(ix)
        return self.add('meshes',dict(name=parts[0][1],primitives=prims))

    def asset(self,bank,k,centre=C,shift=None):
        data=bank.h['objects'][k];start=self.tris
        name=k+'  '+data['title']
        extras={x:data[x]for x in ('category','zone','anchor','yaw')if data.get(x)!=None}
        extras['asset']=k
        orig=np.array(data['anchor'])
        if k in bank.h.get('bones',{}):
            self.skin(k,bank,orig,name,extras)
        else:
            bypart=bank.parts(k)
            # Static meshes remain a single named object in the destination.
            outpos=y_up(orig-centre)if shift is None else shift
            base=self.node(name,translation=outpos.tolist(),extras=extras)
            (self.overhead if self.kind=='base'and k.startswith(('PIP-','LP-','RF-'))else self.root).append(base)
            for ch,ps in bypart.items():
                if not ch:
                    self.d['nodes'][base]['mesh']=self.mesh(k,bank,ps,orig)
                    continue
                ix=bank.take(ps)[0]
                coords=bank.xyz(np.unique(ix))
                pivot=np.array((coords.max(axis=0)+coords.min(axis=0))*.5)
                m=tr(-orig)
                m0=I.copy()
                if ch in bank.h['sheet']:
                    v=np.array(bank.h['sheet'][ch]);m0=tr(v)@np.diag([1,1,.007,1])@tr(-v)
                a=A@m;b=tr(pivot)@A.T
                key=self.node(ch,base,mesh=self.mesh(k,bank,ps,pivot),**split(a@m0@b))
                self.chans[ch]=(key,a,b)
        self.audit.append([k,name,self.tris-start,len(bank.parts(k)),data['category'],data['zone']])
        self.allkeys.add(k)
    def skin(self,k,bank,orig,name,extras):
        rest=js(GP/'bind.json')[k];h=bank.h
        assert [bn['key']for bn in rest]==h['bones'][k]
        if self.kind=='cast':
            # Include the anonymised student to compare scale. Place foot centres
            # in a common line. Normals use the same rotation as the bones.
            order='GVNLMU'
            p=[-2.84,-1.89,-.921,.299,1.603,2.813][order.index(k)]
            yaw=h['objects'][k]['yaw']
            z=tr([p,0,0])@az(-yaw)
            baseline=A@z@tr(-orig)
            turn=(A@z@A.T)[:3,:3]
            pivot=orig-az(yaw)[:3,:3]@np.array([p,0,0])
        else:baseline=A@tr(-C);turn=None;pivot=C
        world=np.asarray([z['rest']for z in rest])
        b=baseline@world
        bykey={d['key']:i for i,d in enumerate(rest)}
        parents=[bykey.get(d['p'],-1)for d in rest]
        bones=[]
        for j,d in enumerate(rest):
            par=parents[j]
            assert par<j
            local=np.linalg.inv(b[par])@b[j]if par>=0 else b[j]
            n=self.node(k+'.'+d['key'],bones[par]if par>=0 else None,**split(local))
            bones.append(n)
        assert parents.count(-1)==1
        acc=self.acc(np.linalg.inv(b).transpose(0,2,1),tgt=0)
        sk=self.add('skins',dict(name='骨架 '+name,inverseBindMatrices=acc,joints=bones,skeleton=bones[0]))
        body=self.mesh(k,bank,bank.parts(k)[k],pivot,True,turn)
        cn=self.node(name,mesh=body,skin=sk,extras=extras)
        self.root.extend([cn,bones[0]])
        self.rigs[k]=(baseline,world,parents,bones)
    def clip(self,name,t):
        seq=dict(name=name,channels=[],samplers=[])
        self.d['animations'].append(seq)
        self.current=seq
        self.time=np.asarray(t,dtype='<f4')
        self.animkeys=set()
        self.tlookup={}
    def channel(self,node,seq,force=False):
        def acctime(t):
            bs=t.tobytes()
            if bs not in self.clock:self.clock[bs]=self.acc(t,tgt=0,bounds=True)
            return self.clock[bs]
        q=self.current
        assert len(seq)==len(self.time)
        rest=self.d['nodes'][node]
        for part,v in framepose(seq).items():
            start=rest.get(part,{'translation':[0,0,0],'rotation':[0,0,0,1],'scale':[1,1,1]}[part])
            if not force and np.max(abs(v-start))<2.9e-6:continue
            if np.max(abs(v-v[0]))<2e-6:
                v=v[[0,-1]];t=self.time[[0,-1]]
            else:t=self.time
            pair=(node,part)
            assert pair not in self.animkeys,pair
            self.animkeys.add(pair)
            i=self.acc(v,tgt=0)
            n=len(q['samplers'])
            q['samplers'].append(dict(input=acctime(t),output=i,interpolation='LINEAR'))
            q['channels'].append(dict(sampler=n,target=dict(node=node,path=part)))
    def animate_rig(self,k,delta):
        transform,bind,parents,nodes=self.rigs[k]
        world=transform@delta@bind
        inv=np.linalg.inv(world)
        for j,p in enumerate(parents):
            trk=inv[:,p]@world[:,j]if p>=0 else world[:,j]
            self.channel(nodes[j],trk)
    def clips(self,bank):
        h=bank.h
        vals=bank.anim()
        for num,row in h['motion'].items():
            n=int(num)
            # The held last frame gives each take exactly ten seconds.
            times=np.r_[np.arange(0,239,2),239,240]/24
            self.clip('%02d  '%n+CUTS[n-1][0],times)
            for key,(mult,ofs,ct)in row['channels'].items():
                a=vals[ofs:ofs+ct].reshape(-1,mult,4,4).swapaxes(-1,-2).astype('d')
                a=np.concatenate([a,a[-1:]],axis=0)
                if key in self.rigs:self.animate_rig(key,a)
                else:
                    target,left,right=self.chans[key]
                    self.channel(target,left@a[:,0,:,:]@right)
            for k,(_,_,_,joints)in self.rigs.items():
                if k in row['ids']:continue
                # An inactive performer waits out of sight under the slab.
                U=np.broadcast_to(np.diag([.001,.001,.001,1.]),(len(times),4,4)).copy()
                U[:,1,3]=-.115
                self.channel(joints[0],U)
            eyes=np.asarray(row['cam']);source=eyes[:,1:].reshape(-1,4,4).swapaxes(-1,-2)
            mat=A@tr(-C)@source
            cam=np.concatenate([mat,mat[-1:]])
            # glTF core allows TRS but no animated lens. Keep the median focal
            # length per camera. Use the Blender masters for exact focus pulls.
            focal=float(np.median(eyes[:,0]));vf=2*math.atan((36./(16/9))/(2*focal))
            title=f'CAM-{n:02}  '+CUTS[n-1][0]
            idx=self.add('cameras',dict(type='perspective',name=title,perspective=dict(yfov=vf,znear=.025,zfar=90.,aspectRatio=16/9)))
            ob=self.node(title,camera=idx,**split(cam[0]))
            self.root.append(ob);self.channel(ob,cam)
    def motions(self,rigs):
        tracks={k:np.load(GP/'players'/(k+'.npz'))for k in rigs}
        for i,(phrase,title)in enumerate([('idle','静立'),('step','步行'),('look','回望'),('touch','指向'),('left','左臂'),('beckon','招手'),('block','挡住'),('crouch','伏低'),('seat','实习生入座')],1):
            span=25 if phrase in ('step','idle','seat')else 3
            self.clip(f'{i:02}  {title}',np.linspace(0,2,span))
            for k in rigs:
                if phrase not in tracks[k]:continue
                self.animate_rig(k,tracks[k][phrase].swapaxes(-1,-2).astype('d'))
            assert self.current['channels']
        for q in tracks.values():q.close()
    def machine(self,bank):
        vals=bank.anim().reshape(-1,481,4,4).swapaxes(-1,-2).astype('d')
        assert vals.shape[0]==len(bank.h['pieces'])
        frames={}
        for j,k in enumerate(sorted(bank.h['pieces'])):
            n,l,r=self.chans['RK-'+k]
            pose=l@vals[j]@r
            if k[-2:] in ('04','05','21','23'):
                # In the shot master these covers are lowered out of frame.
                # In an orbitable asset the floor is open. Disappear in place
                # instead, so a complete orbit never shows a second chassis.
                hidden=np.eye(4);hidden[1,3]=.056;hidden[:3,:3]*=.00001
                for f in range(117,428):
                    s=np.clip(min((f-116)/36,(428-f)/8),0.,1.)
                    s=s*s*(3.-2.*s)
                    open_trs=pose[116 if f<180 else 428]
                    pose[f]=open_trs*(1.-s)+hidden*s
            frames[n]=pose
        self.clip('01  从合装到动作',np.arange(481)/24)
        for n,pose in frames.items():self.channel(n,np.concatenate((pose[1:],pose[-1:])))
        self.clip('02  十秒传动',np.arange(241)/24)
        for n,pose in frames.items():self.channel(n,pose[180:421])
    def save(self):
        self.add('scenes',dict(name=COLL[self.kind],nodes=self.root))
        if self.overhead:
            # Re-using node roots across scenes is allowed by glTF but some
            # viewers then detach all objects from the first scene. Keep the
            # overhead rig isolated. Merge at identity for the covered set.
            parent=self.node('TOP  /  顶盖、灯具、管线',children=self.overhead)
            self.add('scenes',dict(name='同原点叠加  /  顶层',nodes=[parent]))
        self.d['buffers']=[dict(byteLength=len(self.bin))]
        doc={k:v for k,v in self.d.items()if v!=[]}
        h=b4(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),b' ')
        n=len(h)+len(self.bin)+28
        assert n<95200000,n
        path=DEST/FILES[self.kind];tmp=GP/(self.kind+'.tmp.glb')
        with tmp.open('wb')as g:
            g.write(struct.pack('<4s4I',b'glTF',2,n,len(h),0x4e4f534a))
            g.write(h);g.write(struct.pack('<2I',len(self.bin),0x004e4942));g.write(self.bin)
        assert tmp.stat().st_size==n
        tmp.replace(path)
        summary=dict(assets=len(self.audit),tri=self.tris,bytes=n,items=self.audit,
             animations=[q['name']for q in self.d['animations']],textures=len(self.d['textures']),skins=len(self.rigs),materials=len(self.d['materials']),views=len(self.d['scenes']))
        print(self.kind,n,self.tris,len(self.audit),len(self.d['meshes']),len(self.d['textures']),len(self.d['animations']),flush=True)
        (GP/(self.kind+'-exchange.json')).write_text(json.dumps(summary,ensure_ascii=False))
def create(kind):
    d=GLB(kind)
    if kind in ('base','cast'):
        b=Bank(GP)
        if kind=='base':
            for k in b.h['objects']:d.asset(b,k)
            d.clips(b)
        else:
            for k in 'VNLMU':d.asset(b,k)
            d.asset(Bank(GP/'players'),'G')
            d.motions('GVNLMU')
    elif kind.startswith('T'):
        b=Bank(TEMP/'bench'/kind)
        d.asset(b,'DK'+kind)
        d.machine(b)
    else:
        b=Bank(GP/'desk')
        # A thumbnail rack for pieces that range from a key to the outdoor
        # bus stop and a 64 m landscape. Only the parent presentation node
        # scales. Each child keeps an exact metric mesh in its own origin.
        ids=sorted(b.h['objects']);scale_table=[]
        for i,k in enumerate(ids):
            data=b.parts(k)[''];orig=np.asarray(b.h['objects'][k]['anchor'])
            pts=b.xyz(np.unique(b.take(data)[0]))-orig
            a,c=pts.min(axis=0),pts.max(axis=0)
            v=(a+c)/2;v[2]=a[2]
            size=c-a;z=round(.872/max(size),8)
            n=int(k[1:])-1
            column=(n%10-4.5 if n<20 else n%10-3.5) if k[0]=='Y'else (n%8-3.5)*1.223
            row=n//10 if k[0]=='Y'else n//8+3
            target=np.array([column*1.119,0,(row-2.5)*1.348])
            d.asset(b,k,shift=-y_up(v))
            child=d.root.pop()
            wrap=d.node(f'展示比例  {k}  ×{z:.5f}',translation=target.tolist(),scale=[z]*3,
                children=[child],extras=dict(displayScale=z,actualMetres=size.round(6).tolist()))
            d.root.append(wrap)
            scale_table.append([k,b.h['objects'][k]['title'],*np.round(size*1000,3),z])
        with (DEST/'陈列比例.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow(['物号','物件','原宽 mm','原深 mm','原高 mm','展示父级倍率']);w.writerows(scale_table)
    d.save()
def readings():
    result=[]
    for kind,p in FILES.items():
        h=js(GP/(kind+'-exchange.json'))
        result.append([p,h['assets'],h['tri'],h['skins'],h['materials'],h['textures'],len(h['animations']),h['bytes'],' / '.join(h['animations'])])
    with (DEST/'交换模型索引.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['文件','对象组','三角面','骨骼组','材质','贴图','动作','字节','动画名称']);w.writerows(result)
if __name__=='__main__':
    for k in sys.argv[1:]or FILES:
        if k=='index':readings()
        else:create(k)
    if all((GP/(k+'-exchange.json')).is_file()for k in FILES):readings()
