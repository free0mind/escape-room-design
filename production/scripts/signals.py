"""Narrative audio buses and scenic doubles. No live inputs, network or outputs."""
from plan import BASE
def routes(rows,stamp):
    def sec(t):
        a=int(t[:2])*60+float(t[2:]);return int(a) if a.is_integer() else a
    events=[]
    for r in rows:r['buses']=[];r['doubles']=[]
    def bind(a,side):
        return next(r for r in rows if r['from_s']<=a<r['to_s'] and r['track']==side)
    for src in (BASE/'production/design/bridge.txt').read_text().splitlines():
        if not src or src.startswith('#'):continue
        q,source,dest,bus,hint,note=src.split('|')
        a,e,side,talent=q.split()
        a=sec(a);e=sec(e)
        r=bind(a,side);assert e>a and e<=4200
        if talent!='-':
            beat=next((b for b in r['beats'] if b['at_s']==a and b['speaker']==talent),None)
            assert beat and hint.replace('，','') in beat['line'].replace('，',''),(q,hint,beat)
            txt=beat['line']
        else:txt=hint
        events.append(dict(at_s=a,to_s=e,clock=stamp(a),end=stamp(e),bus=bus,source=source,dest=dest,speaker=talent,text=txt,note=note,track=side,cue=r['id']))
    # Playback channel belongs to the loudspeaker on that scene's side only.
    speakers={'E6 外':'E6 接应内侧','R1':'Q1 近接站','R2':'Q2 罐笼','R3':'Q3 调度','R4':'Q4 病房','R5':'Q5 回升','R6':'Q6 泵台'}
    for r in rows:
        for b in r['beats']:
            t=b['at_s']
            if 'recording' not in b:continue
            v=b['recording'];name=v['voice'];dest=speakers[r['zone'].split('→')[0]]
            if name=='旧调度':dest='R3 / P16 盘带机'
            if r['track']=='B' and (name.startswith('旧带') or name=='病区记录员'):dest='R4 / P22 屏下'
            if r['id']=='Q3810' and name!='北站':dest='R5 / H1 旁路'
            if r['id']=='Q4940':dest='R5 / H1 近声'
            if r['id']=='Q5110':dest='D56 接收侧，单侧放'
            if r['id'] in ('Q6710','Q6840','Q6920'):dest='E6 接应内侧'
            e=round(t+v['seconds'],3)
            events.append(dict(at_s=t,to_s=e,clock=stamp(t),end=stamp(e),bus='录音',source=v['take']+' '+name,dest=dest,speaker=name,text=v['text'],note=v['direction'],track=r['track'],cue=r['id']))
    events.sort(key=lambda e:(e['at_s'],e['track']))
    for j,e in enumerate(events):
        e['no']='B%02d'%(j+1)
        for n in events[:j]:
            if e['at_s']>=n['to_s']:continue
            assert e['track'] in ('A','B') and n['track']!=e['track'] and e['bus']==n['bus']=='录音',(e,n)
        bind(e['at_s'],e['track'])['buses'].append(e)
    inserts=[
    ('0605','H7',(3.33,4.39,1.15),'人影从袖口分开','V 已自撤。封闭侧内只走空袖，G1 另取许可'),
    ('4700','H11',(7.720,5.771,1.393),'P 虚握，H11 静置','手在 K 内停，臂线向夹层延长。不接触窗面'),
    ('4820','G5A',(6.402,6.03,1.34),'指示变白','仅光学提示，真实换线不存在'),
    ('4915.5','H6',(8.094,5.895,1.618),'人声切断后让出帽影','P 沿 K 西退，假帽在隔景内下落。预演 F1577 起见帽'),
    ('4916.125','H6',(8.094,5.895,.593),'接盘的软垫先接住帽子','F1588。帽影停住，电台声由拟音提供'),
    ('4916.542','H9',(7.720,5.897,1.080),'手套从柄下转落','F1598。末端余摆独立，预演 F1639 可见指尖。不能接在演员身上'),
    ('6440','H10',(2.040,6.496,1.130),'腕托就位，F 接衣袖','L 已由 W0 撤出，托架承重，S6 无人通过'),
    ('6447','H10',(2.259,6.496,1.147),'掌缘下移，假指轻落','只露一寸旧腕带，F 不抓指尖'),
    ('6630','H10',(2.259,6.496,1.147),'留腕，牵走棉衣','F 的手已离开支架，脚步声从门侧接过来')]
    props=[]
    for when,key,xyz,action,note in inserts:
        t=sec(when);r=bind(t,'ALL')
        obj=dict(cue=r['id'],at_s=t,clock=stamp(t),prop=key,xyz_m=xyz,action=action,note=note)
        props.append(obj);r['doubles'].append(obj)
    return events,props

def export(events,props,D,table):
    table(D/'戏内话路.csv',[['序','开始','最迟切走','起秒','止秒','线','事件','话路','声源','只送到','角色或录音','内容','单侧监听与收口']]+[[v[k] for k in ('no','clock','end','at_s','to_s','track','cue','bus','source','dest','speaker','text','note')] for v in events])
    table(D/'替件起点.csv',[['事件','时刻','绝对秒','替件','x m','y m','z m','动作','演出条件']]+[[v['cue'],v['clock'],v['at_s'],v['prop'],*v['xyz_m'],v['action'],v['note']] for v in props])

