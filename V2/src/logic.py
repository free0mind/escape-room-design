"""An offline tabletop exercise. Records conceptual consequences without ports,
numeric signals, timings for safety functions, or the ability to start equipment."""
from book import *
from itertools import product
P=D['05']
SEG=[
('J1','第四件棉衣','H / V7','独立横移、末衣短臂、软掌凸轮','柜内藏手，只用影和窄光'),
('T1','井舱升沉','X / 甲乙','两组三席同相，单联中线推筒','固定演，卷景与井铃给方向'),
('J5','星门卷景','P / V0','双向带基、卷筒和偏移监视','静止星门叠暗影，风与井铃接力'),
('J6','洗印百叶','K / V1','升降和翻角两路，分别确认','Q1 留剪影，M 隔景不靠片'),
('J3','留痕病床','K / V3','浮板偏心轮与软牵回枕','压痕影像和帘后手影'),
('J4','回风窗','K / V2','软网点动，独立替布松扣','固定露一角灰布，声移左下'),
('T2','放映俯仰','C / 甲乙','两组三席同相，各有横轴和保持','固定演，幕光过椅，保留快门'),
('J2','隔离闸','T / V4','独立白卷和闸卷，互斥','Q5 遮幅，留近手再断远景')]
UNIT={k:(name,site,verb,backup)for k,name,site,verb,backup in SEG}
AXES={'T1':('A B','Z','UP DOWN MID','侧高与推筒实际位'), 'T2':('A B','RX','FORE BACK LEVEL','通轴两端实际角'),
 'J1':('SLIDE FOLD HAND','LOCAL','STOW PARK','横移、末衣与掌的独立停位'),
 'J2':('WHITE GATE','REEL','WOUND UNROLLED','两卷边导位置与张紧'),
 'J3':('TRAY PILLOW','STROKE','HIGH LOW','浮板行程、枕牵回位'),
 'J4':('MESH TAB','LOCAL','PARK OUT','网片零位与替布已放'),
 'J5':('BELT','ROLL','REFERENCE','带边、张紧及圈位'),
 'J6':('HOIST ANGLE','LOCAL','DOWN UP','提带两侧与片角')}
WATCH={
 'T1':['整排转移结束，甲乙静止保持','现场逐人就座及可动资格都确认','两联独立位置、左右差及保持装置合格'],
 'T2':['整排转移结束，甲乙静止保持','现场逐人就座及可动资格都确认','两端角与相邻组差、独立制动合格'],
 'J1':['衣库无人，S0 工作口完好','末衣路径、吊挂与双手回收位有效'],
 'J2':['两侧固定透板与工作口完好','卷边无物，双侧确认且两卷互斥'],
 'J3':['床体无人，软牵线与手影隔离','浮板无阻、枕头行程有效'],
 'J4':['网后封边完好，V 和 L 已离开运动区','网前后均无真衣、手、头与头罩贴近'],
 'J5':['暗室 P 无人，罩内张力正常','端边与基准有效，无跑偏'],
 'J6':['窗后人员在隔离外','升降前验片角，合片前验双边下停']}
# Each request is an opportunity, never a command. A single motif can contain
# several subsequent show beats, none of which can retrigger it.
SLOTS=[
 ('J1','00:24','00:31','移一小格','横架预置，双手收好'),
 ('J1','01:07','01:17','翻掌及末衣回收','末衣在内，保留离窗余量'),
 ('J1','01:19','01:33','遮光复位','场内无接近，掌已回藏'),
 ('J5','08:00','10:26','向上卷景','上行基准，09:12 星门入画'),
 ('T1','08:39','08:46','下井试感','先核静坐，幅度小于主动作'),
 ('T1','09:12','09:22','下井主动作','两联同相，+19 至 -19 mm，归零'),
 ('J6','22:01','22:11','投影位','先降后合，不穿越托框'),
 ('J6','24:02','24:08','留底片缝','下停确认，角度略开'),
 ('J6','26:38','26:48','显形及合片','翻平再上提，双边下停才合片'),
 ('J3','26:38','26:48','压痕与枕','先压后退，牵引回位'),
 ('J6','27:21','27:27','留开','片保持打开，沿下停透视'),
 ('J4','34:27','34:36','软网与道具布','演员退出运动态前只给阴影'),
 ('J2','46:57','47:08','白卷收起','闸卷已收，白卷在下缘'),
 ('T2','47:00','47:09','俯仰 A','小角度，前倾后回平'),
 ('T2','51:12','51:22','俯仰 B','名义 -1.3° 再回平'),
 ('J2','59:12','59:20','闸卷落下','白卷已收，闸卷在上缘'),
 ('J5','62:57','63:49','反向卷景','下行基准，回看星门'),
 ('T1','63:01','63:12','回程上井','回程席次复核，无固定需求才申请')]
def keyat(k,t):return k+'-'+t.replace(':','')
def slots():
    r=[]
    for k,a,b,label,choice in SLOTS:
        m=dict(window=keyat(k,a),unit=k,start=sec(a),end=sec(b),action=label,
             require=WATCH[k]+[choice],static=UNIT[k][3])
        assert m['end']>m['start'] and all(t['end']<=m['start']or t['unit']!=k for t in r)
        r.append(m)
    return r
def devicecalls(h):
    z=slots()
    for q in h['cues']:
        for u in q['devices']:
            k=u['id'];t=u['at']
            if k not in UNIT:continue
            w=next((v for v in z if v['unit']==k and v['start']<=t<v['end']),None)
            mode=('首拍申请'if w['start']==t else'段内画面')if w else'状态或预备'
            yield (q['id'],q['track'],sl(t),k,UNIT[k][1],u['call'],mode,w['window']if w else'—')
SHARED=[
 ('CENTRE','SC→本地','演出','STORY_TOKEN','本轮场次、场记、动作名与申请窗口','只取当次，漏发按静演，不补送'),
 ('CENTRE','本地→SC','回报','OBSERVE','观察、静演、运行、停稳或故障','没有回报视为状态未知，停演核实'),
 ('CENTRE','场监→本地','现场','SUPERVISE','现场观察者有效，当前一轮重新确认','缺人不授予动作，离位按保护预案'),
 ('CENTRE','本地→保护','现场','LOCAL_MODE','固定演、演出、检修状态选择','模式冲突时保持禁止'),
 ('CENTRE','场地→保护','保护','VENUE_CLEAR','场地中止与紧急状态，独立于演出网','场地处置优先，停演转应急'),
 ('CENTRE','操作点→保护','保护','STOP_A/B','独立停止输入及一致性监视','按风险确定停止功能并锁存'),
 ('CENTRE','本地→保护','现场','RESET_SEPARATE','现场复位请求，操作者在可见范围','复位无动作，必须重新确认'),
 ('CENTRE','保护→现场','保护','FAULT_LATCH','必要状态失效或不一致','保持禁止及现场故障标示'),
 ('CENTRE','电源→保护','保护','ENERGY_OK','控制电源与动能可用状态','失能保持独立，不自动回中'),
 ('CENTRE','场监→SC','演出','PAUSE','演出中止、切到工作灯及场地优先','不能靠暂停时间轴决定运动停启')]
SPECIAL={
 'J1':[('RACK','挂件、双掌收回和短臂不干涉'),('STORE','衣库无人，侧检修口受控')],
 'J2':[('FRONT_REAR','两块固定透板与侧检修口完整'),('ONE_REEL','另卷上停确认及互斥'),('SEL_EDGE','张紧、边导和卷侧无卡滞')],
 'J3':[('EMPTY','独立空床、无人进入'),('TETHER','枕牵无缠绕，浮板不顶死')],
 'J4':[('FIELD','活动区与前后分层完整'),('CAST_AWAY','演员已退出，替布独立于服装')],
 'J5':[('P_EMPTY','暗室无人、罩体完整'),('TRACK','带边与张紧正常')],
 'J6':[('CROSS','升降许可需验角度，合叶另验双边下停'),('LIFT_PAIR','双侧同步及独立防坠状态')]}
def ports():
    rows=list(SHARED)
    for k in UNIT:
        common=[('ENCLOSURE','防护、工作口或封套完整'),('CLEAR','该区人工视认与本地检测相符')]
        if k[0]=='T':common.extend([('SIT','每席、随身物和脚位现场复核'),('STATIC','固定席需求、旁路与退演约定'),('GROUP_MATCH','相邻三联状态、两组相位及两端差'),('TRANSFER','各组回中、静止且保持有效，待人员放行')])
        else:common.extend(SPECIAL[k])
        for name,role in common:
            rows.append((k,'本地→保护'if name!='TRANSFER'else'保护→场监','保护'if name not in ('SIT','CLEAR','STATIC','CAST_AWAY')else'现场',k+'.'+name,role,'看不清或无证据按未确认，不授予运行或放行'))
        ids,kind,end,desc=AXES[k]
        for v in ids.split():
            key=k+'.'+v+'.'
            watch=[
              ('本地→轴控','请求','MOTIF','获准后的本地动作代号','无获准动作不得起动'),
              ('测量→轴控','反馈','READ_'+kind,'工作位置或相位监视','不可信时停用，独立保护另判'),
              ('独立测量→保护','保护','MONITOR','独立核对，'+desc,'超出允许包络交保护功能'),
              ('保护→轴端','保护','INHIBIT','独立制止运动，制动与去扭矩顺序由专项确定','演出侧不可强制释放'),
              ('保持→保护','反馈','RETAINED','保持、制动或防坠结果','未保持不转移，转现场处置'),
              ('独立测量→保护','保护','AT_REST','独立静止判定','不明不许复位或转移'),
              ('驱动→本地','反馈','DIAG','本地故障、状态矛盾和超时','锁存，本场禁补动作')]
            for pin in end.split():watch.append(('位置→保护','保护','LIMIT_'+pin,'逻辑端位 '+pin,'越界、矛盾或无效按故障'))
            for d,level,code,risk,fail in watch:rows.append((k,d,level,key+code,risk,fail))
    assert len({r[3]for r in rows})==len(rows)
    return rows

class Table:
    """Immutable cue tickets. A local switch in this simulation is an assertion
    of an observed state, not a way of obtaining any physical permission."""
    def __init__(self):
        self.stage='未核';self.lock=None;self.used=set()
    def tick(self,action,slot,**kw):
        clean=kw.get('healthy',True)
        old=self.stage;token=slot['window']
        def need(*keys):return all(kw.get(k,False)for k in keys)
        if not clean or action in ['紧急','失电','反馈矛盾','途中断联','场地中止','保持丢失','人员进入']:
            self.stage='故障锁存';self.lock=None
            self.used.add(token)
        elif old=='故障锁存':
            if action=='人工复位'and need('known','local','empty','cause'):self.stage='未核'
        elif old=='演示动作':
            if action=='到点':self.stage='待停稳'
            elif action not in ('重复包','观察'):self.stage='故障锁存'
        elif old=='待停稳':
            if action=='停稳'and need('known','retained','terminal'):self.stage='已保持';self.lock=None
            elif action in ('超时','放行'):self.stage='故障锁存';self.lock=None
        elif action in ('申请','重复包'):
            if token in self.used:return self.stage
            self.used.add(token)
            if old=='已核' and self.lock==token and need('local','onbeat','unique','condition','available')and not kw.get('static',False):
                self.stage='演示动作'
            else:self.stage='静演';self.lock=None
        elif action=='现场复核':
            self.stage=('已核'if need('local','known','retained','startpos')and token not in self.used else'未核')
            self.lock=token if self.stage=='已核'else None
        elif action=='放行' and old in ('静演','已保持'):
            if need('local','known','retained','terminal','transfer'):self.stage='人工转移'
            else:self.stage='待核转移'
        elif old=='待核转移'and action=='停稳'and need('known','retained','terminal'):self.stage='已保持'
        return self.stage
def exercise(s):
    ready=dict(local=True,known=True,retained=True,startpos=True)
    ask=dict(local=True,onbeat=True,unique=True,condition=True,available=True)
    done=dict(known=True,retained=True,terminal=True)
    transit=dict(**done,local=True,transfer=True)
    clear=dict(known=True,local=True,empty=True,cause=True)
    def run(label,script,expected):
        q=Table();trace=[]
        for t,item in enumerate(script):
            act=item if isinstance(item,str)else item[0];meta={}if isinstance(item,str)else item[1]
            row=q.tick(act,s,**meta)
            trace.append(act+'→'+row)
            if t<len(expected)and expected[t]!=None:assert row==expected[t],(s,label,trace,expected)
        assert len(script)==len(expected)
        return s['window'],label,'  /  '.join(trace),q.stage,'符合'
    start=('现场复核',ready);entry=('申请',ask);release=('放行',transit);stop=('停稳',done)
    good=[start,entry,'到点',stop];yes=['已核','演示动作','待停稳','已保持']
    yield run('正常一轮',good,yes)
    yield run('重复请求不可重启',good+[entry],yes+['已保持'])
    yield run('没有现场复核',[entry],['静演'])
    yield run('错过首拍不可追补',[start,('申请',dict(ask,onbeat=False)),entry],['已核','静演','静演'])
    for title,key in [('观察者不在','local'),('帧号重复','unique'),('动作前提不合','condition'),('驱动未备','available')]:
        yield run(title,[start,('申请',dict(ask,**{key:False}))],['已核','静演'])
    yield run('选择静演',[start,('申请',dict(ask,static=True))],['已核','静演'])
    yield run('运行中重复',good[:2]+['重复包','到点',stop],yes[:2]+['演示动作','待停稳','已保持'])
    for act in ['紧急','失电','反馈矛盾','途中断联','场地中止','保持丢失','人员进入']:
        yield run(act+'后禁止自动恢复',good[:2]+[act,'恢复','人工复位',('人工复位',clear),start,entry],yes[:2]+['故障锁存','故障锁存','故障锁存','未核','未核','未核'])
    yield run('缺保持反馈超时',good[:3]+[('停稳',dict(done,retained=False)),'超时'],yes[:3]+['待停稳','故障锁存'])
    if s['unit'][0]=='T':
        yield run('演员发令也需转移复核',good+[('放行',dict(transit,transfer=False)),stop,release],yes+['待核转移','已保持','人工转移'])
        yield run('提前离席须处置',good[:3]+[release],yes[:3]+['故障锁存'])
        yield run('运行中要求放行',good[:2]+[release],yes[:2]+['故障锁存'])
        yield run('静演仍核全席',[start,('申请',dict(ask,static=True)),('放行',dict(transit,local=False))],['已核','静演','待核转移'])
def publish():
    assets=slots();rows=list(devicecalls(get()))
    assert {z['window']for z in assets}=={z[-1]for z in rows if z[-2]=='首拍申请'}
    for p in (D['02']/'走位').glob('*_时间轴.json'):
        assert rows==list(devicecalls(json.loads(p.read_text()))),p
    events=sorted(rows,key=lambda x:(x[2],x[1]))
    summary=[(q['window'],q['unit'],sl(q['start']),sl(q['end']),q['action'],' / '.join(q['require']),q['static'])for q in assets]
    tests=[v for q in assets for v in exercise(q)]
    csvfile(P/'演出触发与回报.csv','场记 路 时间 对象 地点 时间轴原文 属性 关联窗口'.split(),events)
    csvfile(P/'动作窗口.csv','窗口 对象 申请 最晚画面 动作 现场前提 静演替代'.split(),summary)
    csvfile(P/'功能信号表.csv','单元 方向 类型 名称 含义 不满足时'.split(),ports())
    csvfile(P/'桌面状态推演.csv','窗口 试题 过程 最后状态 预期检查'.split(),tests)
    savej(P/'逻辑接口.json',dict(nature='桌面推演，禁作设备数据',windows=assets,signals=[dict(zip('target edge layer label meaning lost'.split(),v))for v in ports()],checks=len(tests)))
    print('PROOF',len(assets),len(events),len(ports()),len(tests))
if __name__=='__main__':publish()
