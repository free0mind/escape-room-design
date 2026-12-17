"""Whole-show variants. Editorial deltas are based on the same timing.
Anonymous audience rows and their dialogue are held constant.
"""
from inside import *
from copy import deepcopy
import eyeline as ey
from book import MUS
modes={'北侧':'保留北侧工作区和外口侧袋','内循环':'五位演员全程在墙轴范围内换位'}
pdir=D['02']/'走位'
def rebuild(q):
    a=q['start'];h=q['duration']
    beats=[b for b in q['beats']if b['track']not in set(ROLES)|{'设备','灯光','玩家'}]
    beats.extend([dict(at=a,track='玩家',desc=q['player']),dict(at=a,track='灯光',desc=q['light'])])
    for r,action in q['actions'].items():
        parts=action.split('→')
        for j,v in enumerate(parts):beats.append(dict(at=a+int(h*j/len(parts)),track=r,desc=v.strip()))
    for v in q['devices']:beats.append(dict(at=v['at'],track='设备',desc=v['id']+' '+v['call']))
    q['beats']=sorted(beats,key=lambda x:x['at'])
def branch(title):
    tight=title=='内循环'
    team=internal() if tight else variants()
    data=get()
    data.update(mode=title,scope=modes[title])
    rows={q['id']:q for q in data['cues']}
    def mod(j,cast=None,guard=None,call=None,prop=None,light=None,add=None):
        q=rows[j]
        if cast:
            for k,t in cast.items():
                if t:q['actions'][k]=t
                else:q['actions'].pop(k,None)
        if guard:q['guard']=guard
        if call:
            for d in q['devices']:
                if d['id']in call:
                    d['id'],d['call']=call[d['id']]
        if prop:
            q['props']=[prop.get(k,k) for k in q['props'] if k not in prop or prop[k]]
        if add:
            k,a,txt=add;q['devices'].append(dict(id=k,at=q['start']+a,call=txt))
        if light:q['light']=light
        rebuild(q)
    # Both variants: no through route on the east side.
    mod('F-3534',guard='N 在 S2 帘后右转，停东翼暗位。等她整个人退出观众区才计入独立观看。')
    mod('F-3600',{'N':'K 东端坐下休息，不露手，不挪床边隔幅。灯只给 V2'})
    mod('F-3949',{'V':'离开低凳，在 S6 内靠北的暗位收起衣领→留在背光后，手不越 L 的身体轮廓'if tight else '沿低凳收脚，退到 S6→留在北侧整理衣领，待命返场'},call={'S6':('LX','收低凳光，给右标') } if tight else None,prop={'S6':None}if tight else None)
    mod('F-4119',{'L':'放下延长袖，去 K 东侧暗位。先停在 M 左面' if tight else '放下延长袖，沿 S6 退到北翼补水，等 M 走完再回来',
                  'M':'退到 S2 内侧，摘下长盔，先等过人'if tight else '在内翼摘盔，从 S6 到北侧休整',
                  'U':'卸假前掌，轻装从 S8 返回空洗印室'if tight else '取下前臂件，沿 S5 回北侧休息。后面不再出场'})
    mod('F-4217',{'U':None})
    mod('F-4244',{'U':None},'Q5 播放预录的站姿手影。玩家走动时不收地脚常亮。',{'S10':('Q5','站姿手影预录片段 → S10')})
    mod('F-4312',{'U':None,'L':'停 K 东端，等 M 先从 S2 去西面' if tight else 'S2 内的第一标，手背贴衣，准备错时转场'},prop={'S4':None})
    mod('F-4338',guard='末人入 C，G9 遮线且无人回身，R 清空后才可借路。若未清空就保持座边灯，停表，延长白幕空机声。禁止催人。')
    if tight:
        mod('F-4400',{'N':'S2 第三位，等 L 后约八秒通过，走 G6 去幕侧','L':'S2 第二位，M 走向西侧才进入 E，贴暗标经 G6 去 S10','M':'盔在内翼。队尾过 G9 并报清才出 S2，向西折返空 E，解装休息','V':'最后一位，等 N 清口，在 S2 里侧停一次'},
            '门清由两岗确认。若不能遮住玩家回望，取消借路，整段延时或中止。固定席优先，多人需静态时全场静演。',add=('S2',12,'内循环报清后按 M、L、N、V 顺序通过'))
    else:
        mod('F-4400',{'N':'S2 让出十一秒，跟 L 过 G6，转 S10','L':'过 S2 后在 E 停，确认 G9 末人入内再过 G6','V':'最后离开 S2，走 R 贴北幕角转入 T'},
            '队尾未入 C 则暂留 E 内。固定席优先，多人需静态时全场静演。',add=('S2',7,'L、N、V 三遍报清，G6 只在 R 清空后通行'))
    mod('F-4432',{'N':'沿 S10 转至 T 中标，夹紧钥匙，背朝幕','L':'走向南标，放下延长手的重量，衣摆留在遮光内','V':'最后过 S10，发出磨地声，手按住低凳，压低肩线'},
        '三人报齐才转剪影。幕前保持座席静态。早到不要提前照脸。',light='脚上沿晕光。幕布只放开机暗纹，不露换位。')
    mod('F-5721',guard='M 在 S10 靠 R 一边的暗位。若未确认，改用固定头影和金属声。')
    mod('F-5730',{'M':'在 S10 的廊侧投出半个头影，手从更低处进来→收轮廓件，转 G8，退至空病房'+(''if tight else '再从 D6 出')},
        'S10 借轮廓件转投北侧。M 脱盔再走 G8。L 用一次回身代替扑过去。',{'S4':('S10','半个头影接北角')},{'S4':'S10'})
    mod('F-5949',{'V':'先出 S10，穿空廊，过 G6 转至空厅西侧'if tight else '先出 S10，穿空廊，经 S2 回北侧','L':'松肩收掌，等 V 转弯→随后走 S10 转 S2，在 K 内取罩，补水'if tight else '松肩收掌，等 V 转弯→随后走 S10 经 S2 回北侧卸装'},
        '后续窗内为预录。V 先走，L 后走。两人报清才放行 G9。N 在观众侧不挡行走线。',prop={'S3':'S2','S4':'S10'})
    if tight:
        mod('Q-0200',{'V':'听风声，经 G1 从风斗向门边靠，扫沙一寸→按住眼镜，第一次去看观众'})
        mod('A-2547',{'M':'从 K 西翼遮幅后移到铝筒标，听到片尾咔嗒再前倾'},prop={'S5':None})
        mod('A-2648',{'M':'闻声退到遮幅，摘下长盔，转入中翼→沿窗背进 K 东端，坐下。随段复查手套'},prop={'S5':None})
        mod('B-2225',{'N':'掀短帘，不进 S9→绕过电视从 G8 原路离开，回转到空 E'},
            'S9 只作浅景。观众坐定后沿 G8 无障碍返回，不遮出口。',{'D6':('G8','退入无人的东岔廊')},{'D6':'G8'})
        mod('B-2252',{'N':'从东廊回空 E。转角后不再出声'})
        mod('B-2347',{'N':'在值班台取回函副本，收好答录带，避开 L 的取景区'})
        mod('B-2510',{'L':'在 E 自带遮光布的手部机位坐稳，袖口进黑框。只取手，不拍脸'},
           '手部设独立监看框，画面反向校正至床帘右侧。停用时直接播预采手影，不改变空床条件。',prop={'S7':None})
        mod('B-2608',{'L':'松手肘，预看监视框中枕头的亮线，不碰床体'})
        mod('B-2638',{'L':'在 E 用手沿小取景框的边送出两指→对着预听的一记弹簧音收腕，露出红线'},
            'B 侧空床独立运行。手是 E 实时采影或预录。透纱须挡机械区，画面失效就停在枕痕。',add=('Q2',0,'手部黑底遮幅至床帘，备用同手预采段'))
        mod('B-2648',{'L':'收回手，合小取景框，留在 E 西标休息'},prop={'S7':None})
        mod('B-2716',{'N':'在 E 侧台抬手比好角度，停两拍，收好回函'},'手影预录，N 在 E 同步试手，不在病房门后。',{'Q2':('Q2','预拍的姐姐手影沿布面接力')},{'D6':None})
        mod('B-2815',{'N':'在 E 等 G6，留住西侧 L 的退路','L':'卸手部件，先由 S1 进 K 西端，单独坐下'})
        mod('B-2913',{'N':'由东廊回 G8 外，敲独立音块→手停在墙边，等观众再看枕头'},call={'D6':('G8','东路返场标')},prop={'D6':'G8'})
        mod('B-2945',prop={'D6':'G8'})
        mod('F-3227',{'U':'静止空厅离开后经 G9、G4 到 X，手收东帘。过门后由席位岗复挂。继续去西折廊'},add=('DR',8,'内循环东帘暂收，32:53 复位。无人在井边停留。'))
        mod('F-3726',{'U':'在空 A 取伏行短罩，过 S8 后才装假前掌，从 K 西侧起步'})
        mod('F-6505',{'N':'H14 帘边，红衣与影子重合→沿东墙退到 G1，转进风斗，全身隐去，钥匙收进衣袋'},
            '回风斗前确认 G1 和 H 东线清空。衣柜背后不走真人。灯影留在帘上直到完全离开。',{'D1':('G1','避开队尾退进风斗')},{'D1':'G1'})
    complete={**audience(),**team}
    checkbook(data,complete)
    assert list(data['stats'].values())==list(get()['stats'].values())
    changed={q['id']:q for q,x in zip(data['cues'],get()['cues']) if q!=x}
    for i,q in changed.items():
        a=q['start'];b=q['end']
        assert all(a<=j['at']<b for j in q['beats'])
    pos={k:v.log for k,v in complete.items()};stats=routeStats(complete)
    eyedata=ey.build(pdir/(title+'_视线与朝向.json'),team)
    savej(pdir/(title+'_轨迹.json'),dict(unit='m',paths=pos,stats=stats))
    savej(pdir/(title+'_时间轴.json'),data)
    csvfile(pdir/(title+'_调度替换.csv'),'段号 起点 片段 人物行动 设备 场监'.split(),
      [[q['id'],q['clock'],q['title'],' / '.join(k+' '+t for k,t in q['actions'].items()),' / '.join(sl(d['at'])+' '+d['id']+' '+d['call']for d in q['devices']),q['guard']]for q in changed.values()])
    print(title,len(changed),sum(len(q['beats'])for q in data['cues']),len(pos))
    return dict(name=title,desc=modes[title],paths={k:pos[k]for k in team},yaw={k:eyedata['yaw'][k]for k in team},stats=stats,changes=changed)
if __name__=='__main__':
    store={title:branch(title)for title in modes}
    savej(TEMP/'deltas.json',store)
