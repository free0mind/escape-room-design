"""Interior threshold study, independent scenic wings. All times are hold points for crew.
No power drives, locks or controller outputs. Full quarter sweep reserved while changing.
"""
from math import pi,cos,sin,hypot,dist
from plan import doors,DEPT,props
# side direction is the room into which the leaf opens. K is kept clear at all times.
# 0 = pair. +1 east (or north if vertical opening), -1 west/south.
hand={'D12':('E',0),'D23':('E',0),'D45':('W',0),'D56':('E',0),
      'S1':('S',1),'S2':('S',1),'S3':('S',-1),'S4':('N',1),'S5':('N',1),'S6':('N',1)}
def clock(s):
    return int(s[:2])*60+int(s[2:]) if isinstance(s,str) else s
seq={
'D12':[('0245','0249','0258','0302'),('0735','0740','0849','0854')],
'S1':[('0340','0346','0414','0420')],
'D23':[('1749','1755','1843','1849')],
'S3':[('2250','2255','2315','2320'),('3320','3325','3342','3347')],
'S4':[('0700','0705','0719','0725'),('2251','2256','2327','2333')],
'S5':[('3400','3410','3439','3444'),('4554','4600','4615','4620')],
'D45':[('3439','3443','3510','3515')],
'D56':[('5107','5112','5153','5158')]}
slots={k:[[clock(t) for t in group] for group in seq.get(k,[])] for k in hand}
R=.024
def pivots(k):
    x,y,w,_=doors[k];side,j=hand[k];half=(w-.104)/2
    ns=side in 'NS';sig=1 if side in 'EN' else -1
    n=(0,sig) if ns else (sig,0)
    ans=[]
    for h in ([j] if j else [-1,1]):
        deep=-.04 if k=='S1' else .038
        lx=(half-.032)*h
        hinge=(x+lx,y+sig*deep) if ns else (x+sig*deep,y+lx)
        vec=(-h,0) if ns else (0,-h)
        span=((2*half-.064) if j else half-.057)
        ans.append(dict(origin=hinge,ax=vec,normal=n,span=round(span,5),side=h))
    return ans
def tip(p,angle):
    a=angle*pi*.5
    return tuple(o+p['span']*(cos(a)*b+sin(a)*d) for o,b,d in zip(p['origin'],p['ax'],p['normal']))
def state(k,t):
    for a,b,c,d in slots[k]:
        if a<=t<b:return '开扇',(t-a)/(b-a)
        if b<=t<=c:return '定位',1.
        if c<t<=d:return '收扇',(d-t)/(d-c)
    return '平闭',0.
def zones(k):
    from shapely.geometry import LineString,Polygon
    from shapely.ops import unary_union
    def wings(mode):
        paths=[]
        for p in pivots(k):
            if mode==2:obj=Polygon([p['origin']]+[tip(p,v/90) for v in range(91)])
            else:obj=LineString([p['origin'],tip(p,mode)])
            paths.append(obj.buffer(R+.0002))
        return unary_union(paths)
    return wings(0),wings(1),wings(2)
def audit(n,detail=False):
    from shapely.geometry import LineString,box,Point
    from shapely.ops import nearest_points
    from circulation import combined,label,interp,geom
    tracks,_=combined(n)
    fixed={k:box(a['x']-a['dx']/2,a['y']-a['dy']/2,a['x']+a['dx']/2,a['y']+a['dy']/2) for k,a in props.items() if a['z']<2.4}
    fixed.update({k:g for k,g in geom.items() if k!='墙窗'})
    findings=[]
    lines=[]
    for name,row in tracks.items():
        z=row['p']
        for (a,x,y),(b,u,v) in zip(z,z[1:]):lines.append((a,b,x,y,u,v,name,row['r']))
    for k in hand:
        x0,y0,w,_=doors[k];closed,op,sweep=zones(k)
        nearest=min((sweep.distance(g),m) for m,g in fixed.items())
        if detail and nearest[0]<.05:print('fixed',k,nearest)
        if nearest[0]<.001:print('OVERLAP',k,[m for m,g in fixed.items() if sweep.intersects(g)])
        values={}
        for a,b,x,y,u,v,name,r in lines:
            if min(x,u)>x0+1.54 or max(x,u)<x0-1.54 or min(y,v)>y0+1.54 or max(y,v)<y0-1.54:continue
            ts=sorted({a,b}|{t for s in slots[k] for t in s if a<t<b})
            def xy(t):return x+(u-x)*(t-a)/(b-a),y+(v-y)*(t-a)/(b-a)
            for start,end in zip(ts,ts[1:]):
                t=(start+end)*.5;mode,j=state(k,t)
                phase=next((q for q,(o,p,c,d) in enumerate(slots[k]) if o<=t<=d),-1)
                solid=op if j==1 else closed if j==0 else sweep
                src,dst=xy(start),xy(end)
                g=LineString([src,dst]) if src!=dst else Point(src)
                d=g.distance(solid)-r
                ky=(phase,mode,name)
                if d<values.get(ky,[100])[0]:
                    a1=nearest_points(g,solid)[0]
                    tm=start+(end-start)*g.project(a1,normalized=True) if g.length else start
                    values[ky]=[d,tm,a1.x,a1.y]
        for (i,mode,name),(d,t,x,y) in values.items():
            findings.append((k,i,mode,name,d,t,x,y))
            if detail and d<.04:print(k,i,mode,name,round(d*1000),label(t),round(x,3),round(y,3))
    return findings
if __name__=='__main__':
    import sys
    n=int(sys.argv[1]) if len(sys.argv)>1 else 7
    audit(n,True)

def as_dict():
    return {k:dict(wings=pivots(k),t=slots[k],face=hand[k][0],width=.048) for k in hand}
def schedule():
    return [dict(portal=k,opening_s=a,parked_s=b,closing_s=c,clear_s=d,manual=True)
          for a,b,c,d,k in sorted(s+[key] for key,g in slots.items() for s in g)]
def publish():
    from score import table,mm
    from circulation import selections,label
    from verify_space import static_walls
    from shapely.geometry import box
    from itertools import combinations
    d=DEPT['03']
    objects={k:box(a['x']-a['dx']/2,a['y']-a['dy']/2,a['x']+a['dx']/2,a['y']+a['dy']/2) for k,a in props.items() if a['z']<2.4}
    objects.update(H10=box(1.86,6.345,2.739,6.621),P27=box(.175,6.215,.645,7.545),G6=box(1.76,5.88,4.30,6.292))
    hulls={k:zones(k)[-1] for k in hand}
    for k,j in combinations(hulls,2):assert not hulls[k].intersects(hulls[j]),(k,j)
    a=[['口','扇','开向','轴心 X mm','轴心 Y mm','叶轴至末端圆心 mm','包络厚 mm','全开示意净宽 mm','最近固定物','扫区对物 mm 向下取整','备注']]
    for k in hand:
        z=hulls[k];x,y,w,dirn=doors[k]
        assert min(z.distance(g) for g in static_walls)>.04
        d0,near=min((z.distance(g),id_) for id_,g in objects.items())
        assert d0>.03,(k,d0,near)
        for u in pivots(k):
            xs,ys=u['origin']
            gap=w-.104-len(pivots(k))*(.032+.024)
            a.append([k,('南' if k[0]=='D' else '西') if u['side']<0 else ('北' if k[0]=='D' else '东'),hand[k][0],round(1000*xs),round(1000*ys),round(u['span']*1000),48,round(gap*1000),near,int(d0*1000),'核对实物包边、侧封、铰链和把手。'+('常闭，无戏内过人段' if not slots[k] else '手动，无剧情锁。先空场，转完再放人')])
    table(d/'内门扇定位.csv',a)
    counts=[['人数','编号','次序','状态','最近者','最近时点','相对秒','名义轮廓余量 mm','方法']]
    for size in selections:
        all_legs=audit(size)
        for key in hand:
            for i in range(-1,len(slots[key])):
                for mode in (['平闭'] if i<0 else ['开扇','定位','收扇']):
                    matches=[(r,who,t)for k0,ix,m,who,r,t,x,y in all_legs if k0==key and ix==i and m==mode]
                    if not matches:
                        counts.append([size,key,'—' if i<0 else i+1,mode,'—','','','','门洞中心周边 1.54 m 筛选框内无对应人物轨迹段'])
                        continue
                    dist_,who,t=min(matches)
                    assert dist_>.05,(size,key,who,t,dist_)
                    counts.append([size,key,'—' if i<0 else i+1,mode,who,label(t),round(t,3),int(1000*dist_),'门扇全扫区' if mode in ('开扇','收扇') else '定位扇外轮廓'])
    table(d/'内门扇逐段抽查.csv',counts)
    notes={
        'D12':['钥匙只做手势。F 过，V 留在站内。','P 带队。座 1 先向前，扇收后向西回座。'],
        'S1':['V 先到柜前，门已定位才挂衣。P 在外侧。'],
        'D23':['P 先去话筒，F 过门后让向上手，留出回转。'],
        'D45':['确认 S5 尾人及西候位已清，F 带 B 入，V 最后。'],
        'D56':['门向 R5 让，领队先过；末人过门，V 跟进。'],
        'S4':['V 东退进场，余下怪影在远西。','B 过街，跟尾确认后收严。'],
        'S3':['F 引 B，跟尾已过才收。','P 先过，A 收尾后不再开。'],
        'S5':['P 带 A，尾员直进避开东扇。','车辆禁动，P 单人向 K，M2 未进廊。']}
    ct=[['门','轮','开始开扇','稳定开位','最早收扇','收妥','预演动作','现场条件']]
    for z in schedule():
        key=z['portal'];times=[z[u+'_s'] for u in ('opening','parked','closing','clear')]
        i=slots[key].index(times)
        ct.append([key,i+1,*map(mm,times),notes[key][i],'人工确认扇区及过口清楚。动作可延后，门扇不联动设备，通口无剧情锁。'])
    table(DEPT['02']/'内门门侧交接.csv',ct)
    print('manual portals',len(a)-1,'wings,',len(ct)-1,'transits,',len(counts)-1,'conditions')

