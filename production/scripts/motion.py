"""Offline dimensional reasoning, animated cue profiles & failure exercises.
No field bus, pins, motor control, live feedback or actuator connection.
"""
from plan import *
import louvres as fins
from score import table,dump,rows,mm
from math import sin,cos,radians,asin,degrees,hypot
from dataclasses import dataclass,replace
D=DEPT['05']
roll=[(0,0),(1.2,0),(2.6,1.55),(4.55,-1.6),(6.5,1.25),(8.5,0),(10,0)]
heave=[(0,0),(1.25,0),(4.55,54),(5.28,54),(6.50,8),(7.65,22),(9,0),(10,0)]
shut=[(0,0),(142/24,0),(227/24,1),(10,1)]
def val(knots,t):
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if a<=t<=b:
            d=(t-a)/(b-a)
            return x+(y-x)*d*d*(3-2*d)
    return knots[0][1] if t<0 else knots[-1][1]
def speed(knots):return max(abs(v-u)*1.50/(b-a) for (a,u),(b,v) in zip(knots,knots[1:]))
def accel(knots):return max(abs(v-u)*6/(b-a)**2 for (a,u),(b,v) in zip(knots,knots[1:]))
def profile(t,scale=1):
    deg=scale*val(roll,t);q=val(shut,t)
    a=radians(deg);rise=490*sin(a)
    angle=degrees(asin(rise/20))
    return [round(k,5) for k in (t,deg,rise,angle,-rise,scale*val(heave,t),q,943,958-385*q,973-770*q)]
# Right hand, local frame. Left G6 is its mirror.
def study():
    zz=[profile(t/20) for t in range(201)]
    assert zz[0][1:6]==zz[-1][1:6]==[0.0]*5
    assert all(0<=r[5]<=54 and -1.6<=r[1]<=1.55 for r in zz)
    assert all(r[9]>195 and r[7]==943 for r in zz)
    table(D/'动作参考_三段独立十秒.csv',[['各片局部秒','02_T1绕Y_度','02_主动侧端升程mm','02_假设偏心角度','02_从动侧升程mm','05_T2升程mm','08_G6进度','08_固定中心mm','08_中页中心mm','08_前页中心mm']]+zz)
    output={'scope':'数学预演，未计入负载、变形、公差、故障、停车距离和人体实际包络，不构成控制参数。',
            'T1':dict(knots_s_deg=roll,peak_deg_s=speed(roll),peak_deg_s2=accel(roll),offset_peak_mm=490*sin(radians(1.6)),edge_heave_mm=789*sin(radians(1.6)),pin_x_slip_mm=490*(1-cos(radians(1.6))),cam_deg=degrees(asin(490*sin(radians(1.6))/20))),
            'T2':dict(knots_s_mm=heave,peak_mm_s=speed(heave),peak_mm_s2=accel(heave)),
            'G3':dict(pitch_mm=192,diagonal_mm=hypot(18,189),margin_mm=192-hypot(18,189)),
            'G6':dict(knots_s_progress=shut,peak_mm_s=770*speed(shut),centres_start_mm=zz[0][7:],centres_end_mm=zz[-1][7:],face_gap_mm=406-390,depth_pitch_mm=118,depth_margin_mm=118-63-36)}
    stats=fins.sweep();assert min(stats.values())>0
    output['G3'].update(arm_mm=fins.arm*1e3,index_deg=-degrees(fins.index),knots_frame_deg=fins.keys,rectangular_sweep_mm={k:round(v*1000,5) for k,v in stats.items()})
    assert output['G3']['margin_mm']>0
    dump(D/'运动计算.json',output);return output

# Simplified logical contract for tabletop rehearsals. Each instance covers one requested axis.
@dataclass(frozen=True)
class State:
    phase:str='INHIBITED'
    last:int=0
    held:bool=False
@dataclass(frozen=True)
class Context:
    area_clear:bool=True
    stationary:bool=True
    retained:bool=True
    e_ok:bool=True
    protection_ok:bool=True
    feedback_ok:bool=True
    operator:bool=True
    comm_ok:bool=True
    supply_ok:bool=True
    owner:bool=True
    enabled:bool=True
    passenger_ok:bool=True
    in_time:bool=True
    completion:bool=False
    home:bool=True
    fault_reviewed:bool=False
    ack_clear:bool=False
def evolve(s,msg,ctx=Context(),seq=0):
    '''A token is consumed even if it was passed at the wrong instant.'''
    fresh=seq>s.last and msg=='request'
    t=replace(s,last=max(seq,s.last) if msg=='request' else s.last)
    valid=ctx.e_ok and ctx.protection_ok and ctx.feedback_ok and ctx.comm_ok and ctx.supply_ok and ctx.in_time
    allowed=ctx.owner and ctx.area_clear and ctx.passenger_ok and ctx.operator and ctx.enabled
    rest=ctx.stationary and ctx.retained
    if not valid or msg=='abort' or (s.phase in ('ARMED','MOVING','CHECK') and not allowed):
        return replace(t,phase='STOP_LATCH',held=False)
    if s.phase=='STOP_LATCH':
        if msg=='ack' and ctx.fault_reviewed and rest and ctx.ack_clear and ctx.home and ctx.operator and ctx.area_clear:return replace(t,phase='INHIBITED')
        return t
    if s.phase in ('STATIC','READY') and not (rest and ctx.home):
        return replace(t,phase='STOP_LATCH',held=False)
    if not ctx.enabled and rest and ctx.home and s.phase in ('INHIBITED','READY','STATIC'):
        return replace(t,phase='STATIC')
    if s.phase=='STATIC':
        return replace(t,phase='INHIBITED') if msg=='reset' and rest and ctx.operator else t
    if s.phase=='INHIBITED':
        if msg=='reset' and rest and ctx.home and ctx.operator:return replace(t,phase='READY')
        return t
    if s.phase=='READY':
        if msg=='arm' and allowed:return replace(t,phase='ARMED')
    if s.phase=='ARMED':
        if not rest or not ctx.home:return replace(t,phase='STOP_LATCH')
        if fresh:return replace(t,phase='MOVING')
    if s.phase=='MOVING' and ctx.completion:return replace(t,phase='CHECK')
    if s.phase=='CHECK' and rest:
        if not ctx.home:return replace(t,phase='STOP_LATCH')
        return replace(t,phase='COMPLETE',held=True)
    if s.phase=='COMPLETE':
        if not rest or not ctx.home:return replace(t,phase='STOP_LATCH',held=False)
        if msg=='reset':return replace(t,phase='INHIBITED',held=False)
    return t
def exercises():
    checks=[]
    def test(label,events,end,reason):
        s=State();path=[s.phase];activity=[]
        for ev in events:
            msg=ev[0];seq=ev[1] if len(ev)>1 else 0
            patch=ev[2] if len(ev)>2 else {}
            ctx=replace(Context(),**patch)
            s=evolve(s,msg,ctx,seq)
            activity.append(msg+(' #'+str(seq) if seq else '')+(' '+','.join(k+'='+str(int(v)) for k,v in patch.items()) if patch else ''))
            path.append(s.phase)
        assert s.phase==end,(label,path)
        checks.append([len(checks)+1,label,' / '.join(activity),' → '.join(path),end,'吻合',reason])
    R=('reset',);A=('arm',);G=('request',1);D0=('sample',0,dict(completion=True));C=('sample',)
    m=[R,A,G];passed=m+[D0,C]
    test('单次闭环',passed,'COMPLETE','到目标后还需静止与保持回读')
    test('乱序口令',[G,R,A,G],'ARMED','旧序号不补发')
    test('单按复位',[R],'READY','复位不启动')
    test('未武装',[R,G],'READY','未许可的请求消费后失效')
    test('短时失位',[R,A,('request',1,{'area_clear':False}),C,G],'STOP_LATCH','重入后仍锁存')
    test('连续重复',passed+[G],'COMPLETE','不能二次启动')
    test('单次结束再来新号',passed+[('request',2)],'COMPLETE','每次单独复位和武装')
    test('双次独立给行',passed+[R,R,A,('request',2)],'MOVING','第二次有独立复核')
    test('无参与意向',[('reset',0,dict(enabled=False)),G],'STATIC','各组三联席可单独保持静止')
    test('人员未通过',[R,('arm',0,dict(passenger_ok=False)),G],'READY','无有效允许')
    test('观众占用廊道',[R,('arm',0,dict(owner=False)),G],'READY','K 过街时景效不获准')
    test('残余速度',m+[D0,('sample',0,dict(stationary=False))],'CHECK','无可离席回报')
    test('保持未回读',m+[D0,('sample',0,dict(retained=False))],'CHECK','保持等待，若超时则进入停止锁存')
    test('停止后再按启动',m+[('abort',),('request',2)],'STOP_LATCH','普通 GO 不解除锁存')
    test('掉电恢复后只按复位',m+[('sample',0,dict(supply_ok=False)),R],'STOP_LATCH','故障需现场排除并另行确认')
    test('非目标位误报',m+[D0,('sample',0,dict(home=False))],'STOP_LATCH','目标不一致，禁止自动回位')
    test('审查清除',m+[('abort',),('ack',0,dict(fault_reviewed=True,ack_clear=True))],'INHIBITED','恢复仍禁止运动')
    static=[('reset',0,dict(enabled=False))]
    test('静态座组出现移动',static+[('sample',0,dict(stationary=False))],'STOP_LATCH','停演核查，保持静止并非仅靠停用标志')
    test('静态时失去保持',static+[('sample',0,dict(enabled=False,retained=False))],'STOP_LATCH','不得认为乘员可以离席')
    test('未在目标却选静态',[R,('sample',0,dict(home=False,enabled=False))],'STOP_LATCH','不能用静态选项掩盖异常')
    test('未到位时按禁止',[('reset',0,dict(home=False,enabled=False))],'INHIBITED','无法确认受控位置，不许宣称静态就绪')
    test('没有现场人员确认',m+[('abort',),('ack',0,dict(operator=False,fault_reviewed=True,ack_clear=True))],'STOP_LATCH','未确认前保持停止锁存')
    test('区域仍被占用',m+[('abort',),('ack',0,dict(area_clear=False,fault_reviewed=True,ack_clear=True))],'STOP_LATCH','独立人员核查前不可清除')
    test('撤销后立刻重号',[R,A,('request',1,dict(operator=False)),R,G],'STOP_LATCH','复位不消除停止锁存')
    test('完成后装置失位',passed+[('sample',0,dict(home=False))],'STOP_LATCH','完成回报失效，须应急处置')
    for field,label in [('e_ok','急停'),('operator','操盘撤销'),('protection_ok','防护异常'),('feedback_ok','反馈矛盾'),('comm_ok','通讯丢失'),('supply_ok','动力丢失'),('owner','窗口权变更'),('area_clear','闯入隔区'),('passenger_ok','乘员变化'),('in_time','动作超时'),('enabled','中途改静态')]:
        test('动作中 / '+label,m+[('sample',0,{field:False}),C],'STOP_LATCH','请求停止并保持，禁止自启。不能据此证明硬件止动有效')
    table(D/'离线推演.csv',[['号','模拟条件','输入序列','抽象状态轨迹','预期末状态','逻辑比较','解释']]+checks)
    return len(checks)
def signals():
    safety=[
    ['ES / FIRE','场内及控台中止、消防接管','独立保护层／应急系统','接管时演出静音、工作照明、停止与保持请求，疏散设施独立运行','全部'],
    ['PANEL','各侧防护状态、检修罩','保护层','覆盖破坏或反馈不一致时停演','有运动的装置'],
    ['PASS','按组逐席人工核验、乘员与约束状态','当地主管及保护层','按厂家证实的方案核验占用、姿态、约束与可退出，任一不确定禁止动态','T1A/B T2A/B'],
    ['ZONE','运动边界、演员区与受控作业区','保护层及现场观察','人员处于非许可区域时不得动作','全动件'],
    ['POS1 / POS2','独立位置或行程回读','保护层','矛盾、超限或失效，进入停止锁存','载客及运动景'],
    ['VEL / HOLD','静止证实、保持与锁定回读','保护层','未证实均无可进出信号，异常转人工救援','全部动件'],
    ['SAFE_STOP','保护层','专用驱动与保持件','按设备风险评估实现受监控安全停机并保持载荷，不能只切扭矩','全部动件'],
    ['ISOLATE','现场维护隔离','能源边界','检修时隔离能量并验证无危险残余运动，演出软件无解锁权限','全部动件']]
    ordinary=[
    ['OWN','舞监分配时段与占用者','演出调度','K 只许一个制作单元，过街时窗景静止、无演员穿行','K / V1–6'],
    ['REQ_ID','演出主机单次请求及序号','装置控制','过期、重号、未武装均丢弃，不排队补发','每个 cue'],
    ['ARM','现场人工授权','各组装置监督','只在保护允许范围内单次武装，独立按组确认','载客及运动景'],
    ['READY / BUSY','装置控制','演出主机仅显示','记录可接收或运行中，不能由主机伪造安全允许','运动景与体感'],
    ['ACK / NAK','装置控制','演出主机','接受或拒绝并记录原因。未接受则静态替代，不自动重试','全部请求'],
    ['DONE','装置控制','舞监','已在当前目标状态，如闸合位。离席另核 VEL/HOLD、乘客与现场状态','全部动件'],
    ['LIGHT / AV','灯控与音频接口','灯具、音频、屏幕','可跟随回读调速，永不供给运动许可','LX, Q, A, G2, G4, G5, RF, VHS'],
    ['RESTORE','合格人员现场确认','装置控制','故障处理完毕回禁止，再单独复位。清场后才做景门返回','全场']]
    table(D/'电气信号功能表.csv',[['通道性质','信号名','来自','送往','作用与异常处理','对象']]+[['独立保护或应急接口']+v for v in safety]+[['普通控制与显示']+v for v in ordinary])
    cue={
    'G1':('H7 单片软袖，实体或遮窗视频','终端、回收、封罩、V 侧错位','关侧光，第二次撞声'),
    'G2':('上行纹理与室内格光','帧同步、媒体回执','只留顶轮声'),
    'G3':('百叶联动轴，缝 / 展 / 闭','绝对角度、终位、护罩','固定黑纱背光揭示 M1'),
    'G4':('观察玻璃背光与暗帘','隔音遮光与 L 位置','侧向掌影与现场敲击'),
    'G5':('反向层标、减速图形','帧同步、媒体回执','卷扬声与定光'),
    'T1':('纵轴摇摆，A/B 独立，固定 F 无驱动','座组、角度、锁止、归中与静止','静止坐席配 G2'),
    'T2':('升沉，A/B 独立，固定 F 无驱动','座组、高度、保持、归低位与静止','静止坐席配 G5'),
    'G6':('密封景箱内两侧伸缩叶','各页编码、开合位、不同步、封罩、K 清','截断背光，切录音'),
    'RF':('R3 与 R4 半双工，R5 调度切入','话路占用、静音、联络确认','演员照听到的末字接台词'),
    'AIR':('独立表演风，非通风系统','护网与运行状态','只放风声'),
    'VHS':('P22 屏幕与定向音频','本地媒体就绪与播放位置','现场指雨，父亲补六步')}
    table(D/'回执与替代.csv',[['请求','装置输出','核对','已知处于安全静止时的戏内替代']]+[[k,*v] for k,v in cue.items()])
    assert {p['id'] for r in rows for p in r['trigger']}==set(cue)
if __name__=='__main__':
    print(study());print('Exercises:',exercises());signals()
