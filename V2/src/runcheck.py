"""Deterministic desk check, linear between marks. It covers plan centres, not
the sweep of hands, a safety envelope, or local inspection of a built room."""
from troupe import *
from itertools import combinations
LINES=[
    ('01:13','V7',(2.94,3.55,1.73),'露出的手掌'),
    ('09:17','V0',(7.96,3.39,1.55),'星徽中心'),
    ('26:44','V1',(3.598,9.31,2.23),'铝盔前缘'),
    ('26:44','V3',(12.192,9.018,.906),'扶枕指尖'),
    ('34:30','V2',(7.653,8.981,1.418),'假领接点'),
    ('41:12','V2',(7.68,9.074,1.46),'背脊的接缝'),
    ('51:19','V4',(13.89,3.284,1.653),'两根手指'),
    ('59:13','V4',(12.97,3.104,1.435),'两个掌印')]
def sight(team):
    table=[]
    for n,(t,g,f,label)in enumerate(LINES,1):
        c=gaps[g]
        edge=LineString((c['a'],c['b']))
        for i,p in team.items():
            if not i.startswith('P'):continue
            if (n==3 and i[1]>'3')or(n==4 and i[1]<='3'):continue
            a=p.pos(t)
            ln=LineString([a,f[:2]]);pt=ln.intersection(edge)
            d=ln.project(pt,normalized=True);height=1.54 if g in ('V7','V2')else 1.195
            h=(1-d)*height+d*f[2]
            side=min(pt.distance(Point(x))for x in (c['a'],c['b']))
            v=min(h-c['sill'],c['head']-h)
            assert not pt.is_empty and v>.05 and side>.05,(t,g,i,side,v)
            heads=[(ln.distance(Point(m.pos(t))),j)for j,m in team.items()if j[0]=='P'and i!=j]
            l,r=min(heads)
            table.append([n,t,i,g,label,round(side*1000),round(v*1000),r,round(l*1000),'偏头复核'if l<.18 else '中心通视'])
    return table
def interval(A,B):
    keys=np.unique([t for t,*_ in A.log+B.log])
    dr=A.samples(keys)-B.samples(keys)
    slopes=np.diff(dr,axis=0)
    u=np.clip(-np.sum(dr[:-1]*slopes,axis=1)/np.maximum(1.e-10,np.sum(slopes**2,axis=1)),0,1)
    R=np.linalg.norm(dr[:-1]+slopes*u[:,None],axis=1)
    i=R.argmin()
    return round(float(R[i]),4),round(float(keys[i]+u[i]*(keys[i+1]-keys[i])),2)
def corridor(paths,obs):
    rows=[]
    for i,p in paths.items():
        allowed=lambda t,k:((k.startswith(('P/ST-','P/T'))and i[0]=='P')or
                            (i in {'N','L','V'}and t>=3198 and k in ['P/C02','P/C03','P/C08','P/C07']))
        dst=[]
        for (t,*a),(end,*b)in zip(p.log,p.log[1:]):
            if math.dist(a,b)<.0003:continue
            line=LineString([a,b]);x,y,X,Y=line.bounds
            for k,q in obs.items():
                if allowed(t,k):continue
                u,v,U,V=q.bounds
                if min(U+.6-x,X+.6-u,V+.6-y,Y+.6-v)<0:continue
                dst.append((line.distance(q),t,k))
        md,s,hit=min(dst)
        rows.append([i,round(md,4),sl(s),hit])
    return rows
def routeStats(team):
    rows=[]
    for j,p in team.items():
        pts=np.array(p.log)
        r=np.linalg.norm(np.diff(pts[:,1:],axis=0),axis=1)
        v=np.diff(pts[:,0])
        slow=int(round(sum(v[r>.01])))
        length=round(float(r.sum()),2);peak=round(float((r/v).max()),3)
        rows.append([j,ROLES.get(j,'学生 '+j),'A'if j in ('P1','P2','P3')else ('B' if j[0]=='P'else '全场'),length,peak,sl(slow),len(p.log)])
    return rows
def checkbook(whole,team):
    data=whole['cues'];ages=defaultdict(list)
    coverage=set()
    for q in data:
        assert not set(q['props'])-set(gaps)-set(assets()),q['id']
        for k in q['actions']:ages[k].append((q['start'],q['end']))
        for k in q['lines']:
            if k['kind']=='录音':coverage.add(k['id'][1:])
    assert coverage==set(VOC),coverage
    for k,acts in ages.items():
        assert all(t<=t1 for (_,t),(t1,_)in zip(acts,acts[1:])),k
    assert all(not('N'in q['actions']or'N'in q['near'])for q in data if q['start']<720)
    assert len(whole['cuts'])==8
    for n,persons in GROUPS.items():
        assert len(persons)==n and len([i for i in persons if i<=3])==n//2
        assert max(len([i for i in persons if i<=3]),len([i for i in persons if i>3]))<=4
def run(show,team,write=True):
    obs=geometry()
    checkbook(show,team)
    sightlines=sight(team)
    pairs=[]
    for (i,a),(j,b)in combinations(team.items(),2):
        limit=.5 # desk target, not an occupancy or safety standard
        mind,t=interval(a,b)
        pairs.append([i,j,mind,sl(t),t,limit])
    paths=corridor(team,obs)
    print('sight',len(sightlines),min(r[-2]for r in sightlines),[r for r in sightlines if r[-2]<180])
    violations=[r for r in pairs if r[2]<r[-1]]
    walls0=[r for r in paths if r[1]<(.236 if r[0][0]=='P'else .205)]
    print('nearest',sorted(pairs,key=lambda x:x[2])[:2],'separation',violations,'obstructions',walls0)
    print('walls',paths)
    assert len(sightlines)==49 and min(r[-2] for r in sightlines)>210
    assert not violations and not walls0
    summary=routeStats(team)
    if write:
        path=D['02']/'走位'
        csvfile(path/'窗口视线.csv','片段 时间 位置 窗 主焦点 窗边水平余量mm 窗沿竖向余量mm 最近同伴 至中心射线mm 观察'.split(),sightlines)
        csvfile(path/'人物间距.csv','位置甲 位置乙 最小中心距m 时刻 首个最小秒 复查标记阈值m'.split(),pairs)
        csvfile(path/'行走复查.csv','编号 角色 路线 路程m 轨迹最高均速m每秒 标点间移动时长 位置关键帧数 离静物最近m 相邻起拍 静物编号'.split(),[r+extra[1:]for r,extra in zip(summary,paths)])
        csvfile(path/'落脚点.csv','角色 时间 秒 x米 y米'.split(),[[j,sl(t),t,round(x,4),round(y,4)]for j,p in team.items()for t,x,y in p.log])
        savej(path/'轨迹.json',dict(unit='m',axis='x 东 / y 北',origin='西南墙轴交点',at='seconds',layout='每人按时间增序存储 [秒,x,y]，相邻两点之间匀速插值。外围工作通道为所需的场地方接口。',paths={k:v.log for k,v in team.items()},team=GROUPS,
        stats=summary,view=LINES,guard='按圆心检查名义路线，未建四肢、盲区、突发动作、机械扫掠或楼宇出口。不得凭此放行。'))
        savej(TEMP/'qa_motion.json',dict(sight=sightlines,pairs=pairs,clear=paths,total=summary))
        print('marks',sum(len(p.log)for p in team.values()))
    return pairs,paths,summary
if __name__=='__main__':run(whole(),{**audience(),**ensemble()})
