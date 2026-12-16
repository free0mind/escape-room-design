"""Blocking of the single shared service lane. This file has no control outputs.
Stage marks are a way to plan rehearsal, not evidence of a safe occupancy or speed.
"""
from math import hypot,dist,ceil
from itertools import combinations
import json
from plan import DEPT,BASE,windows,doors
from score import sec,mm,table,dump,rows
from north import M,L
from dispatch import windows_k,wear,changes
folder=DEPT['02']
inv=json.loads((DEPT['04']/'inventory.json').read_text())
def seconds(t):return sec(t) if isinstance(t,str) else t
def fmt(t):
    floor=mm(t)
    return floor if sround(t)%1==0 else floor+'.'+str(round(t%1*10))
def sround(t):return round(t,1)
def sheet(code,actor,role,lead,away,path):
    pts=[[seconds(tm),x,y[0] if y else 5.] for tm,x,*y in path]
    assert all(b[0]>a[0] for a,b in zip(pts,pts[1:])),pts
    rad=hypot(*inv[role]['size_m'][:2])/2 if role in ('L','M1','M2') else .395 if role in ('V','P') else .32
    return dict(bay=code,actor=actor,role=role,start=pts[0][0],end=pts[-1][0],hit=seconds(lead),fade=seconds(away),r=round(rad,5),p=pts)
# +X points east. Positions are centres of the visible costume with the arms stowed.
# The 240-frame previsualization exaggerates silhouette overlap and does not instruct live contact.
cast=[
sheet('V1','V','V','0417','0605',[('0410',1.16,4.2),('0413',1.16),('0417',2.42),('0430',2.95),('0603',3.0),('0605',3.65),('0616',3.65),('0644',10.55),('0704',14.06),('0710',14.06,6.3)]),
sheet('V1','L','臂','0520','0612',[('0450',15.65),('0519',4.79),('0520',4.78),('0605',4.7),('0612',4.71),('0647',15.65),('0650',15.65)]),
sheet('V1','M','M2','0630','0732',[('0615',-.65),('0630',2.55),('0720',2.85),('0732',2.5),('0747',-.65),('0750',-.65)]),
sheet('V2','L','臂','1430','1445',[('1410',-.65),('1430',6.99),('1445',7.07),('1505',-.65),('1510',-.65)]),
sheet('V3','M','M1','2540','2703',[('2510',15.65),('2537',12.57),('2540',12.50),('2625',12.13),('2640',12.0),('2703',11.74),('2724',15.65),('2730',15.65)]),
sheet('V4','L','L','2850','3024',[('2800',15.65),('2826',13.73),('2850',11.73),('2933',11.94),('3010',11.99),('3024',12.43),('3037',15.65),('3040',15.65)]),
sheet('V5','M','M1','4140','4340',[('4110',15.65),('4134',9.55),('4140',9.28),('4250',9.11),('4314',8.94),('4321',8.95),('4340',9.49),('4409',15.65),('4415',15.65)]),
sheet('V5','L','L','4202','4340',[('4110',-.65),('4138',6.44),('4202',6.94),('4228',7.17),('4314',7.41),('4325',7.39),('4340',7.01),('4409',-.65),('4415',-.65)]),
sheet('V5','P','P','4620','4916',[('4611',5.64,5.8),('4614',5.64),('4620',7.13),('4626',7.817,5.193),('4820',7.795,5.216),('4846',7.824,5.185),('4910',7.91),('4914',7.86),('4916',7.49),('4920',6.55),('4958',-.65)]),
sheet('V5','M','M2','4740','4940',[('4715',15.65),('4738',9.61),('4740',9.60),('4910',9.17),('4914',9.13),('4916',8.93),('4920',8.55),('4940',8.70),('5014',15.65),('5020',15.65)]),
sheet('V6','M','M2','5400','5412',[('5330',-.65),('5356',2.66),('5400',2.93),('5412',3.09),('5434',-.65),('5440',-.65)]),
sheet('V6','L','L','5640','5816',[('5610',-.65),('5637',2.76),('5640',2.91),('5710',3.15),('5739',2.77),('5816',2.69),('5828',-.65),('5830',-.65)]),
sheet('V6','M','M1','6120','6235',M),
sheet('V6','L','L','6200','6413',L+[(sec('6440'),-.65,5.)])]
for r in cast:
    if r['actor'] in 'LM':
        row=next(w for w in wear[r['actor']] if sec(w[0])==r['start'])
        assert sec(row[1])==r['end'] and row[2]==r['role'],(r,row)
    assert any(o==r['bay'] and sec(a)<=r['start']<r['end']<=sec(b) for a,b,o,l,c in windows_k)
def interp(t,path):
    if t<path[0][0] or t>path[-1][0]:return
    for (a,x,y),(b,u,v) in zip(path,path[1:]):
        if a<=t<=b:
            k=(t-a)/(b-a)
            return [x+(u-x)*k,y+(v-y)*k]
def point(q):return [round(i,4) for i in q]
# illustrative movement on a polyline. Front- & rear-of-house staff maintain the count.
def crossing(n,side):
    A=side=='A';p=n//2 if A else n-n//2
    t=sec('3330' if A else '2300')
    x,y,_,_=doors['S3'];x1,y1,_,_=doors['S5' if A else 'S4']
    base=[(0,x,y),(.8,x,5),(x-x1+.8,x1,5),(x-x1+1.6,x1,y1)] if A else [(0,x,y),(1.6,x1,y1)]
    def ts(d):
        if not A:return t+d/.32
        return t+(d/.32 if d<=3.2 else 10+(d-3.2)/.184)
    tracks=[]
    for i in range(p+2):
        offset=.8*i
        who=('P' if A else 'F') if not i else '尾' if i==p+1 else side+str(i)
        path=[[round(ts(d+offset),4),xq,yq] for d,xq,yq in base]
        if A and 0<3.2-offset<base[-1][0]:
            k=3.2-offset
            if min(abs(m[0]-k) for m in base)>.0001:path.append([t+10,*point(interp(k,base))]);path.sort()
        tracks.append(dict(bay=side,actor=who,role=who,start=path[0][0],end=path[-1][0],hit=path[0][0],fade=path[-1][0],r=.23,p=path))
    assert max(q['end'] for q in tracks)<=sec('3438' if A else '2336')
    return tracks
def gap(l,k):
    lo,hi=max(l['start'],k['start']),min(l['end'],k['end'])
    if hi<=lo:return None
    times=sorted(set(t for o in (l,k) for t,*_ in o['p'] if lo<=t<=hi))
    sol=[]
    for a,b in zip(times,times[1:]):
        (x,y),(u,v)=[interp(a,o['p']) for o in (l,k)]
        (j,f),(c,d)=[interp(b,o['p']) for o in (l,k)]
        dx,dy=x-u,y-v;vx,vy=j-c-dx,f-d-dy
        m=vx*vx+vy*vy
        s=0 if m<1e-11 else max(0,min(1,-(dx*vx+dy*vy)/m))
        sol.append((hypot(dx+s*vx,dy+s*vy)-l['r']-k['r'],a+s*(b-a)))
    return min(sol)
def publish():
    audit=[['路径','时段','角色','穿行起','见光','藏光','结束','进场约 m','可用秒','撤光至外侧约 m','可用秒','单段最大平均 m/s','若未到位']]
    points=[['范围','窗 / 线','角色','造型','相对秒','钟点','X mm','Y mm','口径']]
    pairs=[['范围','片段','先至者','另一人','最接近时刻','示意中心外接圆间距 mm','注']]
    crossings={n:crossing(n,'B')+crossing(n,'A') for n in [4,5,6,7]}
    alt={'V1':'V 自退、切光。M 和 L 未就绪则只留影声','V2':'用手影，未报清不发二摆','V3':'采用固定剪影或跳光，警察看旧带','V4':'用贴窗手影和雷声','V5':'不追走，保留电台与两道离线影声','V6':'取消真人扑影，手部用声像与替身'}
    for desc,shared in [('全部场次',cast)]+[(str(n)+' 人',ls)for n,ls in crossings.items()]:
        for l in shared:
            for t,x,y in l['p']:points.append([desc,l['bay'],l['actor'],l['role'],round(t,3),mm(round(t)),round(x*1000),round(y*1000),'平面外形中心。时分秒取整，原值见相对秒'])
        for r,q in combinations(shared,2):
            g=gap(r,q)
            if g is None:continue
            margin,t=g
            assert margin>.055 and r['actor']!=q['actor'],(r['actor'],q['actor'],margin,t)
            left,right=sorted([r,q],key=lambda y:y['start'])
            pairs.append([desc,r['bay'],left['role'],right['role'],mm(round(t)),round(1000*margin),'收臂，未计实装、转向和自然步幅。仅轴线区间示意'])
    for i,r in enumerate(cast):
        sc,back,peak=0,0,0;st=r['start'];end=r['end'];hit=r['hit'];leave=r['fade']
        clear=next((s[0] for s in r['p'] if s[0]>=leave and (s[1]<0 or s[1]>15)),end)
        for a,b in zip(r['p'],r['p'][1:]):
            dx=dist(a[1:],b[1:]);dt=b[0]-a[0]
            if a[0]<hit:sc+=dx*(min(b[0],hit)-a[0])/dt
            if b[0]>leave:back+=dx*(b[0]-max(a[0],leave))/dt
            peak=max(peak,dx/dt)
        assert peak<.47,(r,peak)
        r.update(peak=round(peak,3),meters=round(back,2),slack=end-clear,clear=clear,alt=alt[r['bay']])
        audit.append(['K%02d'%(i+1),r['bay'],r['role'],mm(st),mm(hit),mm(leave),mm(end),round(sc,2),hit-st,round(back,2),clear-leave,r['peak'],r['alt']])
    table(folder/'K_分段复排.csv',audit);table(folder/'K_路径坐标.csv',points);table(folder/'K_错位抽查.csv',pairs)
    from relief import option
    cfg=dict(standby=option,cast=cast,groups=crossings,slots=[(sec(a),sec(b),c,d,e)for a,b,c,d,e in windows_k],
        ports={n:[x,y,w]for n,(x,y,w,_) in {**doors,**windows}.items() if n[0] in 'SV' or n in ('E0','W0')},
        changes=[dict(who=k,a=sec(a),b=sec(b),uses=[u,d,p,c,r],desc=s,extra=sec(b)-sec(a)-sum([u,d,p,c,r])) for k,a,b,u,d,p,c,r,s in changes],
        cues=[[j['from_s'],j['id'],j['track'],j['beat']] for j in rows],
        scope='仅排演走位。演员走光的瞬间通过姿态、音效和替身借位。窗口内外不发生真实接触。切换须以人员实际位置、空场复核、场馆值班和独立保护为准。')
    dump(folder/'K_调度.json',cfg)
    temp=BASE/'production/design/lane.html'
    if temp.exists():(folder/'检修廊调度.html').write_text(temp.read_text().replace('__LANE__',json.dumps(cfg,ensure_ascii=False,separators=(',',':'))))
    print(len(cast),'runs,',len(pairs)-1,'pair checks, peak segment',max(r['peak'] for r in cast))
    return cfg
if __name__=='__main__':publish()
