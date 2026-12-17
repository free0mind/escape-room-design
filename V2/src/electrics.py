"""Functional, deliberately non-executable electrical diagrams and review ledger.
Shared layout emits vector PDFs and individual SVG diagrams without fonts to install."""
from paper import *
import logic
from logic import SEG,UNIT,slots,AXES,WATCH,ports,P
from book import sl
from math import hypot
from html import escape as he
SV=P/'电气功能图';SV.mkdir(parents=True,exist_ok=True)
WWW='http://www.w3.org/2000/svg'
PEACH='#FAE8E5';SKY='#E5F0F3';SAND='#F7EED9';DARK='#162E32'
W,H=420,297
class Panel:
    def __init__(self,p,n,title,eng,footer='电控原理',dis='离线创作与专项会审使用。禁止直接接线、施工或据此载人。'):
        self.p=p;self.n=n
        self.doc=[f'<svg xmlns="{WWW}" width="1680" height="1188" viewBox="0 0 420 297" role="img"><title>{he(n+" "+title)}</title><rect width="420" height="297" fill="white"/><g font-family="PingFang SC,Noto Sans CJK SC,Microsoft YaHei,sans-serif" stroke-linejoin="round" stroke-linecap="round">']
        p.mark(n+'   '+title)
        self.box(0,0,420,2.3,CLAY)
        self.text(14,12,'STATION    /   12     ·     '+eng.upper(),3.3,STEEL,'m')
        self.text(13.7,24.6,title,8.065,INK,'t')
        self.text(406,23.92,n,7.4,CLAY,'n','r')
        self.line([(14,31),(406,31)],INK,.472)
        self.line([(14,278),(406,278)],ASH,.266)
        self.text(14,286.2,'十二号站    /    02     '+footer,3.493,INK,'b')
        self.text(92,286.2,dis,3.135,CLAY)
        self.text(405,286.2,'A3     /    '+n,3.64,INK,'n','r')
    def end(self):
        self.doc.append('</g></svg>')
        (SV/(self.n+'.svg')).write_text('\n'.join(self.doc))
        self.p.next()
    def box(self,x,y,w,h,fill=None,stroke=None,th=.3,r=0):
        self.p.box(x,H-y-h,w,h,fill,stroke,th,r)
        self.doc.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{th}"/>')
    def text(self,x,y,t,h=3.62,c=INK,f='c',al='l',w=0):
        if w:
            h1=width(t,f,h);h=min(h,h*w/max(h1,.1))
            if h<2.65:print('SMALL',self.n,t,h)
        self.p.label(x,H-y,t,h,c,f,al)
        style='middle'if al=='c'else 'end'if al=='r'else 'start'
        font='font-family="Menlo,Consolas,monospace"'if f in ('n','m')and t.isascii()else ''
        self.doc.append(f'<text x="{x}" y="{y}" text-anchor="{style}" {font} font-size="{h}" fill="{c}" font-weight="{600 if f in "bnt"else 400}">{he(t)}</text>')
    def line(self,pts,c=INK,th=.36,dash=False,fill=None):
        self.p.pathline([(x,H-y)for x,y in pts],c,th,fill,fill!=None,[1.85,1.42]if dash else None)
        shape='polygon'if fill else 'polyline';d=' '.join('%g,%g'%p for p in pts);rule='stroke-dasharray="1.85 1.42"'if dash else''
        self.doc.append(f'<{shape} points="{d}" fill="{fill or "none"}" stroke="{c}" stroke-width="{th}" {rule}/>')
    def arr(self,pts,c=STEEL,th=.583,dash=False):
        self.line(pts,c,th,dash)
        (a,b),(x,y)=pts[-2:]
        l=3.17/hypot(x-a,y-b);u=(x-a)*l;v=(y-b)*l
        self.line([(x,y),(x-u-.397*v,y-v+.397*u),(x-u+.397*v,y-v-.397*u)],c,.167,False,c)
    def node(self,x,y,w,t,txt,c=INK,fill=SNOW,height=20):
        self.box(x,y,w,height,fill,c,.386,1.276)
        self.text(x+w*.5,y+height*.5-.933,t,3.983,c,'b','c',w-4)
        self.text(x+w*.5,y+height*.5+5.204,txt,3.24,INK,'c','c',w-4)
    def matter(self,x,y,w,heading,txt,c=STEEL,sz=3.588):
        self.line([(x,y),(x+w,y)],ASH,.188)
        self.text(x,y+7,heading,4.51,c,'b')
        for i,r in enumerate(split(txt,w,sz)):
            self.text(x,y+15+6.094*i,r,sz)
            assert y+15+6.094*i<277,(self.n,heading)
    def lead(self,a,b):
        self.box(14,38,392,15,INK)
        self.text(18,47.5,a,4.042,WHITE,'b',w=233)
        self.text(401,47.39,b,3.65,'#AFE0D2','b','r',147)
    def table(self,x,y,spec,heads,rows,dy=11,h=3.425):
        s=sum(spec)
        for i,row in enumerate([heads]+rows):
            self.box(x,y,s,dy,INK if not i else SNOW if i%2 else WHITE)
            z=x
            for n,(v,q)in enumerate(zip(row,spec)):
                f='b'if not i else 'm'if v.isascii()else 'c'
                self.text(z+2.064,y+.5*dy+1.109,v,h,WHITE if not i else (STEEL if n==0 else INK),f,w=q-5)
                z+=q
            self.line([(x,y+dy),(x+s,y+dy)],ASH,.123)
            y+=dy
        assert y<277,(self.n,y)
        return y
def overview(p):
    z=Panel(p,'E00','先把演出、设备与应急分开','system map')
    z.lead('五位演员、七人满场、两组三联并一固定席','读图顺序    E01 供能    /    E02 交接    /    E03–10 单机')
    for i,(label,c,bg,nodes)in enumerate([
      ('演出',STEEL,SKY,[('SC / 演出钟','一次性动作意图'),('本地接收','核对场次与窗口'),('轴控单元','只接受有许可的请求'),('驱动和机构','有界动作，回报状态')]),
      ('保护',CLAY,PEACH,[('独立停止与场地信号','人工中止优先'),('保护逻辑','监视、判定与锁存'),('制止与独立保持','制动、保持与扭矩管理'),('位置与结果监视','静止、终位、保持反馈')]),
      ('现场',MOSS,PALE,[('场监目视','全席、手、脚和行李'),('本地岗位','清场、复核与独立复位'),('场地应急','疏散、工作照明与广播'),('现场处置','不靠网页决定离席')])
       ]):
        v=64+i*42.33;z.text(14,v+11.1,label,4.165,c,'b')
        for j,(t,q)in enumerate(nodes):
            x=36+j*97.3
            z.node(x,v,76.9,t,q,c,bg,22)
            if j==0 or i==0 or i==1 and j==1 or i==2 and j==2:z.arr([(x+77,v+11),(x+96.8,v+11)],c)
    z.arr([(171,149),(171,129)],MOSS)
    z.arr([(268.8,106.1),(268.8,86.4)],CLAY)
    z.arr([(302,106.1),(302,97),(366.4,97),(366.4,86.5)],CLAY)
    z.arr([(383.6,86.2),(383.6,105.7)],CLAY)
    z.arr([(365.7,128.9),(365.7,138.1),(197.3,138.1),(197.3,129.1)],CLAY,.543,True)
    z.arr([(147,106.1),(147,86.3)],CLAY,.536,True)
    z.arr([(341,63.6),(341,58.8),(90,58.8),(90,63.8)],STEEL,.404,True)
    z.matter(14,181,120,'按动作看','T1 给垂直方向，T2 只给前倾。甲乙两组三人共用同一节拍，分别反馈。任一组条件不满足，给两组完整静演。第七席没有动力。')
    z.matter(149,181,120,'按颜色看','蓝色传递演出信息，红色独立制止或监视，绿色来自现场。实线是功能关系，虚线指回报。每一框都不等于一块指定电路板。',CLAY)
    z.matter(284,181,122,'按现场看','演出不能屏蔽联锁，时钟不能证明人已离开。发生紧急情况立即转场地处置。静演只能在设备已经确认安全的情况下继续。',MOSS)
    z.box(14,238,392,30,PAPER)
    for i,(v,t)in enumerate([(str(len(SEG)),'组主要机构'),(str(len(slots())),'个动作窗口'),(str(len(ports())),'条逻辑信号'),(str(sum(1 for m in slots()for _ in logic.exercise(m))),'条桌面推演')]):
        x=18+98*i;z.text(x,257,v,8.269,INK,'n');z.text(x+21.362,256.46,t,3.921,STEEL,'b')
    z.end()
def power(p):
    z=Panel(p,'E01','供能、隔离和反馈','functional single line')
    z.lead('功能单线图   /   每一单元独立分支，线条表示能量或信号方向','为深化定义接口，不指定网络、针脚、电压等级或器件参数')
    for i,(a,b)in enumerate([('建筑电源接口','供配电专项负责'),('可隔离总边界','检修组织与能量隔离'),('设备分支保护','过流与故障防护'),('功率驱动','轴侧使能由保护接管'),('执行件','制动与机械保持')]):
        x=14+81*i;z.node(x,67,67.3,a,b,INK,WOOL)
        if i<4:z.arr([(x+67.6,77),(x+80.45,77)],INK,.886)
    for x,t,q in [(95,'隔离的控制供给','稳定状态监视'),(176,'独立保护单元','状态判定、制止、锁存'),(257,'受监视的执行路径','扭矩制止和制动控制'),(338,'承载保持路径','失能仍需承托')]:
        z.node(x,115,67.3,t,q,CLAY,PEACH)
        if x<338:z.arr([(x+67.49,125),(x+80.51,125)],CLAY)
    z.arr([(128,87.4),(128,114.6)],INK)
    z.arr([(290,114.6),(290,87.5)],CLAY,.759)
    z.arr([(372,114.6),(372,87.5)],CLAY,.759)
    z.arr([(394,87.3),(394,100.5),(408,100.5),(408,145),(212,145),(212,135.5)],CLAY,.47,True)
    z.text(269.3,150.9,'独立位置、静止与保持回报',3.084,CLAY,'b')
    for x,t,q in [(14,'现场双通路输入','停止、工作边界与人工中止'),(95,'场监与检修站','模式、当轮确认、独立复位'),(176,'表演网络','场次 + 动作代号 + 有效窗口'),(257,'本地顺序处理','动作用尽后不可重发'),(338,'普通监视','显示状态，不作放行凭据')]:
        z.node(x,166,67.3,t,q,MOSS if x<=95 else STEEL,PALE if x<=95 else SKY)
    z.arr([(48,165.7),(48,151),(186,151),(186,135.5)],MOSS)
    z.arr([(128,165.7),(128,158),(198,158),(198,135.5)],MOSS)
    z.arr([(244,176),(256.5,176)])
    z.arr([(324.5,176),(337.6,176)],STEEL,.504,True)
    z.arr([(271,165.63),(271,156),(249.4,156),(249.4,93.9),(270.4,93.9),(270.4,87.52)],STEEL,.432)
    z.node(14,115,67.3,'应急系统独立','不取自演出分支',MOSS,PALE)
    z.arr([(47,87.3),(47,114.6)],MOSS,.77)
    z.matter(14,204,121,'强弱电分界','图中无接线端子。实际隔离、接地、保护联结、布线、电磁兼容、热负荷、漏电与短路防护须按场地和设备专项确定。导线在图面交叉处不相连。')
    z.matter(149,204,121,'停机不等于卸载','竖直载荷和偏心载荷都有存能。失电、断带或失去扭矩后，仍需独立保持。由专项确定停止与能量释放次序。重新上电不能带来自动动作。',CLAY)
    z.matter(284,204,122,'切断一场演出的后果','演出侧故障不能让工作照明、应急照明、疏散指示、消防或紧急通话丢失。场地报警优先。检修前按专项流程隔离所有相关能量并验明状态。',MOSS)
    z.end()
def phases(p):
    z=Panel(p,'E02','从一个动作到下一次转移','state and transfer')
    z.lead('桌面模型   /   每个窗口只能消费一次，过期或迟到都按放弃处理','示例用 09:12 的井舱动作')
    pipeline=[('未核','上电不自动运动'),('已核','一轮一签，仅当次'),('演示动作','进入一段本地序列'),('待停稳','计时到点只提出检查'),('已保持','静止、终位和保持有效')]
    for i,(t,q)in enumerate(pipeline):
        x=14+81*i;z.node(x,84,67.3,t,q,STEEL,SKY)
        if i<4:z.arr([(x+67.6,94),(x+80.45,94)])
    for j,t in enumerate(['现场复核','准许且到拍','09:22 到点','独立确认']):z.text(88+81*j,79.1,t,3.8,STEEL,'b','c')
    z.node(95,133,67.3,'静演','缺许可或主动选固定',INK,WOOL)
    z.node(257,133,67.3,'待核转移','有疑问重新核实',MOSS,PALE)
    z.node(338,133,67.3,'人工转移','场监逐席组织',MOSS,PALE)
    z.arr([(126,104.3),(126,132.6)],INK)
    z.arr([(162.7,143),(256.4,143)],MOSS)
    z.arr([(292,132.6),(292,122),(355,122),(355,104.45)],MOSS)
    z.arr([(373,104.4),(373,132.5)],MOSS)
    z.text(211,138,'固定席也要确认',3.566,MOSS,'b','c')
    z.text(400,120,'人工核完',3.26,MOSS,'b','r')
    z.box(14,166,391.4,29,PEACH,CLAY,.35,1.5)
    z.text(20,178,'任一状态    /    故障锁存',4.733,CLAY,'b')
    z.text(20,187,'中止、失电、联锁矛盾、途中断联、未能可靠保持、有人进入运动区',3.616)
    z.text(401,178,'原因查明，环境状态已知，人员清空，本地独立复位',3.796,CLAY,'b','r')
    z.text(401,187,'只回到未核，不重放该窗口。故障时优先现场救援预案。',3.571,INK,'c','r')
    z.arr([(44,165.45),(44,104.55)],CLAY,.623,True)
    z.matter(14,209,121,'演出侧能看见什么','申请前看场记和窗口。动作中看反馈。落点未回报时不能用后续台词、下一段亮灯、开帘或播放结束当作放人依据。')
    z.matter(149,209,121,'缺许可与故障','尚未动作且已经确认静态安全，可按静演。动作中失常，或是否停稳未知，立即转现场处置，不做自动归中，不要求演员盲演。',CLAY)
    z.matter(284,209,122,'节目跳时','网页联排允许 60 倍和任意拖动。离线演示与设备彻底分开。场内演出钟若发生跳变，应结束当前授权，核实真实状态，不追赶漏掉的动作。',MOSS)
    z.end()
DEVICES={
 'T1':('共用时基，两条各自反馈的升沉轴','Z_A   /   甲组推筒','Z_B   /   乙组推筒','推筒与两端高度','独立承托与制动','静止、全席复核、双组在中位且承托有效','T1.A.READ_Z','T1.B.AT_REST',
 '中线只出轴向力，导向柱承受偏心。电机编码与左右高度各自核对，超过包络、两端不平或两组三联相位不同都进入独立保护。','09:12 两组同步。09:22 归中确认。下井 10:28 再核离席。63:01 是新一轮申请，固定需求未清则整个回程静演。'),
 'T2':('分别比较通轴两端与两组的实际角度','RX_A   /   甲组俯仰','RX_B   /   乙组俯仰','轴端角与回平','独立制动与保持','两次动作分别确认，不能沿用上次就座结论','T2.A.READ_RX','T2.B.LIMIT_LEVEL',
 '回平对应局部角零位。先确认座下和扶手封套、脚位和静止。比较输入编码与通轴实际角。单边卡滞时不能让另一联继续。','47:00 小幅前倾。51:12 在相机后抬手时第二次。固定演保留同样遮光与快门。61:02 离席窗口依赖另一次实际确认。'),
 'J1':('一条轨道加两个局部动作，第四件衣独立回收','SLIDE   /   公共横移','HAND + FOLD   /   软手','载架、掌位与回收','罩内限位与防坠','四衣没有缠绕，末衣预位，S0 工作口关闭受控','J1.SLIDE.MONITOR','J1.HAND.LIMIT_STOW',
 '第一段横移与第二段不同。先确认起位，再短行与停顿。双掌迟一口气，横臂只有在回收包络确认后才动作，余位不足不再补一个来回。','01:12 和 01:15 是一次动作内的画面，绝不能重发整段。01:19 的暗回有独立窗口，错过后保持安全静止，不在有人接近时归位。'),
 'J5':('来去共用一条卷景，方向互斥，滚筒独立于座椅','BELT   /   绕行位置','同轴   /   边带与张紧','卷轴相位和边缘','封闭与偏移监视','无人在 P 内，运动面完整，首格基准已识别','J5.BELT.READ_ROLL','J5.BELT.LIMIT_REFERENCE',
 '右框表示同一轴的独立观测，边带不是第二个驱动器。位置用圈位校正。只在静止并完成方向复核后反向，防止带子反抽。','09:12 星门经过井窗属于 08:00 已开始的卷景。62:57 重新申请反向。若图案脱相，遮暗卷带，声音保留原方向，不追转补圈。'),
 'J6':('两侧同轴提片，与旋叶顺序互锁','HOIST   /   提片与降片','ANGLE   /   旋叶','双侧高度及角度','防坠与翻片限制','提片前确认翻平，合片前确认双边到下停','J6.HOIST.LIMIT_DOWN','J6.ANGLE.READ_LOCAL',
 'HOIST 两端高度、提带完整与角度分别核实。片角不合适不单靠定时判断，ANGLE 不在展开底位时不能执行合叶。','电影样片允许只留一线光。26:38 的实景与双路同钟，M 在已隔开的地标。26:46 降回，若未证实下停，合片取消。'),
 'J3':('浮板与枕牵同一拍，表演者全程不承载','TRAY   /   床褥错觉','PILLOW   /   软牵','床面高度与回枕','遮框、牵引与回停','床面及周边清空，演区和牵引已隔开','J3.EMPTY','J3.PILLOW.AT_REST',
 '两路可共用偏心轴的不同凸轮，状态仍分别检查。床褥下陷后，松带使软枕滑进手影。回停确认后才能撤去遮光。','26:43 退压是段内画面。内循环版的手为 Q2L 延时影。床与影不能相互当作到位信号。任一路无反馈，按实物安全状态决定静演或停演。'),
 'J4':('不能带人、不能连接真人服装','MESH   /   网片','TAB   /   备用布扣','网位与留布结果','独立封边与保持','V、L 均在隔面外，现场确认实际活动区无人','J4.CAST_AWAY','J4.MESH.LIMIT_PARK',
 '演员错位离开，画面中的动作与设备允许严格分开。任何时候网都不拉扯演员。视觉上需要提前晃动时，先用网影，确认后才可用实物。','34:27 为机会窗口。34:31 是留布画面。演员仍靠近、未确认或布片异常时用静态露布和声音。网外侧的隔离条件必须独立维持。'),
 'J2':('白卷和闸卷互斥，两个外侧手势都不接触卷材','WHITE   /   投影白卷','GATE   /   轻质闸卷','两卷位置与张紧','侧槽与双透板完整','另一卷在上停且两侧完整，卷帘区不作人物出入口','J2.WHITE.LIMIT_WOUND','J2.GATE.AT_REST',
 '白卷从投影位收起前，闸卷须在上停。闸卷放下前白卷须在上停。工作限位与独立保护分别核实。任一透板或侧盖异常，整组禁动。','46:49、58:48 和 59:08 都是不同层次的预备。59:12 才能送动作意图。画面先落影。59:20 独立核停，不让闸卷像门一样自动打开。')}
def detail(p,n,k):
    title,site,verb,backup=UNIT[k]
    summary,axis1,axis2,sense,end,out,ipa,ipb,review,show=DEVICES[k]
    assert {ipa,ipb}<={z[3]for z in ports()}
    z=Panel(p,'E%02d'%n,k+'    '+title+'的信号与顺序','motion interfaces     /    '+k)
    z.lead(summary,site+'      ·      失去动作时用 '+backup)
    for j,(head,sub)in enumerate([('SC   /   场记','只传窗口和动作名'),('现场 + 本地','复核、受理或固定演'),('轴侧动作','由独立许可约束'),('实际结果',sense)]):
        x=14+102.535*j
        z.node(x,70,84,head,sub,STEEL,SKY,18.65)
        if j<3:z.arr([(x+84.25,79.46),(x+102,79.46)])
    z.arr([(360,69.41),(360,61.46),(53,61.46),(53,69.51)],STEEL,.433,True)
    z.node(14,108,84,'保护边界',end,CLAY,PEACH)
    z.node(116.53,108,84,'独立保护单元','保护许可、制止、锁存',CLAY,PEACH)
    z.arr([(98.32,118),(116,118)],CLAY)
    z.arr([(158.5,107.6),(158.5,97.42),(260,97.42),(260,89.05)],CLAY)
    z.node(219.06,108,84,axis1,ipa,MOSS,PALE)
    z.node(321.59,108,84,axis2,ipb,MOSS,PALE)
    z.arr([(286,89.04),(286,107.66)],MOSS)
    z.arr([(298,89.04),(298,98.97),(337.48,98.97),(337.48,107.51)],MOSS)
    z.arr([(261,128.45),(261,137),(178,137),(178,128.48)],CLAY,.41,True)
    z.arr([(363,128.45),(363,137),(262,137)],CLAY,.41,True)
    z.arr([(392.1,107.64),(392.1,89.05)],MOSS,.371,True)
    z.text(14,148.51,'启动前    '+out,3.947,CLAY,'b')
    z.text(405,148.51,'箭头为功能关系，两路均需实际回报',3.281,MUTED,'c','r')
    seq=[r for r in slots() if r['unit']==k]
    z.table(14,157,[45,38,39,85,185],['本轮代号','申请','段落终点','画面','本地复核项'],[[q['window'],sl(q['start']),sl(q['end']),q['action'],q['require'][-1]]for q in seq],10.32,3.625)
    z.matter(14,216,185,'独立测量与制止',review,CLAY,3.827)
    z.matter(217,216,189,'在戏中怎么处置',show,MOSS,3.827)
    z.end()
def drivebook(p):
    demo=[r for r in logic.exercise(slots()[5])]
    z=Panel(p,'E11','复排时先做的十一个反例','rehearsal checks')
    z.lead('样本取 T1-0912    /   结果全部来自离线文字状态，不是设备响应试验','完整推演见桌面状态推演表')
    def peek(title):
        return next(row for row in demo if row[1].startswith(title))
    trials=[('正常一轮','独立观察并核实上中下位置、静止和承托。'),
    ('错过首拍','错窗不得延迟补做，09:22 后不加一次回程。'),
    ('运行中重复','重复包不得多产生一轮动作。'),('选择静演','与座次变更、行李或客人需求共同复查。'),
    ('人员进入','现场责任人接管，不能因人退出而自动复位。'),
    ('失电后','恢复供能后仍须查明状态，独立复位无动作。'),
    ('途中断联','检查实物位置，不能继续假定画面对应真实座椅。'),
    ('缺保持','命令回中无法证明回中或保持有效。'),
    ('提前离席','转移信号不能由场监口令单独产生。'),
    ('静演仍','固定模式也须先判断转移条件。'),
    ('运行中要求','交现场处置，不把运行位作为转移状态。')]
    rr=[]
    for i,(term,v)in enumerate(trials):
        row=peek(term);rr.append([str(i+1).zfill(2),row[1],row[3],v])
    z.table(14,63,[26,100,61,205],['编号','条件','推演最后状态','现场要点'],rr,12.3,3.956)
    z.matter(14,225,186,'怎样读“未核”','反例包括锁存后先误复位，再清场、查因并执行单独人工复位。即使复位成功也只到未核，原票已消费，绝不能补做。',CLAY)
    z.matter(217,225,189,'怎样读“已保持”','不是离席指令。必须核对两联位置和静止、独立保持、通行和人员条件，有现场人员允许才进入人工转移。',MOSS)
    z.end()
    for i,a in enumerate([0,18]):
        reg=ports()[:10]+[v for v in ports() if v[0] in ('T1','J2')and '.A.'not in v[3]and '.B.'not in v[3]][:26]
        z=Panel(p,'E1'+str(i+2),['场地、控制与两联许可','双卷端点和独立回报'][i],'selected signals')
        z.lead('从功能信号表抽取    /    每处边界单独回报','A、B 表示两组三联，剧情分线用西、东区分')
        z.table(14,60,[72,43,24,125,128],['逻辑名称','方向','性质','含义','失效情形下的主要考虑'],[[label,d,t,m,f]for k,d,t,label,m,f in reg[a:a+18]],10.441,3.367)
        z.text(14,270,'实际硬接线、诊断覆盖、通道冗余、停止类别和安全功能的性能要求由专业团队确定。',3.433,CLAY,'b')
        z.end()
def build():
    from pypdf import PdfReader
    from xml.etree.ElementTree import parse
    p=Page(P/'电气控制原理与信号_A3.pdf','电气控制原理与信号',420,297)
    overview(p);power(p);phases(p)
    index=['T1','T2','J1','J5','J6','J3','J4','J2']
    for j,k in enumerate(index,3):detail(p,j,k)
    drivebook(p);p.done()
    book=PdfReader(p.path);assert len(book.pages)==len(book.outline)==14
    for f in sorted(SV.glob('*.svg')):parse(f)
    assert len(list(SV.glob('*.svg')))==14
if __name__=='__main__':build()
