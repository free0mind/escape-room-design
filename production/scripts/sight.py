"""Rehearsal silhouettes. Each pixel is sampled at its centre with depth clipping.
Instructions in the offline viewer describe the limitations of this simplified model.
"""
import ctypes as ct,numpy as np,cv2,math,json,base64,sys,subprocess
from itertools import product
from pathlib import Path
from eyes import tests,out,marks_at,BASE,DEPT,items
from score import table
from motion import val,roll,heave
lib=out/'depth.dylib';src=Path(__file__).with_name('eye_depth.cpp')
if not lib.exists() or lib.stat().st_mtime<src.stat().st_mtime:
    subprocess.run(['c++','-std=c++17','-O3','-dynamiclib' if sys.platform=='darwin' else '-shared','-fPIC',str(src),'-o',str(lib)],check=True)
cpp=ct.CDLL(str(lib)).depth
cpp.argtypes=[ct.c_int]*3+[ct.c_float]+[ct.c_void_p]*7;cpp.restype=None
colors=['10191c','ff9962','ffe4ab','94afc1','af6b55','decdad','98beb4','b5b8b8','98a1ae','647579','546064','3f5158','34444c','080f12']+['268c89']*7
lut=np.array([list(bytes.fromhex(c)) for c in colors],np.uint8)
names=['背景','第一焦点','第二焦点','警察','姐姐','父亲','莉达','铝罐','伏行体','窗框或叶片','道具','光学背景','建筑','—']+['U'+str(i) for i in range(1,8)]
def dummy(n=26):
    rings=[(-1.00,.18,.132),(-.52,.17,.125),(-.31,.211,.134),(-.255,.23,.126),(-.208,.206,.119),(-.166,.09,.083),(-.137,.059,.07),(-.091,.078,.093),(-.01,.102,.125),(.053,.104,.117),(.095,.081,.093),(.125,.046,.06),(.134,.001,.001)]
    v=np.arange(n)*2*np.pi/n
    m=np.array([[(x*np.cos(t),y*np.sin(t),z) for t in v] for z,x,y in rings],np.float32)
    i,j=np.indices((len(rings)-1,n)).reshape((2,-1));k=(j+1)%n
    return np.stack([m[i,j],m[i+1,j],m[i+1,k],m[i,j],m[i+1,k],m[i,k]],axis=1).reshape((-1,3,3))
dummybody=dummy()
def unit(v):return v/np.linalg.norm(v)
def shape(pos,i,case,h):
    x,y=pos;mat=np.eye(3);s=case in ['02','05','06']
    z=h
    if case=='05' and i<7:z+=val(heave,(1102-961)/24)*.001
    if case=='02' and i<7:
        a=-math.radians(val(roll,(357-241)/24))
        c=math.cos(a);sn=math.sin(a)
        mat=np.array([[c,0,sn],[0,1,0],[-sn,0,c]])
        m=5.74 if i<=3 else 7.4
        x,y,z=(np.array([x-m,0,h-.237])@mat.T+np.array([m,y,.237]))
    return np.ascontiguousarray(dummybody@mat.T+[x,y,z],np.float32),np.array([x,y,z])
def projection(eye,at,scene,labels,w=976):
    f=unit(at-eye)
    r=unit(np.cross(f,[0,0,1]));u=unit(np.cross(r,f))
    basis=np.array([eye,r,u,f],np.float32)
    h=round(w*.5625)
    a,b,l=(np.zeros((h,w),np.uint8) for i in range(3));z=np.zeros((h,w),np.float32)
    cpp(len(scene),w,h,w*.5/math.tan(math.radians(44)),*[j.ctypes.data for j in (basis,scene,labels,a,b,l,z)])
    return a,b,l,z
def appearance(a,b,l,z):
    panel=lut[a];panel=cv2.multiply(panel,cv2.merge([l]*3),scale=1/255.)
    # mark only real occluding surfaces. No silhouettes of what is genuinely blocked.
    edge=cv2.morphologyEx(a,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
    rim=(a>=14)&edge
    panel[rim]=[84,180,169]
    panel[edge&(a==1)]=[255,202,134];panel[edge&(a==2)]=[255,240,189]
    panel[a==0]=[11,17,22]
    return panel
def visible(a,b):
    l=[]
    for i in [1,2]:
        m=(b&i)>0;cnt=np.bincount(a[m],minlength=len(names))
        den=int(m.sum());p=int(cnt[i]);cnt[i]=0
        obs=int(cnt.argmax());ratio=p/den if den else -1
        border=bool(m[:,0].any() or m[:,-1].any() or m[0].any() or m[-1].any())
        l.append([round(ratio*100),names[obs] if cnt[obs]>=den*.02 and cnt[obs] else '—',border])
    return l
def art(case,team,companions,stress,imgs,w=976,whitelist=None,cache=None):
    mode=case[0];chair=mode in ['02','05','06']
    p,g,center,focus=cache or load(mode)
    h,others=(1.07,1.34) if stress and chair else (1.40,1.70) if stress else (1.22,1.22) if chair else (1.55,1.55)
    pts={i:shape(pos,i,mode,others)[0] for i,pos in companions.items()}
    res=[]
    for i,pos in companions.items():
        if whitelist is not None and i not in whitelist:continue
        eye=shape(pos,i,mode,h)[1]
        scene=np.concatenate([p]+[v for j,v in pts.items() if i!=j])
        labels=np.concatenate([g]+[np.full(len(v),13+j,np.uint8) for j,v in pts.items() if i!=j])
        a,b,l,z=projection(eye,center,scene,labels,w)
        marks=visible(a,b)
        # A second turn, from the same position, when either group extends past the image.
        aux=None
        if any(x[2] or x[0]<0 for x in marks):
            j=next((q for q,v in enumerate(marks) if v[2] or v[0]<0))
            alt=projection(eye,focus[j],scene,labels,w)
            marks[j]=visible(*alt[:2])[j]
            aux=alt
        assert all(0<=row[0]<=100 for row in marks),(case,i,marks)
        d=dict(k=i,team=team,h=int(stress),z=round(eye[2]*1000),v=marks)
        if imgs:
            im=appearance(a,b,l,z)
            rgb=cv2.cvtColor(im,cv2.COLOR_RGB2BGR)
            ok,v=cv2.imencode('.webp',rgb,[cv2.IMWRITE_WEBP_QUALITY,84])
            assert ok
            (out/(mode+'_'+str(team)+'_'+str(int(stress))+'_'+str(i)+'.webp')).write_bytes(v.tobytes())
            d['image']=base64.b64encode(v).decode()
            if aux:
                d['other']=base64.b64encode(cv2.imencode('.webp',cv2.cvtColor(appearance(*aux),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,84])[1]).decode()
        res.append(d)
    return res
def load(case):
    data=np.load(out/(case+'.npz'))
    p,g=data['p'],data['g']
    # Aim at the primary stationary focal area. For two-way stage pictures favour the midpoint.
    t=[]
    for j in [1,2]:
        pts=p[g==j].reshape((-1,3));t.append((pts.max(0)+pts.min(0))*.5)
    c=(t[0]*.7+t[1]*.3) if case not in ('04','07H','08H') else t[0]*.86+t[1]*.14
    if case=='04':c=t[0]*.95+t[1]*.05
    return p,g,c,t
def run(full=False):
    sc=[];lines=[['时点','镜号','房间','总人数','视点','测试','本位眼高 mm','目标 1','露出约 %','主要遮挡','边界裁切','目标 2','露出约 %','主要遮挡','边界裁切','总装帧']]
    for case in tests:
        mode,title,zone,frame,t1,t2,desc=case;shot=items()[int(mode[:2])-1];tc=shot['time']
        if mode=='08H':tc='65:20'
        elif mode=='07H':tc='49:18'
        poses={};allrows=[]
        cache=load(mode)
        for team in [7,6,5,4]:
            pts=marks_at(zone,team);poses[team]=pts
            for stress in [False,True]:
                views=art(case,team,pts,stress,full,1216 if full else 624,cache=cache)
                allrows+=views
                for d in views:
                    marks=d['v']
                    row=[tc,mode,zone,team,'U'+str(d['k']),'低位' if stress else '等高',d['z']]
                    for name,(v,oc,cut) in zip([t1,t2],marks):
                        row.extend([name,v,oc,'是' if cut else ''])
                    lines.append(row+[frame])
                if team==7:
                    print(mode,'lo' if stress else 'eq',[(r['k'],str(r['v'][0][0])+':'+r['v'][0][1],str(r['v'][1][0])+':'+r['v'][1][1]+('*' if r['v'][1][2] else '')) for r in views],flush=True)
        sc.append(dict(id=mode,title=title,zone=zone,frame=frame,t1=t1,t2=t2,desc=desc,tc=tc,shot=shot,pts=poses,eyes=allrows,center=cache[2].tolist(),targets=[t.tolist() for t in cache[3]]))
    if full:
        table(DEPT['03']/'视线抽查.csv',lines)
        html=BASE/'production/design/sight.html'
        (out/'viz.json').write_text(json.dumps(sc,ensure_ascii=False,separators=(',',':')))
        if html.exists():publish()
def publish():
    page=(BASE/'production/design/sight.html').read_text()
    page=page.replace('__SIGHT__',(out/'viz.json').read_text())
    (DEPT['03']/'排位与遮挡.html').write_text(page)
if __name__=='__main__':
    if 'publish' in sys.argv:publish()
    else:run('full' in sys.argv)

