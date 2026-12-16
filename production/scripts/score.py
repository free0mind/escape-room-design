from plan import BASE,OUT,DEPT,BUILD,devices,rooms
import re,json,csv,html,sys,collections,math,hashlib
D=DEPT['02']
S=DEPT['01']
R={'P':'马拉特','F':'阿妮娅','L':'莉达','M':'异变者','V':'维克托'}
rows=[]
def mm(t):return '%02d:%02d'%divmod(int(t),60)
def sec(t):return int(t[:2])*60+int(t[2:])
def txt(p,s):p.write_text(s.strip()+'\n',encoding='utf-8')
def dump(p,d):txt(p,json.dumps(d,ensure_ascii=False,indent=2))
def table(p,a):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerows(a)
source=(BASE/'production/design/cues.txt').read_text().strip().splitlines()
music={'M01':'逆风 · 棉布风噪与两度低弦','M02':'下井 · 咬齿不等拍','M03':'接线 · 继电器空节拍','M04':'两岸 · 两侧共用极低脉冲','M05':'回升 · 反向弓弦及锈轮','M06':'北闸 · 低音气柱渐变指雨'}
ducks={'0600','1030','1550','2500','2620','2930','3130','3810','4310','4910','4940','5640','6240','6320','6710','6750','6920'}
events={
'0000':'南侧风声带微风起','0040':'有向气流收细','0200':'停顿后增风','0710':'短掠过后断风','0600':'软袖收向翼内，停留至清场',
'1150':'带面初亮','1230':'标带上行','1310':'一次慢摆，标带同相','1350':'减速并停带','1510':'再次慢摆，标带落位',
'1900':'病区串线','2200':'闭叶','2300':'A 呼叫','2420':'开始旧带导入','2500A':'开窄缝','2500B':'录像脚步与指雨','2620A':'展叶','2620B':'停画与断磁','2650':'复闭','2730':'退回调度','2850':'手影亮，固定窗不动','2930':'互通一次后收麦','3130':'联络共号，仅 A 发主令',
'3810':'信号格窗预亮','3930':'层位下行','4030':'升沉一次与标带同步','4340':'光标步进','4420':'低幅重复一次','4820':'保持窗外肩麦，黄灯由室内切光代替',
'5240':'短试闸，归全开','6520':'双侧收口，保持至清场'}
actionsuffix=['转身试呼救，回头。','停，拉回话筒','看见液迹立刻收手','下压，肩膀一起吃力','按下回放','扶上固定扶手','看教授手势','自行西退，夹层替帽接力，话筒切断','慢慢后退']
for line in source:
    if line.startswith('#') or not line:continue
    if line.startswith('@'):
        side,loc,mu,title=line[1:].split(' ');continue
    cols=[v.strip(' -') for v in line.split('|')];assert len(cols)==12
    t,head,guest,*cast,audio,light,fx,ready=cols
    k=t+('' if side=='ALL' else side)
    active={}
    for role,s in zip(R,cast):
        if not s:continue
        a,_,q=s.partition('：')
        after=''
        if '向 A 回话：' in q:
            q=q.replace('向 A 回话：',' / ');a+='，第二句向 A 回话'
        for tail in actionsuffix:
            if q.endswith(tail):after=tail;q=q[:-len(tail)]
        active[role]=dict(blocking=a,dialogue=q,then=after)
    do=[]
    for m in fx.split('+') if fx else []:
        assert m in devices and (k in events or t in events),(t,m)
        do.append(dict(id=m,xy_m=devices[m],command=events.get(k,events.get(t)),go='MASTER' if side!='B' or m!='RF' else 'FOLLOW_A'))
    rows.append(dict(id='Q'+k,from_s=sec(t),start=mm(sec(t)),track=side,zone=loc,beat=head,player=guest,actors=active,trigger=do,gate=ready,music=mu,level='让白／环境先行' if t in ducks else '极低底床',sfx=audio,light=light))
rows.sort(key=lambda r:(r['from_s'],r['track']))
times=sorted(set([r['from_s'] for r in rows]+[4200]))
for i,r in enumerate(rows):
    t=r['from_s'];u=times[times.index(t)+1];r.update(to_s=u,end=mm(u),duration_s=u-t)
    if r['id']=='Q0800':r['zone']='R1→R2'
    if r['id']=='Q1800':r['zone']='R2→R3'
    if r['id']=='Q2300B':r['zone']='R3→K→R4'
    if r['id']=='Q3330A':r['zone']='R3→K'
    if r['id']=='Q3430A':r['zone']='K→R5'
    if r['id']=='Q3430B':r['zone']='R4→R5'
    if r['id']=='Q5110':r['zone']='R5→R6'
    if r['id']=='Q6840':r['zone']='R6→E6'
    if r['id']=='Q6920':r['zone']='E6 外'
for k in ['A','B']:
    a=[r for r in rows if r['track'] in ('ALL',k)]
    assert a[0]['from_s']==0 and a[-1]['to_s']==4200 and all(i['to_s']==j['from_s'] for i,j in zip(a,a[1:]))
    assert sum(r['duration_s'] for r in a)==4200
for t in times[:-1]:
    z=[q for q in rows if q['from_s']==t];assert len(z)==(2 if 1380<=t<2130 else 1)
    if len(z)==2:assert not (z[0]['actors'].keys() & z[1]['actors'].keys())
assert len(set(r['id'] for r in rows))==len(rows)
def stamp(v):
    v=round(v,3)
    return mm(v)+(('%.3f'%(v%1))[1:].rstrip('0') if v%1 else '')
def collect_beats():
    entries={}
    for raw in (BASE/'production/design/beats.txt').read_text().splitlines():
        if not raw or raw.startswith('#'):continue
        code,*rawbeat=raw.split('|')
        assert 'Q'+code not in entries
        entries['Q'+code]=rawbeat
    assert len(entries)==len(rows)
    for r in rows:
        marks=[];spoken=[];gos=[]
        for raw in entries[r['id']]:
            t,txt=raw.split(' ',1)
            d=float(t);ts=r['from_s']+d
            assert 0<=d<r['duration_s'] and (marks[-1]['offset_s']<d if marks else d==0),r['id']
            if d.is_integer():d=int(d);ts=int(ts)
            actor=None;line='';ids=[]
            m=re.search(r'@([PFVM])([12]?)',txt)
            if m:
                actor,part=m.groups();line=r['actors'][actor]['dialogue'].split(' / ')[int(part or 1)-1]
                assert line,(r['id'],actor)
                spoken.append(actor)
                txt=txt.replace(m.group(),actor+' ').replace('  ',' ')
            if '^' in txt:
                ids=[j['id'] for j in r['trigger']];assert ids
                gos.append(ts);txt=txt.replace('^','')
            vo='!' in txt
            txt=txt.replace('!','')
            marks.append(dict(at_s=ts,clock=stamp(ts),offset_s=d,action=txt,speaker=actor,line=line,voice_over=vo,device=ids))
        assert sorted(set(spoken))==sorted(k for k,v in r['actors'].items() if v['dialogue']),(r['id'],spoken)
        assert len(gos)==int(bool(r['trigger'])),(r['id'],gos)
        for j in r['trigger']:j.update(target_s=gos[0],clock=stamp(gos[0]))
        for z,end in zip(marks,[x['at_s'] for x in marks[1:]]+[r['to_s']]):z['next_s']=end
        r['beats']=marks
collect_beats()
def recordings():
    spec={}
    for raw in (BASE/'production/design/voice.txt').read_text().splitlines():
        if not raw or raw.startswith('#'):continue
        info,line,how=raw.split('|')
        id_,at,dur,who=info.split()
        spec['Q'+id_,int(at)]={'voice':who,'seconds':float(dur),'text':line,'direction':how}
    result=[]
    for r in rows:
        for m in r['beats']:
            if m['voice_over']:
                v=spec.pop((r['id'],m['offset_s']))
                next_voice=min([n['at_s'] for n in r['beats'] if n['at_s']>m['at_s'] and (n['voice_over'] or n['speaker'])]+[r['to_s']])
                assert v['seconds']<=next_voice-m['at_s'],(r['id'],m,v)
                v.update(take=f'VO{len(result)+1:02d}')
                m['recording']=v
                result.append([v['take'],r['id'],r['track'],m['clock'],m['at_s'],v['seconds'],v['voice'],v['text'],v['direction']])
    assert not spec
    return result
vo=recordings()
from relief import option as relief
def media_refs():
    from shots import items
    from plan import props
    videos=[]
    from shaft import shows as wall_films
    for unit,name,code,duration,tag,keylabel,note in [*wall_films,
      ('P22','病区旧带','Q2420B',126,'P22','床头 4∶3','前 33 秒是走带与失锁。25:00 旧带接入，26:20 带尾女声，26:26 灭屏。中间不重播。'),
      ('P14','昨夜试线','Q2810A',80,'P14','调度台 4∶3','28:29 暂停，28:38 倒带，28:50 左下角回退。倒带效果已入画，不再人工拖拽。'),
      ('G6','北闸纱幕','Q6000',40,'G6V','北闸隔景纱','取 P14 同视角的剪影，只发媒体。禁止与 G6 景门运动关联。')]:
        pr=props[unit];q=next(r for r in rows if r['id']==code)
        videos.append(dict(key=tag,kind='戏内媒体',title=name,from_s=q['from_s'],to_s=q['from_s']+duration,cue=code,track=q['track'],zone=q['zone'],screen=keylabel,xy_m=[pr['x'],pr['y']],file=f'06_素材/放映带/{unit}_{name}.mp4',note=note))
    q=next(r for r in rows if r['id']=='Q5320')
    pr=props['G6']
    assert q['from_s']+36==relief['start']
    videos.append(dict(key='G6F',kind='备用影版',title='回风替影',from_s=relief['start'],to_s=relief['end'],cue=q['id'],track='ALL',zone='R6',screen='北闸隔景纱 · 与真人互斥',xy_m=[pr['x'],pr['y']],file='06_素材/放映带/G6_回风替影.mp4',note=relief['detail']))
    for shot in items():
        q=next(r for r in rows if r['id']==shot['cue'])
        videos.append(dict(key='POV'+shot['tag'],kind='玩家预演',title=shot['title'],from_s=q['from_s'],to_s=q['from_s']+10,cue=q['id'],track=q['track'],zone=q['zone'],screen='审片用',xy_m=None,file='08_预演/'+shot['video'],note=shot['hint']))
    for r in rows:
        r['media']=[i['key'] for i in videos if i['from_s']<r['to_s'] and r['from_s']<i['to_s'] and r['track']==i['track']]
    return sorted(videos,key=lambda i:i['from_s'])
refs=media_refs()
def review_refs():
    """Silent inline previews on the live clock. Original files and live cues are immutable."""
    windows=[]
    for item in refs:
        name=item['key']
        def take(start,stop,anchor,when,title=None,note=None,tag=name,cue=item['cue']):
            # All movies are 24 fps. Map inclusive first and exclusive last to integer show frames.
            a=when*24+start-anchor
            b=a+stop-start
            windows.append(dict(item,media_key=name,key=tag,cue=cue,title=title or item['title'],
                                note=note or item['note'],from_s=a/24,to_s=b/24,
                                from_frame0=a,to_frame0=b,source_frame0=start,end_frame0=stop,
                                anchor_frame0=anchor,anchor_s=when,fps=24))
        if name=='POV04':
            take(0,240,140,1775,note='29:35 两线同一声雷。病房从上一段尾声起画，留足伸手的时间。')
        elif name=='POV08':
            take(0,142,99,3814,'换天气 · 补雷','63:34 妹妹补雷。留在现场时钟，递盆、取衣和退光期间请看台本。')
            take(142,240,142,3922,'换天气 · 收闸','65:22 从暗切处接回。现场仍须确认清场，闸声跟随真实回读。','POV08G','Q6520')
        else:
            take(0,24*(item['to_s']-item['from_s']),0,item['from_s'])
    return sorted(windows,key=lambda i:i['from_frame0'])
review=review_refs()
def sync_table():
    def stamp(f):
        return f'{f//1440:02d}:{f//24%60:02d}:{f%24:02d}'
    table(D/'并轨画面同步.csv',
          [['预览段','源编号','时间线索引','线','段名','现场入 MM:SS:FF','现场出 不含','现场入 s','现场出 s','源首帧 0起','源尾界 不含','锚点帧','锚点现场','fps','路径','要点']]+
          [[w['key'],w['media_key'],w['cue'],w['track'],w['title'],stamp(w['from_frame0']),stamp(w['to_frame0']),f"{w['from_s']:.6f}",f"{w['to_s']:.6f}",w['source_frame0'],w['end_frame0'],w['anchor_frame0'],mm(w['anchor_s']),w['fps'],w['file'],w['note']] for w in review])
import lighting
optics=lighting.apply(rows)
def sound_sync():
    from foley import sonic,titles,chapters
    assert set(sonic)=={r['id'] for r in rows}
    for r in rows:
        key,a,b,_=next(z for z in chapters if z[1]<=r['from_s']<z[2] and z[-1]==r['track'])
        assert r['to_s']<=b
        r['rehearsal']=dict(clip='06_素材/排演声场/'+key+'.m4a',from_in_clip_s=r['from_s']-a,to_in_clip_s=r['to_s']-a)
        r['foley']=[]
        for offset,kind,pan,gain in sorted(sonic[r['id']],key=lambda x:x[0]):
            assert 0<=offset<r['duration_s'] and -1<=pan<=1
            t=r['from_s']+offset
            r['foley'].append(dict(at_s=t,clock=stamp(t),offset_s=offset,name=titles[kind],clip_s=round(t-a,3),kind=kind,pan=round(pan,3),gain=round(gain,3)))
    return [dict(track=tr,clip='06_素材/排演声场/'+key+'.m4a',from_s=a,to_s=b) for key,a,b,tr in chapters]
score_clips=sound_sync()
import signals
plot_buses,doubles=signals.routes(rows,stamp)
from portals import schedule as manual_portals
portal_plan=manual_portals()
# Reference points for door-side crew. A theatre call can never actuate a leaf.
for r in rows:
    r['manual_portals']=[]
    for z in portal_plan:
        for phase,title in [('opening','扫区清人，手动让扇'),('parked','确认开位并保持'),('closing','队尾报清后收扇'),('clear','核对收妥，无锁')]:
            t=z[phase+'_s']
            if not r['from_s']<=t<r['to_s']:continue
            if r['track']!='ALL':
                who=('A' if z['portal']=='S5' or z['portal']=='S3' and t>1450 else 'B')
                if who!=r['track']:continue
            r['manual_portals'].append(dict(at_s=t,clock=mm(t),portal=z['portal'],action=title))
    r['manual_portals'].sort(key=lambda m:m['at_s'])
assert sum(len(r['manual_portals']) for r in rows)==4*len(portal_plan)
pulses=sorted([(m['at_s'],r['track'],r,m) for r in rows for m in r['beats']],key=lambda p:p[:2])
def details(r):
    return '   /   '.join(b['clock']+' '+b['action']+('「'+b['line']+'」' if b['line'] else '')+('〔'+b['recording']['voice']+'〕「'+b['recording']['text']+'」' if b['voice_over'] else '') for b in r['beats'])

def phrase(rr,k):
    if k not in rr['actors']:return ''
    a=rr['actors'][k];return a['blocking']+('「'+a['dialogue']+'」' if a['dialogue'] else '')+a['then']
def trig(r):return ('+'.join(k['id'] for k in r['trigger'])+' '+('↳' if r['trigger'][0]['go']=='FOLLOW_A' else '')+r['trigger'][0]['command']) if r['trigger'] else ''
def tablerow(r):
    return [r['id'],r['start'],r['end'],r['duration_s'],r['track'],r['zone'],r['beat'],r['player'],*[phrase(r,k) for k in R],trig(r),r['gate'],r['music']+' '+r['level'],r['sfx'],r['light'],details(r),'   /   '.join(t['clock']+' '+t['group']+' '+t['direction']+' '+t['focus']+'〔'+t['avoid']+'〕' for t in r['lx'])]
header=['事件','起','止','秒','线','房间','段落','玩家行动',*R.values(),'设备请求','起点许可','音乐','效果声及画外人声','灯光','分秒提示','试光跟点']
if __name__=='__main__':
    table(D/'屏幕与预演时点.csv',[['类型','位置','片名','开始','止','秒','起始事件','线','目标','设备 X m','Y m','路径','使用说明']]+[[x['kind'],x['key'],x['title'],mm(x['from_s']),mm(x['to_s']),x['to_s']-x['from_s'],x['cue'],x['track'],x['screen'],*(x['xy_m'] or ('','')),x['file'],x['note']] for x in refs])
    sync_table()
    signals.export(plot_buses,doubles,D,table)
    table(S/'画外音录制本.csv',[['录音号','事件','线','开口','绝对秒','目标秒','音源','原词或人声动作','录音要求']]+vo)
    print(len(vo),'recorded,',len(rows),len(times)-1,'slices',sum(len(r['trigger']) for r in rows),'requests')
    lighting.tables(rows,optics)
    dump(D/'show.json',dict(lighting=optics,title='十二号站',rev='12.1',duration_s=4200,unit='s',timing='左闭右开，开演为零，人工跟随；不接控制器',origin='SW, +X east +Y north, metres',roles=R,music=music,media=refs,review_windows=review,alternates=[relief],rehearsal=score_clips,manual_portals=portal_plan,positions="03_CAD/走位点列.json",lane="02_时间轴/K_调度.json",cue_times="时钟的十进制小数是相对秒的小数部分。foley.pan 左负右正，gain 是拟音相对倍率。",cues=rows))
    table(D/'全轨表.csv',[header]+list(map(tablerow,rows)))
    table(D/'设备点表.csv',[['cue','窗口起','目标给行','线','设备','X(m)','Y(m)','动作','主从','许可']]+[[r['id'],r['start'],p['clock'],r['track'],p['id'],*p['xy_m'],p['command'],p['go'],r['gate']] for r in rows for p in r['trigger']])
    table(D/'分秒提示.csv',[['时码','绝对秒','线','事件','片内偏移秒','地点','分秒动作','开口','原话','画外人声入口','关联声景','目标设备','许可']]+[[m['clock'],t,side,r['id'],m['offset_s'],r['zone'],m['action'],R.get(m['speaker'],''),m['line'],'入' if m['voice_over'] else '',(m['recording']['take']+' '+m['recording']['voice']+'「'+m['recording']['text']+'」') if m['voice_over'] else '','+'.join(m['device']),r['gate'] if m['device'] else ''] for t,side,r,m in pulses])
    table(S/'说话时点.csv',[['时码','演员','线','事件','原话','演法']]+[[m['clock'],R[m['speaker']],side,r['id'],m['line'],m['action']] for t,side,r,m in pulses if m['speaker']])
    table(S/'角色分本.csv',[['角色','cue','时间','局部','地点','表演走位','台词','后续','对手及环境提示']]+[[R[k],r['id'],r['start'],r['track'],r['zone'],a['blocking'],a['dialogue'],a['then'],r['sfx']] for k in R for r in rows if (a:=r['actors'].get(k))])
def svgtime():
    from html import escape as esc
    W=1680;mh=104;H=272+len(times[:-1])*mh+130
    paper='#f1ede1';ink='#152829';petrol='#145d5d';rust='#a33a20';red='#ee633d'
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>十二号站 · 全时长排演</title><rect width="100%" height="100%" fill="{paper}"/><g font-family="PingFang SC,Microsoft YaHei,sans-serif">']
    def rect(x,y,w,h,c):out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def tx(x,y,t,c=ink,f=19,wt=400):out.append(f'<text x="{x}" y="{y}" font-size="{f}" fill="{c}" font-weight="{wt}">{esc(str(t))}</text>')
    def route(d,c,w=3):out.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none"/>')
    def wrap(v,k):
        line='';x=0
        for ch in v:
            if x+(1 if ord(ch)>255 else .6)>k:yield line;line='';x=0
            x+=1 if ord(ch)>255 else .6;line+=ch
        yield line
    rect(0,0,W,214,ink);rect(0,0,16,214,red)
    tx(58,54,'S T A T I O N    1 2       /       SHOW CALL     01—119', '#91c4bb',20,600)
    tx(54,132,'十二号站     演出流程',paper,57,700)
    tx(56,180,'时间自上而下，按事件分行。时长见左栏。每行先核许可，再由舞监给行。',paper,21)
    tx(1180,80,'70′ 00″',paper,58,700);tx(1184,125,'4–7  人    /    5  演员    /    2  路',paper,22)
    tx(1184,171,'23′ 00″    分组      →      35′ 30″    汇合',red,19,600)
    tx(54,251,'起点 / 时长',petrol,19,600);tx(235,251,'区域与事件',petrol,19,600);tx(538,251,'玩家行动  /  听觉线索',petrol,19,600);tx(1126,251,'角色  ·  音乐  ·  设备  /  许可',petrol,19,600)
    for i,t in enumerate(times[:-1]):
        y=272+i*mh;group=[r for r in rows if r['from_s']==t];a=group[0]
        if i%2==0:rect(0,y,W,mh,'#e8e4d7')
        rect(0,y+mh-1,W,1,'#cccabb')
        tx(55,y+43,mm(t),ink,26,700);tx(58,y+77,str(a['duration_s'])+' s','#506462',17)
        if t==1380:route(f'M175 {y-12} H908 V{y}',rust,4)
        if t==2130:route(f'M908 {y} H175',rust,4)
        for r in group:
            dual=len(group)>1;side=r['track'];colr=rust if side=='B' else petrol
            x=908 if side=='B' else 175
            route(f'M{x} {y} v{mh}',colr,4)
            out.append(f'<g id="{r["id"]}"><title>'+esc(' / '.join(str(k) for k in tablerow(r)))+'</title>')
            out.append(f'<circle cx="{x}" cy="{y+36}" r="10" fill="{colr}" stroke="{paper}" stroke-width="3"/>')
            if dual:tx(x+25,y+42,r['id']+'   '+r['zone']+'   '+r['beat'],colr,21,700)
            else:tx(x+25,y+41,r['id']+'   '+r['beat'],colr,20,700)
            if dual:
                tx(x+25,y+70,r['player'],ink,16)
                tx(x+25,y+93,' '.join(r['actors'])+'   '+r['music']+'   '+trig(r)+'  ·  '+r['gate'],colr,13.5)
            else:
                tx(x+26,y+75,r['zone']+'   '+rooms.get(r['zone'],['转场'])[0],ink,17)
                for j,v in enumerate([r['player'],r['sfx']]):
                    for l,line in enumerate(wrap(v,30)):
                        tx(538,y+23+43*j+19*l,line,ink if not j else '#485e5d',17)
                tx(1126,y+25,' '.join(r['actors'])+'   /   '+r['music']+'   '+r['level'],petrol,16,600)
                tx(1126,y+56,trig(r) or r['light'],rust if r['trigger'] else ink,17,600)
                tx(1126,y+85,r['gate'],'#42504b',17)
            out.append('</g>')
    rect(0,H-130,W,130,ink);tx(55,H-70,'70:00   ■    全员交接       /        任何时候出现异常，退出戏内逻辑，按现场应急程序接管。',paper,24,600)
    tx(55,H-27,'P  马拉特        F  阿妮娅        L  莉达        M  异变者        V  维克托       ·       双线共享射频联络，A 主发，B 跟随。完整台词见并轨排练本。','#b7dbd2',18)
    out.append('</g></svg>')
    txt(D/'70分钟流程图.svg','\n'.join(out))
if __name__=='__main__':svgtime()
if __name__=='__main__':
    page=(BASE/'production/design/call.html').read_text()
    for key,val in [('DATA',rows),('ROLES',R),('MUSIC',music),('MEDIA',review)]:page=page.replace('__'+key+'__',json.dumps(val,ensure_ascii=False))
    txt(D/'并轨排练本.html',page)
