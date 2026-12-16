"""Body-to-mark blocking. This is a rehearsal screen, not a reach or ergonomic standard."""
from math import dist,ceil,floor
from shapely.geometry import Point,MultiPoint,LineString
from plan import BASE,DEPT,doors,props
from score import sec,mm,table
from lane import interp

def check(cfg,strict=True):
    out=[]; tests=[]; low=[]
    for line in (BASE/'production/design/touches.txt').read_text().strip().splitlines():
        cue,k,mark,xyz,action,note=line.split('|')
        a,b=(sec(z) for z in (cue.split('-') if '-' in cue else (cue,cue)))
        assert a<=b and 0<=a<4200
        x,y,z=map(float,xyz.split())
        if mark in props:
            p=props[mark]
            if mark=='P26' and sec('6034')<=a<=sec('6240'):p=dict(p,x=2.33,y=9.25)
            assert abs(p['x']-x)<=p['dx']/2+.12 and abs(p['y']-y)<=p['dy']/2+.12,(mark,a,x,y,p)
        elif mark in doors:assert abs(doors[mark][0]-x)<.10 and abs(doors[mark][1]-y)<.20
        else:assert mark in ('H8','H10','H11','H12','H13')
        near=[];far=[];block=[];at=[]
        for n,run in cfg['runs'].items():
            tr=run['tracks']; own=tr[k]['p']
            times=sorted({a,b,*[t for t,u,v in own if a<t<b]})
            at.append(interp(a,own))
            for t,t1 in zip(times,times[1:]+[b]):
                u,v=interp(t,own),interp(t1,own)
                near.append(LineString([u,v]).distance(Point(x,y)))
                far.append(max(dist(w,[x,y]) for w in (u,v)))
            # On one linear piece, the whole moving body-to-target segment in a second
            # participant's frame lies in the convex hull of relative endpoints.
            for role,q in tr.items():
                if role==k:continue
                path=q['p']
                s=max(a,path[0][0]);e=min(b,path[-1][0])
                if s>e: continue
                knots=sorted({s,e,*[t for t,u,v in path+own if s<t<e]})
                for t,t1 in zip(knots,knots[1:]+[e]):
                    vs=[]
                    for when in (t,t1):
                        X,Y=interp(when,path)
                        for U,V in (interp(when,own),(x,y)):
                            vs.append((U-X,V-Y))
                    d=MultiPoint(vs).convex_hull.distance(Point(0,0))-q['r']
                    block.append((d,role,int(n),t))
        assert max(dist(at[0],pt) for pt in at)<.0005
        d,who,n,t=min(block)
        if max(far)>.60 or d<.05:
            print(mm(a),k,mark,round(max(far),3),'separation',round(d,3),who,n,mm(t))
            if strict:raise ValueError('Reblock this mark before publishing.')
        out.append(dict(a=a,b=b,k=k,mark=mark,x=x,y=y,z=z,act=action,note=note,
                        min=floor(min(near)*1000),max=ceil(max(far)*1000),edge=floor(d*1000),body=at[0]))
        low.append(d)
    out.sort(key=lambda o:(o['a'],o['k']))
    tests=[['起','止或瞬点','开始秒','角色','目标','触点 X mm','Y mm','标高 mm','起始人心 X','人心 Y','平距最小 mm','平距最大 mm','手势线到旁人圆边下界 mm','动作','排练备注','备注']]
    for o in out:
        tests.append([mm(o['a']),mm(o['b']) if o['b']!=o['a'] else '点',o['a'],o['k'],o['mark'],
            *[round(v*1000) for v in [o['x'],o['y'],o['z'],*o['body']]],o['min'],o['max'],o['edge'],o['act'],o['note'],
            '4 至 7 人。俯视身体中心至拟触点，不代表实际臂长。旁人只计图中位置包络。实排量身调节'])
    if strict:table(DEPT['01']/'取放与触点.csv',tests)
    print(len(out),'hand marks',max(o['max'] for o in out),'mm max','edge above',floor(min(low)*1000),'mm')
    return out
if __name__=='__main__':
    import json,sys
    check(json.loads((DEPT['03']/'走位点列.json').read_text()),'test' not in sys.argv)
