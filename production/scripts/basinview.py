"""An additional approximate facing test. Re-pose the 08 rig on the path
of the carry and test the same seven marks. Not a 9th camera in the master file."""
from sight import load,projection,appearance,visible,shape,out,np,cv2
from basin import path,at,sec,mm,D,F,V,players,xy,table
from math import hypot
from shapely import convex_hull,multipoints
from shapely.geometry import box,Point
import base64,json
from plan import BASE
def views():
    p0,g,_,_=load('08')
    models=np.load(out/'carry.npz')
    p0=p0[g!=4];g=g[g!=4]
    turns=[]
    sleeve=[['起点','终点','至 U1 外圈 mm','至 H10 投影 mm','至 G6 投影 mm','假设']]
    last=None
    col=[['时码','站位','本人眼高 mm','他人眼高 mm','盆可见投影百分比','最大遮挡','图内完整']]
    for t in range(sec('6254'),sec('6303')):
        x,y,z=at(t)
        form=models[str(round(z*1000))]
        origin=xy(t,F)
        assert hypot(x-origin[0]-.29-.09,y-origin[1])<.002
        body=form+np.array([*origin,0],np.float32)
        edges=convex_hull(multipoints(body.reshape(-1,3)[:,:2]))
        if last is not None:
            both=last.union(edges).convex_hull
            gaps=(both.distance(Point(*players[0]))-.23,both.distance(box(1.86,6.345,2.739,6.621)),both.distance(box(1.76,5.88,4.30,6.292)))
            assert min(gaps)>0
            sleeve.append([mm(t-1),mm(t),*[round(k*1000) for k in gaps],'双肘下沉，连续直行，相邻姿势整体凸包，未模拟衣摆、转身与脚步'])
        last=edges
        p=np.concatenate([p0,body])
        groups=np.concatenate([g,np.full(len(body),4,np.uint8)])
        p[groups==5]+=np.array([*xy(t,V),0])-[1.10,7.25,0]
        basin=p[groups==2].reshape(-1,3)
        c=(basin.max(0)+basin.min(0))/2
        p[groups==2]+=[x-c[0],y-c[1],z-basin[:,2].min()]
        focus=np.array([x,y,z+.0845])
        row=[]
        for mode,(height,h) in enumerate([(1.55,1.55),(1.40,1.70)]):
            dummies=[shape(k,u,'08',h)[0] for u,k in enumerate(players)]
            r=[]
            for u,m in enumerate(players):
                eye=shape(m,u,'08',height)[1]
                scene=np.concatenate([p]+[v for j,v in enumerate(dummies)if j!=u])
                labels=np.concatenate([groups]+[np.full(len(v),14+j,np.uint8) for j,v in enumerate(dummies)if j!=u])
                a,b,l,depth=projection(eye,focus,scene,labels,w=784)
                vis,block,border=visible(a,b)[1]
                assert vis>=0 and not border
                col.append([mm(t),'U'+str(u+1),round(height*1000),round(h*1000),vis,block,'是'])
                ok,img=cv2.imencode('.webp',cv2.cvtColor(appearance(a,b,l,depth),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,84])
                assert ok
                r.append(dict(v=vis,o=block,image=base64.b64encode(img).decode()))
            row.append(r)
        print(mm(t),' '.join(str(v['v']) for v in row[1]),flush=True)
        turns.append(dict(t=t,b=[x,y,z],f=xy(t,F),v=xy(t,V),marks=row))
    table(D/'盆沿视线.csv',col)
    table(D/'端盆袖幅.csv',sleeve)
    (out/'basin.json').write_text(json.dumps(turns,ensure_ascii=False,separators=(',',':')))
def publish():
    src=(BASE/'production/design/basin.html').read_text()
    data=dict(turns=json.loads((out/'basin.json').read_text()),marks=players,basin=path,f=F,v=V)
    (D/'端盆与视线.html').write_text(src.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
if __name__=='__main__':
    import sys
    if 'publish' not in sys.argv:views()
    if (BASE/'production/design/basin.html').exists():publish()
