"""Manual optical calls share the master beat clock. Nothing here drives a device."""
from plan import BASE,DEPT,rooms,props,service_marks,mids,doors,windows
import csv,collections
def sites():
    g={}
    def add(k,z,label,kind,pos,note):
        assert k not in g
        g[k]=dict(zone=z,label=label,kind=kind,ref_m=[round(e,4)for e in pos] if pos else None,note=note)
    def pos(key):
        p=props[key]
        return p['x'],p['y'],p['z']+p['h']*.5
    edges=[(4.57,2.65,.15),(7.24,1.65,.13),(13.92,3.64,.12),(10.44,7.38,.17),(7.24,8.34,.13),(1.36,8.87,.16)]
    lx=['V 反光与 P 手掌','腕带与旧扣','P16 银色卷盘','病床、腕带、盆沿依次借光','棉衣、带场灯','衣袖、盆沿和腕带依次借光']
    rear=['窗内教授与长手','检修缝手影','低袖与高筒','背脊和补雷掌','两人错位，后换警帽','侧光分区，盔边与掌边']
    for i in range(1,7):
        z='R'+str(i);n=str(i);x,y=mids[z];u,v,w,_=windows['V'+n];d=1 if i<4 else -1
        prev=next(t for t in service_marks(i) if t[0]=='LX'+n)
        add('LX'+n,z,'定点局部切光','上方',prev[1:4],lx[i-1]+'。预切一至数个光区，按演员站标接光。')
        add('EDGE'+n,z,'低处引导补光','地面参考',edges[i-1],'门框或固定侧裙内藏，所列为观察面。按需要分段，通行和应急照明另计。')
        add('RIM'+n,'V'+n,'窗口背面切光','廊侧',(u+.34*w,v+.27*d,3.095),rear[i-1]+'。从上方斜切，遮住对侧窗，禁止灯具进入人物包络。')
        if i!=4:add('SIL'+n,z,'窗唇掠光','室内',(u-.36*w,v-.48*d,2.94),'落在边框或贴近窗口的固定实体。遮断高位反射，禁朝观众。')
    for i,k,label in [(1,'P05','风速表与 P02 收发机'),(3,'P13','调度指针、P30 和手柄底边'),(4,'P20','H8 落座处、病床小灯'),(5,'P10','层位指针与旧开关'),(6,'P27','风压表、控制台及发话灯')]:
        add('TAB'+str(i),'R'+str(i),label,'道具内',pos(k),k+' 为定位参照。用实体遮板截断背光和亮字，仅亮当下那只指针或开关。')
    for n,z,label,target in [('P14',3,'昨夜试线','P14'),('P22',4,'病区旧带','P22'),('G2',2,'南井标带','G2'),('G5',5,'北井标带','G5'),('G6V',6,'旧带剪影','G6')]:
        add(n,'R'+str(z),label,'媒体面',pos(target),'只标发光面。画内明暗跟随对应媒体，起止以屏幕表为准。G6V 不控制景门。')
    add('KE','K','过街补光','地面参考',(14.06,5,.08),'S3 至 S4，先覆盖过街，再衔接 S3 至 S5。只代表演出补光。')
    add('KW','K','合流补光','地面参考',(8.15,5,.08),'S3 到 S5 保持连续。廊内人物演出与玩家通过互斥，西段撤退工作面独立。')
    add('H5','随人','带场手电','手持',None,'45:21 P 把原灯给 F 扣上肩带。廊口另备同款给 P。H5 朝下，载具和门区不依赖手电。')
    add('OUT','E6 外','外部交接','边界',(-.25,8.52,.12),'接应在主题外。遮挡等候队伍视线，交接前后保留完整通行光。')
    return g
key={'入':'把局部提到能认出目标','移':'靠出演员接光或两块预切光区交替','守':'维持原位并复核','降':'退成一道弱反光','收':'撤掉本项戏剧效果光','掠':'一次来回，包含淡入和淡出'}
def clock(t):
    return '%02d:%02d'%divmod(int(t),60)+((f'{t%1:.2f}')[1:].rstrip('0')if t%1 else '')
def apply(rows):
    index={r['id'][1:]:r for r in rows}
    groups=sites();allmarks=collections.defaultdict(list)
    for r in rows:r['lx']=[]
    for line in (BASE/'production/design/light.txt').read_text().splitlines():
        if not line or line.startswith('#'):continue
        k,opt,lure,avoid=line.split('|')
        off,unit,fade,how=opt.split()
        r=index[k];off=float(off);fade=float(fade);p=r['from_s']+off
        assert 0<=off and 0<fade and off+fade<=r['duration_s'] and unit in groups and how in key,(line,r)
        follow=next(b for b in r['beats'] if b['offset_s']==off)
        item=dict(at_s=p,offset_s=off,clock=clock(p),group=unit,direction=how,change_s=fade,focus=lure,avoid=avoid,follow=follow['action'])
        r['lx'].append(item);allmarks[unit].append(item)
        if unit in ['G2','G5','G6V','P14','P22']:
            assert any(m.startswith(unit) for m in r['media']),(k,unit,r['media'])
    assert all(r['lx'] for r in rows) and set(allmarks)==set(groups)
    for k,marks in allmarks.items():
        assert all(a['at_s']+a['change_s']<=b['at_s'] for a,b in zip(marks,marks[1:])),k
    assert [a['at_s']for a in index['3130A']['lx']]==[b['at_s']for b in index['3130B']['lx']]==[1900]
    return dict(groups=groups,verbs=key,notes='灯组为功能与观察面，一组可有多个独立光区。跟随现场表演，时间为提示。应急、疏散和基础通行光独立，任何指令都不调暗它们。')
def tables(rows,plan):
    D=DEPT['02']
    def save(name,data):
        with (D/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(data)
    saved=plan['groups']
    save('演出灯组.csv',[['组号','区','功能','类别','参照 X m','Y m','Z m','参照或遮光要求，不是施工坐标']]+[[k,d['zone'],d['label'],d['kind'],*(d['ref_m'] or ['','','']),d['note']]for k,d in saved.items()])
    points=[[m['clock'],m['at_s'],r['id'],r['track'],r['zone'],m['group'],m['direction'],m['change_s'],m['follow'],m['focus'],m['avoid']]for r in rows for m in r['lx']]
    save('演出光表.csv',[['舞监时码','绝对秒','事件','线','区','组号','变化','参考秒','跟随节拍','玩家此刻要看见','遮挡与约束']]+sorted(points,key=lambda z:(z[1],z[3])))
    print(len(points),'lighting cues in',len(saved),'groups')
