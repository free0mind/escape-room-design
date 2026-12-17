"""Show bible output shared by the website, print and character desks.
Main track Q–A/B–F preserves all literary and show-control details. Contacts
supplement the exact cue sheet without silently moving spoken cue times.
"""
from book import *
from devices import points,lumen
from handling import TYPES,paths,position,case
from clearances import assets
import itertools
S1,S2=D['01'],D['02']
h=get();rows=h['cues']
editions={'贯通':h}
for lab in TYPES[1:]:
    editions[lab]=json.loads((S2/('走位/'+lab+'_时间轴.json')).read_text())
    assert len(editions[lab]['cues'])==len(rows)
contacts=json.loads((S1/'取放与触点.json').read_text())['editions']
byrole={v:{r:[q for q in show['cues']if r in q['actions']]for r in ROLES}for v,show in editions.items()}
def handrow(q,label='贯通',r=''):
    return [d for d in contacts[label] if d['cue']==q['id']and r in d['roles']]
def handids(q,label='贯通',r=''):
    return ' '.join(d['id']for d in handrow(q,label,r))
def glossary(d):return d if d!='ALL'else'合'
def talk(d,full=True):
    return sl(d['at'])+' '+(d['id'] if d['kind']=='录音'else d['voice'])+'「'+d['text']+'」'+(' '+d['how'] if full else '')
def music(q):
    k=q['music']
    return k+' '+MUS[k[-1]]
def fxline(d,full=True):
    return sl(d['at'])+' '+d['id']+(' '+d['name'] if full else'')
def device(d):return sl(d['at'])+' '+d['id']+' '+d['call']
def order(x):
    return sorted(x,key=lambda a:(a[0],a[1]))
def cat(d):return ' ｜ '.join(d)
def beats(q,tag):
    return cat(sl(e['at'])+' '+e['desc']for e in q['beats']if e['track']==tag)
def linecue(q):
    return [q['id'],q['clock'],sl(q['end']),q['duration'],glossary(q['track']),q['chapter'],q['zone'],q['title']]
def vo_notes():
    # actor takes and related playback selection
    src={'R04':'R03 同源，从吸气处重播','R16':'R11 同源，在“东西”后掐断','R17':'R07 同源，只截后半句','R18':'R03 同源，只取吸气'}
    return [[sl(d['at']),d['id'],glossary(q['track']),q['zone'],d['voice'],d['text'],d['how'],str(d['seconds'])+' 秒',src.get(d['id'],'录一条干声 + 两条备选'),q['id'],q['title']]for _,_,q,d in order([(d['at'],q['id'],q,d)for q in rows for d in q['lines']if d['kind']=='录音'])]
def speaker(q,at=None,id=''):
    t=q['start'] if at==None else at;z=q['zone']
    if id=='R17':return 'SP-A10'
    tag={'H':'29'if t>=3930 else'03'if t<99 or id in ['F25','F03']else '01' if id=='R01'else '02',
         'F':'04','X':('30'if id in ['F12','F22','F05']else'07'if id in ['F13','F16','F17']else'06'if id=='F04'else'05'),
         'W':'08'if t<=706 else'09','A':'15'if id.startswith('R')or id in ['F03','F11','F24','F25','F40'] else'16',
         'B':'17'if id.startswith('R')or id in ['F11','F34','F24','F03','F25','F40'] else'18',
         'C':'25'if id in ['F35','F26','F14','F23']else'26'if id in ['F12','F18','F27','F36','F16']else '27' if id in ['F03','F10','F25','F33','F37','R18']else'23' if id in ['F04','F06']else'24'}
    if z=='R':tag['R']='19'if t<2500 or t>3600 else '20'if t<2537 else'21'if t<2564 else'22'
    if z=='E':
        tag['E']=('10'if id.startswith('R')or id in ['F06','F11','F21','F33','F40']else
            '14' if 2246<=t<2327 else'12' if id in ['F29','F23','F35','F08','F10']and (908<=t<999 or t>2066)else
            '13'if 905<=t<1020 or 2066<=t<2497 else'28'if t<727 or t>=1020 and t<1170 or t in range(1890,1980)else'11' if id=='F07'else'10')
    return 'SP-A'+tag.get(z,'10')
def lightset(q):
    t=q['start'];z=q['zone']
    fx={'H':'H H.b' if t<99 or t>=3930 else'H.c H'if t<214 or t>3770 else'H.c F',
        'X':'X X.b P','F':'F H.c','W':'W W.b','E':'phone E' if t<905 or 1890<=t<2066 else'E E.b'if t<1020 or t>2065 else'phone W R',
        'R':'R R.b','C':'C C.c'if t<2800 else'C.b C.c' if t<3162 else 'C C.b',
        'A':'A.c A'if t<1315 else'A A.b','B':'cabinet ward'if t<1350 or t>1770 else'ward ward.b'}
    v=fx[z]
    if 2246<=t<=2326:v+=' P'
    if q['cut']:v+=' follow'+str(q['cut'])
    return v
def axis(k):
    if k.startswith('Q'):return '画面或带内声'
    if k.startswith('J'):return '隔景演示'
    if k in ['T1','T2']:return '体感请求'
    if k in ['LX','SX']:return '灯位'
    if k=='SND':return '声像'
    if k.startswith('W')or k=='FAN':return '风'
    if k in ['DR','C02','C03','C04','X01']:return '手动景或道具'
    return '口令或开口'
def linkpoints(k,t):
    z=assets_cache
    if k in ('T1','T2'):k=k+'a '+k+'b'
    if k=='DR':k='DR-G3 DR-G4'
    if k=='FAN':k='W3 W4'
    if k.startswith('Q'):return dict(Q0='H / V7 与站窗',Q1='A / V1 与 A03',Q2='B / B05 与床沿',Q2L='E / 取景至 B01',Q3='E / E01 旁小幕',Q4='H / H19 与 V7',Q5='P、K、R / 侧影与窗内效果').get(k,'所属画面')
    def pointlabel(p):return '/'.join('%.3f'%x for x in p)
    def pl(k):
        if k in z:return k+' '+pointlabel(z[k]['anchor'])
        if k in gaps:return k+' '+pointlabel(gaps[k]['center'])
        if k in fixtures:return k+' '+pointlabel([fixtures[k][n]for n in 'xyz'])
        return '见声像与演出光表'
    return '  '.join(pl(a)for a in k.split())
assets_cache=assets();fixtures=points()
# Manual stage preparation. Durations below are real usable windows, not the
# difference between first and last line on the actor sheet.
changes=[
('V','00:00','01:40',65,'候场','上底衣、眼镜、方戒、双灰巾与小方巾，带刷，确认 H03 内相片、钥匙。','开场前做完亦可。等候时坐。'),
('V','22:14','23:21',13,'K 西','收袖，顺假领。低凳上喘匀。','不换全衣，亮相只伸手。'),
('V','34:41','35:32',15,'K 内','低位就坐，把自己的灰巾收入衣服，松领检查。','J4 另用假领。'),
('V','41:44','43:21',29,'T 侧','镜框入袋，备用镜仍在 T。取下围巾，调衣领和包。','低凳休息，等 L 从 S4 过去。'),
('V','60:34','65:27',85,'侧幕','卸下厚衣、镜、环，扫清包袋。','余下身影用预录。'),
('N','00:00','10:43',86,'候场','红外衣、红穗钥匙、E04。入场前在 E 取听筒。','须在首人到厅前预埋。'),
('N','23:47','26:47',32,'病房外','取回函副本，检查两相纸，收答录带，备影板。','休息时不戴面罩。'),
('N','37:40','43:19',31,'东侧','补水、整理口袋，原钥匙可单手拿取。','手臂无装具，等 S4 清空。'),
('N','53:02','53:08',4,'幕内','取机、滑座折回侧袋。','只做单扣。未折妥则留灯停表，场监确认通道。'),
('L','00:00','14:28',127,'候场','底衣与披肩，检查腕托、单手松脱，第一次只带一只轻掌。','接手臂托再演。'),
('L','16:52','17:23',12,'北侧','摘掌、卸肩，面罩开通风。','先休息，再转到 S7。'),
('L','23:54','25:05',26,'床后预备','上床边单袖，露红线，手肘靠垫。','26:38 只出一只手。'),
('L','27:11','30:23',39,'北侧','卸轻袖，休息，取替袖。','给出 30:45 启程余量。'),
('L','31:12','33:27',73,'北侧','装背部外形、两臂套和 J4 软件。','手能主动松开，假领留在窗前。'),
('L','36:21','38:28',25,'K 西暗位','松下一截长臂，收替袖。低托休息，复核手影。','身形藏在侧黑后。'),
('L','41:44','42:14',17,'北侧','卸下手臂外延，胸背透气，补水。','转场带软腕和轻缠带。'),
('L','43:46','44:24',17,'幕内','入低托，摆正近景假肩与可张开的两指。','终场用软布接点。'),
('L','55:50','56:41',11,'侧柜暗标','长袖停在柜侧软托，松手指，喘匀。','只有肩和头在光里。'),
('L','60:06','63:35',70,'前侧','卸肩、卸套、补水，检查磨损。','尾声不返场。'),
('M','12:22','14:22',74,'北侧','底衣、长袖、背架和软盔分次加上。遮帘前复核视野。','高廊直立，窄处先退盔。'),
('M','17:25','18:47',49,'北侧','卸盔、卸袖、翻开前襟，坐定散热。','23:10 以前不背完整装具。'),
('M','24:00','25:34',51,'北侧','复装窄帽和一根加长手。','S5 前检查天花净高与肩宽。'),
('M','27:12','29:12',43,'北侧','摘高盔；卸掉上臂和背片。','保留半高底服，放松上背。'),
('M','34:32','35:51',49,'北侧','复穿长袖及高盔，做两次低幅转头。','第三段长，37:53 必须能卸高盔。'),
('M','37:54','39:08',43,'K 东','坐托上卸延长盔 12 秒，暗位散热 31 秒，复位 31 秒。','两段合计 43 秒穿脱，等待时间另留，走不及就切剪影。'),
('M','41:19','41:44',16,'K 内','解延长盔。手套可直接落入袋。','退出时保留透气内衬。'),
('M','42:08','44:06',47,'北侧','卸下背片和外衣，手臂卸载。','最后一回只出半盔。'),
('M','54:05','57:03',32,'东侧','取半盔轮廓件、柔软下垂指。','不再穿全套，S4 外侧肩托。'),
('M','57:59','58:49',14,'东侧','半盔折回软袋，吹干内衬。','手影也跟着撤。'),
('U','35:18','37:18',48,'北侧','下垂袖、低姿假臂。面罩后戴，掌件最后入手。','代替趴地长爬。'),
('U','38:30','39:58',26,'K 西','坐靠低标，松面罩下片，取另一短掌。','伏行过窗影由 Q5 对位。'),
('U','41:36','41:43',4,'侧幕','把短掌搁入回收兜。','保留内衬，42:44 只演手影。'),
('U','42:45','43:06',5,'T 北','举换影板后放下。','不贴地，手臂卸载。'),
('U','43:31','47:20',52,'外翼','摘面罩，换下底服，卸腕，回收换件。','此后不出。')]
def dressing(edition='贯通',debug=False):
    mode=edition!='贯通';tight=edition=='内循环'
    out=[];p=paths(edition)
    for i,(k,a,b,s,z,txt,c)in enumerate(changes):
        if i==0 and tight:z='F 内待命'
        if i==5:a,b='07:27','10:19'; z='E 暗位' if tight else '北侧'
        if mode:
            if i==3:
                a,b,z=('42:24','43:32','K 后') if tight else ('41:44','43:21','北侧')
                c='低位休整。等 G9 交回，按调度替换表过 R。'
            if i==4:a,b,z='60:43','65:27','E 后' if tight else '北侧'
            if i==7:z='K 东'
            if i==15:
                a,b,z=('41:55','42:45','K 东')if tight else ('41:48','42:31','北侧')
                c='在暗位做减重，不携硬壳过 R。'
            if i==16:a,b='45:06','45:45'
            if i==18:a,b,z='60:47','63:51','K 内'if tight else '北侧'
            if i==27:a,b,z='55:04','57:03','S10 廊侧';c='走轻件，从廊侧交半盔影，不进入 T。'
            if i==28:a,b,z=('58:14','59:33','空病房') if tight else ('58:51','59:43','D6 外')
            if i in [31,32]:continue
            if i==33:a,b,z='42:05','45:11','A 内'if tight else '北侧';c='Q5 播手影。退出时手掌贴侧随身，坐稳再卸。'
        if tight:
            if i==6:z='空 E';txt='取另一折回函，理好两张照片，收答录带，预备影板。'
            if i in [9,10,13,19,20,21,22,23,26]:z='K 暗位'
            if i==9:z='K 西'
            if i==10:c='先休息，等 E 空出后过 S1。'
            if i==11:z='E 取影';c='在 E 对着框给手影，或用预采回放。'
            if i==12:a,b,z='28:50','30:30','K 西';c='原地留在西翼休整，听换件铃。'
            if i==21:c='检查 K 西前透光。未戴稳就保留 Q1 末帧。'
            if i==23:a,b='33:11','34:49'
            if i==26:c='半盔轮廓件预置 S10。'
            if i==29:z='A 内';a,b='33:40','35:58'
        if i==15 and not mode:a='41:43'
        if i==30:c='隔栅和侧窗回影用 Q5 播放，保持低托坐姿。'
        begin,end=sec(a),sec(b);x,y=position(p,k,begin)
        d=max(math.dist((x,y),position(p,k,t))for t in [begin,end]+[u for u in p[k][0]if begin<u<end])
        if d>.001 or end-begin<=s:
            if debug:print(edition,i,k,a,b,s,round(d,4));continue
            raise ValueError((edition,i,k,a,b,s,d))
        out.append([k,ROLES[k],a,b,end-begin,s,end-begin-s,z,'%.3f / %.3f'%(x,y),txt,c])
    for r in ROLES:
        rr=[(sec(m[2]),sec(m[3]))for m in out if m[0]==r]
        assert all(c<=v for (_,c),(v,_)in zip(rr,rr[1:]))
    return out
def dispatch():
    for name in TYPES:
        dk=dressing(name)
        lab='_'+name if name!='贯通'else ''
        csvfile(S1/('换装时间预算'+lab+'.csv'),['角色','姓名','可用起','可用止','窗口秒','试排目标秒','余量秒','位置','XY 米','准备与卸载','减负 / 不足时'],dk)
        rows0=editions[name]['cues'];way=paths(name)
        body=[]
        for k,col in byrole[name].items():
            for q in col:
                def xy(i):return '%.3f/%.3f'%position(way,k,i)
                body.append([k,ROLES[k],q['id'],q['clock'],sl(q['end']),glossary(q['track']),q['title'],'是'if k in q['near']else'隔景或后台',xy(q['start']),xy(q['end']),beats(q,k),cat(talk(d) for d in q['lines']if d['role']==k),cat(talk(d,False)for d in q['lines']if d['role']!=k),q['player'],handids(q,name,k),q['light'],q['guard']])
        csvfile(S1/('角色分本'+lab+'.csv'),['演员','角色','场记','起','止','路','题','在玩家身边','起点 XY','终点 XY','走戏','开口与口气','听对手','此时玩家','换件','方向光','收口'],body)
        res=[]
        for k,w in way.items():
            if k not in ROLES:continue
            d=npdiff(w)
            for a,x,y,b,u,v in d:
                if math.dist((x,y),(u,v))<.00001 or b<=a:continue
                t=math.dist((x,y),(u,v))
                res.append([k,ROLES[k],round(a,3),round(b,3),sl(a),sl(b),'%.3f/%.3f'%(x,y),'%.3f/%.3f'%(u,v),round(t,3),round(t/(b-a),3),'; '.join(q['id'] for q in byrole[name][k]if q['end']>a and q['start']<b)or'后台换位'])
        csvfile(S1/('演员走位与减负'+lab+'.csv'),['演员','姓名','起秒','止秒','起分秒','止分秒','原位 m','落点 m','距离 m','均速 m/s','对应段 / 另见换装时间预算'],res)
    print('roles',len(body),len(dk))
def npdiff(w):
    return [(*a,*b)for a,b in zip(w.T,w.T[1:])]
def export():
    dispatch()
    shared=['场记','开始','结束','秒数','路','章','区','段落']
    csvfile(S2/'全轨表.csv',shared+['玩家','身边角色']+[k+' '+v for k,v in ROLES.items()]+['台词及语气','演出光','配乐','声效','执行点位','陈设与通道','换件号','场监','镜头'],[linecue(q)+[q['player'],' '.join(q['near'])or'无']+[beats(q,k)for k in ROLES]+[cat(talk(d)for d in q['lines']),q['light'],music(q),cat(fxline(d)for d in q['sounds']),cat(device(d)for d in q['devices']),' '.join(q['props']),handids(q),q['guard'],q['cut']or '']for q in rows])
    csvfile(S2/'分秒提示.csv',['秒','时点','路','场记','轨道','发生','段题','房间'],[e for e in order([[d['at'],sl(d['at']),glossary(q['track']),q['id'],d['track'],d['desc'],q['title'],q['zone']]for q in rows for d in q['beats']])])
    csvfile(S2/'设备点表.csv',['秒','时点','路','场记','编号','类别','做什么','起点 m 或图层','场监'],order([[d['at'],sl(d['at']),glossary(q['track']),q['id'],d['id'],axis(d['id']),d['call'],linkpoints(d['id'],d['at']),q['guard']]for q in rows for d in q['devices']]))
    csvfile(S1/'说话时点.csv',['秒','时点','路','场记','编号','类型','角色','正文','口气','时值预算秒','声像'],order([[d['at'],sl(d['at']),glossary(q['track']),q['id'],d['id'],d['kind'],d['voice'],d['text'],d['how'],d['seconds'],speaker(q,d['at'],d['id']) if d['role']=='VO'else'演员原声']for q in rows for d in q['lines']]))
    csvfile(S1/'画外音录制本.csv',['时点','编号','路','区','声音','台词','口气','最长','来源','场记','段落'],vo_notes())
    out=[];mk=[];presets={i[0]for i in lumen()}
    for q in rows:
        out.extend([d['at'],sl(d['at']),glossary(q['track']),q['id'],d['id'],d.get('name')or d.get('voice'),speaker(q,d['at'],d['id']),q['title']]for d in q['sounds']+[x for x in q['lines']if x['kind']=='录音'])
        assert all(k in presets for k in lightset(q).split())
        mk.append([q['id'],q['clock'],sl(q['end']),glossary(q['track']),q['zone'],q['title'],lightset(q),q['light'],'低位脚光独立保留','隔景切向'if q['cut']else'渐交，以队尾为准',' '.join(k for k in q['props']if k in gaps)])
    csvfile(S2/'声像提示.csv',['秒','时点','路','场记','声号','名称','主声像位置','段落'],order(out))
    csvfile(S2/'演出光表.csv',['场记','起','止','路','房间','段落','关联光位','光与顺序','常亮','交接','口与窗'],mk)
    csvfile(S2/'演出灯组.csv',['光位','用途','对应预演','X','Y','Z','焦点 X','焦点 Y','焦点 Z','色组','锥角参考'],lumen())
    csvfile(S2/'画面时点.csv',['秒','时点','路','场记','段题','屏','位置','指令'],order([[d['at'],sl(d['at']),glossary(q['track']),q['id'],q['title'],d['id'],linkpoints(d['id'],d['at']),d['call']]for q in rows for d in q['devices'] if d['id'][0]=='Q']))
    csvfile(S2/'自主体验核算.csv',['路线','起','止','秒数','独立累计','占全场','计算依据'],[[k,sl(a),sl(b),b-a,sl(z['no_near']),f"{z['no_near']/42:.2f}%",'此段身边无可对话演员；含静看、隔景演绎和自行步行。']for k,z in h['stats'].items()for a,b in z['windows']])
    for k,f in editions.items():print('total',k,len(f['cues']),sum(len(q['beats'])for q in f['cues']))
if __name__=='__main__':export()
