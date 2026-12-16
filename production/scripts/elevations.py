"""Wall lining projections from the same mesh data that power the browser.
Orthogonal silhouettes of connected components. Hidden lines are simplified.
"""
from plan import BUILD,DEPT,rooms,dress,X,doors
from sheets import Plot,dxfdoc,ink,petrol,rust,sea,muted,white,bg,faint
import gzip,json,functools
import numpy as np
from shapely import polygons,union_all,GeometryCollection,affinity
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
@functools.lru_cache(None)
def meshes():
    fold=BUILD/'mesh'
    data=gzip.decompress((fold/'data.gz').read_bytes())
    return json.loads((fold/'manifest.json').read_text()),np.ndarray((len(data)//16,3),dtype='<i2',buffer=data,strides=(16,2))
def group(key,sgn,ref,axis="world"):
    managed,allmesh=meshes()
    desc=managed[key]
    start=desc['first']
    raw=allmesh[start:start+desc['total']]
    xyz=raw*float(desc['r'])/32767+np.array(desc['c'])
    xf=np.array(desc['matrix']).reshape(4,4).T
    if axis=="world":xyz=xyz@xf[:3,:3].T+xf[:3,3]
    if axis=="side":xyz[:,[0,1]]=xyz[:,[1,0]];xyz[:,1]*=-1
    xyz[:,0]=(xyz[:,0]-ref)*sgn
    xyz[:,1]*=sgn
    _,ids=np.unique(raw,axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    # Connected components without assumptions on topology or winding.
    x=ids.ravel();y=ids[:,[1,2,0]].ravel()
    K,labs=connected_components(coo_matrix((np.ones(len(x)),(x,y))),directed=False)
    triangles=xyz.reshape(-1,3,3)
    labs=labs[ids[:,0]]
    for part in range(K):
        section=triangles[labs==part]
        depth=float(section[:,:,1].min()*.61+section[:,:,1].mean()*.39)
        q=section[:,:,[0,2]]
        a=q[:,1]-q[:,0];b=q[:,2]-q[:,0]
        outer=q[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>0.00000006]
        if not len(outer):continue
        p=union_all(polygons(outer),grid_size=.00025).simplify(.0015)
        if p.area<.000048:continue
        yield depth,p,key
def lower(g):
    if g.is_empty:return
    if g.geom_type in ['LineString','LinearRing']:
        if g.length>.016:yield list(g.coords)
    elif hasattr(g,'geoms'):
        for j in g.geoms:yield from lower(j)
def projected(keys,sgn,ref,axis="world"):
    capture=[];parts=[]
    for datum in keys:parts.extend(group(datum,sgn,ref,axis))
    cover=GeometryCollection()
    for distance,obj,k in sorted(parts,key=lambda v:v[0]):
        # Viewer is on the negative local Y side.
        outlines=obj.boundary.difference(cover)
        for line in lower(outlines):capture.append((k,line))
        cover=cover.union(obj)
    return capture
def linings(cv):
    a=Plot(cv,dxfdoc(),x=30,y=66,k=25)
    a.head('A09','墙面陈设与安装基准','SET DRESSING   /   DATUMS')
    nearby=['P01 P02 P03 P07 P08 H1','T1A T1B T1F','P13 P14 P15 P30','P18 P19 P22 P23 P24 P31','T2A T2B T2F','G6']
    door=['E1','E2',None,None,'E5','S6']
    allinfo,_=meshes()
    for idx,k in enumerate(dress):
        r,nm,worldx,y,z,yaw=dress[k]
        name,l,_,rgt,_=rooms[r];width=rgt-l
        x0=[0,5.22,11.04][idx%3]
        if idx==3:x0,xs=0,4.80
        if idx==4:x0=5.22
        if idx==5:x0=11.04
        floor=6.06 if idx<3 else 0
        sign=1 if yaw==0 else -1
        ref=l if sign>0 else rgt
        anchor=x0+sign*(worldx-ref)
        desc=allinfo[k];xx=anchor+desc['min'][0];yy=anchor+desc['max'][0]
        a.B(x0,floor,width,3.4,'SECTION',bg)
        a.L(x0,floor+1.25,x0+width,floor+1.25,'DIMS',faint,lw=.19)
        if door[idx]:
            u,_,w,_=doors[door[idx]]
            x=x0+(u-ref)*sign
            h=2.88 if idx==5 else 2.4
            a.B(x-w/2,floor,w,h,'DOOR',white)
            a.T(x,floor+.645,door[idx],'DOOR',.154)
        for key,line in projected([k,*nearby[idx].split()],sign,ref):
            v=[(x+x0,y+floor) for x,y in line]
            ly='MEDIA' if key==k else 'SET'
            a.m.add_lwpolyline([a.dp(x,y) for x,y in v],dxfattribs=a.att(ly))
            cd=petrol if key==k else '#78918c'
            p=a.c.beginPath();p.moveTo(*a.to(*v[0]))
            for pt in v[1:]:p.lineTo(*a.to(*pt))
            from reportlab.lib.colors import HexColor
            a.c.setStrokeColor(HexColor(cd));a.c.setLineWidth(.29 if key==k else .159)
            a.c.drawPath(p)
        a.L(xx,floor+3.62,xx,floor+z+desc['max'][2]+.019,'DIMS',muted,lw=.14,dash=[1.5,1])
        a.L(yy,floor+3.62,yy,floor+z+desc['max'][2]+.019,'DIMS',muted,lw=.14,dash=[1.5,1])
        a.dim(xx,yy,floor+3.56)
        a.L(anchor-.11,floor+z,anchor+.11,floor+z,'POINTS',lw=.48)
        a.L(anchor,floor+z-.11,anchor,floor+z+.11,'POINTS',lw=.48)
        a.C(anchor,floor+z,.063,'POINTS',None)
        a.L(x0,floor,x0+width,floor,'SECTION',ink,lw=.63)
        a.T(x0,floor+4.24,k+'   '+r+'  '+nm,h=.165,align='l',code=k+'   '+r)
        a.T(x0,floor+3.965,'X %04d   Y %04d   Z %04d    /    '%(round(worldx*1e3),round(y*1e3),round(z*1e3))+('N' if sign>0 else 'S'),'POINTS',.139,align='l')
        a.T(x0,floor-.19,'X '+str(int(round(ref*1000))),h=.123,align='l',c=muted)
        a.T(x0+width,floor-.19,'X '+str(round((ref+sign*width)*1000)),h=.123,align='r',c=muted)
        a.T(x0+width*.50,floor-.43,nearby[idx].replace(' ','  '),'SET',.137)
    a.side([('01   视向与原点',['各图按室内观察者正视绘制。S 面向南，画面左边为东。N 面向北，画面右边为东。图下方两端标出世界 X 轴数值。','红十字为组件局部原点，顶行坐标按 A08 的世界基准放样。标高以室内地坪为零，图上尺寸均为毫米。']),
    ('02   实物与投影',['蓝绿为挂装陈设。浅灰为邻近主体道具。轮廓从总装第 2040 帧提取，采用分件投影，未出表面印刷与紧固件。零件局部遮挡有简化。','J3 话务线必须固定在调度台后方。J4 挂线收进床头范围，不能悬垂到人可及处。J6 与景门分离安装，不能侵占运动区或 S6。']),
    ('03   现场查验',['J2 与 J5 均在座组背后的固定墙面。检修槽、装饰件不得侵入人头、座背及其运动范围。留量以全尺寸占位试验确定。','全套墙面陈设仅作环境质感。画面内容不发光，无需辨认，玩家不操作任何插孔、开关或阀门。'])])
    a.save(DEPT['03']/'A09_linings.dxf')
