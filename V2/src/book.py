"""Continuous playbook for a live audience. All events use seconds at show time.
Timed strings in the authoring notation are expanded to typed events in show.json.
"""
from cues import *
from plan import *
import csv,re,collections,hashlib
ROLES={'V':'维克托','N':'阿妮亚','L':'莉达','M':'铝罐','U':'伏行体'}
SFX={'01':'板外风','02':'铁皮折响','03':'机械上弦','04':'井铃双响','05':'曳引轮','06':'电话两响','07':'排风','08':'皮靴停步','09':'湿布剥开','10':'一口气','11':'走带底噪','12':'近低频','13':'滑轮滚动','14':'闩舌','15':'床褥回弹','16':'薄铝落地','17':'布料摩擦','18':'隔墙碰撞','19':'水滴','20':'沙砾擦窗','21':'线路断音','22':'电机起转','23':'掌贴玻璃','24':'投影间歇轮','25':'快门','26':'扣环拉开','27':'拉网','28':'小轮偏摆','29':'鞋底拖行','30':'木板压响','31':'铁罐摩擦','32':'底片夹摇动','33':'钥匙落入掌心','34':'小孩笑声节拍','35':'相邻回击','36':'柜脚拖痕','37':'插头通电','38':'切掉回声','39':'毛刷扫沙','40':'录音倒带'}
MUS={'0':'留空','1':'交班','2':'压差','3':'没挂断','4':'底片','5':'小床','6':'回风','7':'三脚架','8':'两道铁板','9':'多拍一张'}
VOC={'01':('带队老师','远风里的扩音喇叭。越刮越远，尾字可断。'),
'02':('教授家用答录机','旧线路，先有吸气。不要靠变声吓人。'),
'03':('莉达来电','尽量贴话筒。嘴唇试两下才连成一个字。'),
'04':('莉达来电复听','复用第三条相同的那一次呼吸。'),
'05':('洗印记录员','点名，日常工作语气。'),
'06':('被摄者','刚坐好，怕耽误别人，笑一下。'),
'07':('站负责人','从镜头右面传来，不面向受试者。'),
'08':('洗印记录员','反应过来发生了什么。尽量维持工作音量。'),
'09':('青年维克托','维克托本人录。轻，没停手。'),
'10':('旧卷最后一行','记录员低头读表，末句说得快。'),
'11':('人事处来话','电话筒里一句不耐烦的问责。'),
'12':('家访员','镜头后，按公函念到最后半句才抬头。'),
'13':('青年维克托','兼录青年。拧木螺丝时说，别把自己演成好人。'),
'14':('小时候的阿妮亚','隔房喊，吸半口气。可由成人演员配读。'),
'15':('小时候的莉达','从门外回一句，像是马上会摔着。'),
'16':('重放人事处来话','用第十一条的原始录音。断在女儿之前。'),
'17':('站负责人回声','取第七条磁带的后半截。不加旁白。'),
'18':('门缝里的呼吸','只用第三条开头，留到认人之前断掉。')}
def csvfile(p,heads,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        out=csv.writer(f);out.writerow(heads);out.writerows(rows)
def sl(t):
    return '%02d:%02d'%divmod(int(t),60)
CUTMAP={(sec(v[2]),v[1]):n for n,v in enumerate(CUTS,1)}
def entries(v):return v.split('|') if v else []
class Track:
    def __init__(self,lane,begin,end):
        self.lane=lane;self.begin=sec(begin);self.end=sec(end);self.rows=[]
    def part(self,chapter,z,near,m):
        self.ctx=chapter,z,near,str(m)
    def add(self,t,title,player,act,light,fx,lines='',device='',props='',risk='',*,z=None,m=None,near=None):
        ch,zone,close,mu=self.ctx
        if near is None:near=close
        zone=z or zone
        assert zone in NAMES and set(near)<=set(ROLES)
        a=sec(t)
        oid={'共':'Q','归':'F'}.get(self.lane,self.lane)+'-'+t.replace(':','')
        lane='ALL'if self.lane in ('共','归')else self.lane
        actions={}
        for v in entries(act):
            assert v[0] in ROLES and v[1]==' ' and v[0] not in actions,v
            actions[v[0]]=v[2:]
        row=dict(id=oid,clock=t,start=a,track=lane,chapter=ch,zone=zone,title=title,
            player=player,actions=actions,near=list(near),light=light,music='M0'+(str(m)if m is not None else mu),
            sounds=[],lines=[],devices=[],props=props.split(),guard=risk or ('演员按队尾速度，不要求口头回应。'if near else '后排看漏时留住焦点，场监从侧面补光。'),
            cut=CUTMAP.get((a,zone),0))
        for tok in fx.split():
            k,_,d=tok.partition('@');assert k in SFX
            row['sounds'].append(dict(id='F'+k,at=a+int(d or 0),name=SFX[k]))
        for txt in entries(lines):
            pat=re.fullmatch(r'(\d+)(V|N|L|M|U|!\d\d)\[([^\]]*)\](.+)',txt);assert pat,txt
            t0,name,note,line=pat.groups();at=a+int(t0);vo=name[0]=='!'
            talk=VOC[name[1:]][0]if vo else ROLES[name]
            if vo:note=note or VOC[name[1:]][1]
            else:assert name in actions,(row['title'],txt)
            dur=max(2,math.ceil(len(line)/3.7+.38))
            row['lines'].append(dict(id='R'+name[1:]if vo else name+'-'+stamp(at).replace(':',''),kind='录音'if vo else'现场',role='VO'if vo else name,voice=talk,at=at,seconds=dur,text=line,how=note))
        for tok in entries(device):
            sig,verb=tok.split(' ',1);k,_,d=sig.partition('@')
            row['devices'].append(dict(id=k,at=a+int(d or 0),call=verb))
        self.rows.append(row)
    def done(self):
        assert self.rows[0]['start']==self.begin
        for i,q in enumerate(self.rows):
            q['end']=self.rows[i+1]['start']if i+1<len(self.rows)else self.end
            a=q['start'];q['duration']=h=q['end']-a
            assert 0<h<=49,(q['clock'],h)
            for f in q['lines']+q['sounds']+q['devices']:
                assert a<=f['at']<a+h and f['at']+f.get('seconds',0)<=a+h,(q['clock'],h,f)
            beats=[dict(at=a,track='玩家',desc=q['player']),dict(at=a,track='灯光',desc=q['light']),dict(at=a,track='配乐',desc=q['music']+' '+MUS[q['music'][-1]])]
            for r,action in q['actions'].items():
                parts=action.split('→')
                for j,v in enumerate(parts):beats.append(dict(at=a+int(h*j/len(parts)),track=r,desc=v.strip()))
            for v in q['sounds']:beats.append(dict(at=v['at'],track='音效',desc=v['id']+' '+v['name']))
            for v in q['devices']:beats.append(dict(at=v['at'],track='设备',desc=v['id']+' '+v['call']))
            for v in q['lines']:beats.append(dict(at=v['at'],track='台词',desc=v['voice']+'「'+v['text']+'」'))
            q['beats']=sorted(beats,key=lambda x:x['at'])
        return self.rows
def whole():
    import act1,act2,act3
    rows=act1.build()+act2.west()+act2.east()+act3.build()
    rows.sort(key=lambda q:(q['start'],q['track']))
    assert len({q['id']for q in rows})==len(rows)
    assert sorted(q['cut']for q in rows if q['cut'])==list(range(1,9))
    data={}
    for k in 'AB':
        rr=[q for q in rows if q['track']in ('ALL',k)]
        assert rr[0]['start']==0 and rr[-1]['end']==4200 and all(e['end']==f['start']for e,f in zip(rr,rr[1:]))
        windows=[]
        for q in rr:
            if q['near']:continue
            if windows and windows[-1][1]==q['start']:windows[-1][1]=q['end']
            else:windows.append([q['start'],q['end']])
        quiet=sum(y-x for x,y in windows)
        assert quiet>=1680
        ll=sorted((v for q in rr for v in q['lines']),key=lambda z:z['at'])
        for u,v in zip(ll,ll[1:]):assert u['at']+u['seconds']<=v['at'],(u,v)
        data[k]=dict(no_near=quiet,windows=windows,count=len(rr),on_mic=sum(v['seconds']for v in ll),line_count=len(ll))
    return dict(name='十二号站',edition=2,duration=4200,roles=ROLES,rooms=NAMES,parts=[1170,1890],stats=data,fx={'F'+k:v for k,v in SFX.items()},music={'M0'+k:v for k,v in MUS.items()},cuts=CUTS,cues=rows)
def get():
    return json.loads((D['02']/'show.json').read_text())
if __name__=='__main__':
    results=whole();savej(D['02']/'show.json',results)
    print('Events:',len(results['cues']),sum(len(q['beats'])for q in results['cues']),results['stats'])
