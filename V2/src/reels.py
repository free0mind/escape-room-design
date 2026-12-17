
"""Projection reels for station windows. Every Q command maps to its own
absolute frame. A stopped projector is black. A section with no file remains
black. Intertitles are props and are never needed for player directions."""
from filmindex import *
from book import *
import csv,bisect
WINDOWS=[
# Q, short designator, clocked in and out, title, photographic process
('Q0','a',7,78,'交班影带','影'),
('Q0','b',99,177,'手持开机','沙'),
('Q0','c',315,355,'棚顶','风'),
('Q1','a',1336,1580,'第 043-Б 号','银'),
('Q1','b',1610,1738,'谁签的字','银'),
('Q2','a',1223,1352,'枕边','家'),
('Q2','b',1372,1580,'家访带','家'),
('Q2','c',1623,1788,'帘上的手','家'),
('Q3','a',782,903,'从吸气处听','磁'),
('Q3','b',1905,2036,'摆到一块儿','磁'),
('Q4','a',3898,4200,'快门之后','双'),
('Q5','a',944,985,'内面的水','影'),
('Q5','b',1023,1072,'井道风','风'),
('Q5','c',2254,2334,'跟过来的东西','影'),
('Q5','d',2538,2565,'跟过来的手','影'),
('Q5','e',3690,3692,'遮黑检点','黑')]
fps=12
# Source layers: a genuine 3D negative, printed still or a dedicated
# optical animation created in the editing stage. Last column is an edit note.
EDITS={
'Q0a':[
 (7,'belt','棉衣一件一件过线'),(35,'belt2','柜内第二层衣影赶上来'),(57,'belt3','最后一件迟到'),(65,'hold','空格，衣架演出交还实物'),(67,'off','撤下投影，等两只手')],
'Q0b':[
 (99,'BUS','实习队摄影机，资料条进画'),(115,'OUT','站内透过站窗'),(131,'BUS','外面的车还没走，风开始遮挡'),(143,'OUT','窗下留一小条缝'),(165,'shutter','风板落下的影子'),(176,'off','末端车影消失')],
'Q0c':[(315,'storm','窗口局部流沙'),(338,'wind','贴缝的布条挑起'),(354,'off','只剩地面风声')],
'Q1a':[
 (1336,'leader','先给旧卷号和导片'),(1344,'CAL','高背椅锁定'),(1352,'I1','试坐，保留笑脸和尺子'),(1373,'TAG','椅前还有他的名字吗'),(1380,'I1','上一张记录照，定住'),
 (1405,'TAG','人不见了，编号还在'),(1415,'P03','研究项目的旧卷封面'),(1423,'I2','方戒第一次露面'),(1434,'I2x','方戒特写'),
 (1454,'CAL','焦点回到刻度'),(1464,'I1','同一背景，原来身高'),(1474,'I3','肩膀碰到刻度'),(1485,'I3x','椅背已经很矮'),(1498,'WET','空椅，湿手从上沿进画'),
 (1513,'I3','记录照留在尺边'),(1521,'I4','合衣，铝筒悬在衣领上'),(1534,'TIN','空椅边站着同一个人'),(1552,'TAG','号码还在'),
 (1559,'SPL','转轴慢下来'),(1572,'white','褪成低亮灰底'),(1579,'off','停片，留出反射')],
'Q1b':[(1610,'grid','不再给脸，网还在颤'),(1638,'off','全黑'),(1652,'P04','退回来的那张纸'),(1675,'P04x','局部印章'),(1694,'P04','页边和折痕'),(1701,'line','录音，只留机器声和一条尾光'),(1737,'off','收机')],
'Q2a':[(1223,'drop','杯边一滴水'),(1245,'off','开饼干盒'),(1270,'F83','妹妹比的手势'),(1282,'F90','同一手势，七年之后'),
        (1301,'chair','旧椅背压到相纸右侧'),(1318,'off','让阿妮亚自己说'),(1340,'choke','带仓吞掉画面'),(1346,'off','留墙后的脚步')],
'Q2b':[(1372,'MAT','摄影机放得太低'),(1390,'F80','两只枕头都挤进门框'),(1401,'LET','来信挡在镜头前'),(1412,'P01','福利院的来信'),(1425,'P02','背面回函，床架响起'),
        (1432,'BED','方戒，旋掉螺栓'),(1451,'MAT','床脚下空了'),(1461,'F80','两个枕头挤在一起'),(1481,'MAT','被褥在地板上'),(1506,'F83','闪回年幼合影，带子停住'),
        (1514,'F83','1983，姐妹挤在一起'),(1524,'F90','1990，妹妹没抬身'),(1547,'F90x','她依旧比出两根手指'),(1570,'choke','最后半圈'),(1579,'off','床上的人起来了')],
'Q2c':[(1623,'drop','复现一滴水'),(1639,'palm','手影先到，另一只手晚一点'),(1666,'print','两只手退去，留下手印'),
        (1682,'off','床底有一张纸'),(1697,'remat','往回倒到旧屋的地铺'),(1715,'MAT','两双鞋停在左边'),(1732,'F80','第二只枕头'),(1741,'off','阿妮亚进门前归黑'),
        (1775,'pillow','半截枕角，在帘上动了一下'),(1787,'off','只给床前的人')],
'Q3a':[(782,'F83','第一次看见照片'),(790,'off','照片先退，灯再退'),(802,'F83','保留兔耳朵上沿'),(822,'off','回到玻璃'),(843,'REC','昨夜，四月十七日'),(865,'tape','同一盒答录带'),
        (881,'off','父亲扶住她'),(887,'rewind','从那口气开始，重放同一盒带'),(896,'tape','第二次听'),(902,'off','窗后有影子')],
'Q3b':[(1905,'pair','同一张桌，两份证据'),(1918,'F80','枕头和手'),(1940,'P02','回函'),(1953,'I2','方戒，在他女儿出事以前'),(1967,'I1','旧椅上的人'),(1984,'P03','第三卷'),
        (1997,'P05','封存单，签字在最下面'),(2013,'P05x','没有这两个孩子的名字'),(2027,'line','人事处同一条原声'),(2035,'off','阿妮亚切掉录音')],
'Q4a':[(3898,'off','站窗预热，输出保持全黑'),(3923,'thread','先走带，人物退场之前不入画'),
       (3930,'both','两扇窗。1990 的风道，2000 的闸门'),(3958,'VNT','左幅，鞋跟上有一只手'),(3986,'EAR','左幅，上一次兔耳朵'),
       (4012,'HLD','十年，肩上的布越来越旧'),(4021,'HLD2','一闪眼，她还挡在那里'),(4030,'HLD3','最后一次推回去'),
       (4039,'RIM','右幅，门里的人没有跟着出来'),(4067,'END','父亲也用后背把门抵上'),(4088,'feet','留下两双鞋'),
       (4092,'MAT','两幅合一，回到家里的地铺'),(4113,'SHT','摆好自拍'),(4120,'home','1983，第一张合影'),(4147,'again','快门之后多拍了一张'),
       (4174,'miss','父亲伸手摸空'),(4183,'stop','冻结，最后一格消失'),(4195,'off','看到最后，门口正常光另走')],
'Q5a':[(944,'wetrail','水只在玻璃里面'),(967,'drop','后面还有一滴'),(981,'off','收光')],
'Q5b':[(1023,'vent','风影在百叶后面'),(1037,'storm','西端的黄雾漫过来'),(1057,'wind','只剩余风'),(1070,'off','落到座灯')],
'Q5c':[(2254,'CRL','低位第一张脸'),(2277,'CRL2','伏行体抬头'),(2303,'CRL3','切到侧窗'),(2333,'off','侧窗归黑')],
'Q5d':[(2538,'sleeve','一只手和观众同向，从玻璃后掠过'),(2558,'off','归还折廊')],
'Q5e':[(3690,'off','节目置黑，文件故意保持全黑作为校验')]}
def handle(k):return next(v for v in WINDOWS if ''.join(v[:2])==k)
def reelname(k):return k+'_'+handle(k)[4]+'.mp4'
def subtitle(k):return k+'_'+handle(k)[4]+'.vtt'
def at(k,t):
    v=EDITS[k];j=bisect.bisect_right([a for a,_,_ in v],t+1.e-6)-1
    assert j>=0
    return [*v[j],v[j+1][0] if j+1<len(v)else handle(k)[3]]
def make():
    FROOT.mkdir(exist_ok=True,parents=True)
    data=[];allshots=[];anchors=[]
    stamps=list(csv.DictReader((D['02']/'画面时点.csv').open(encoding='utf-8-sig')))
    for c,r,a,b,name,setting in WINDOWS:
        id=c+r;v=EDITS[id];lane={'Q1':'A','Q2':'B'}.get(c,'ALL')
        assert v[0][0]==a
        seen=[]
        for x,fx,note in v:
            u,_,_,end=at(id,x);assert end>u
            allshots.append([id,lane,sl(u),sl(end),u,end,(u-a)*fps,(end-a)*fps-1,fx,note])
        for d in stamps:
            t=int(d['秒'])
            if d['屏']==c and a<=t<b:
                assert any(t==u for u,_,_ in v),(id,t)
                seen.append(t)
                anchors.append([t,sl(t),d['场记'],id,reelname(id),t-a,(t-a)*fps,d['指令']])
        assert seen,id
        data.append(dict(id=id,zone=seen,chan=c,track=lane,start=a,end=b,title=name,duration=b-a,frames=(b-a)*fps,file=reelname(id),subtitle=subtitle(id),process=setting,edits=v))
    assert len(anchors)==len(stamps)
    csvfile(FROOT/'画面时码.csv',['秒','场时','段','卷号','片名','片内秒','起帧 0','原画面指令'],sorted(anchors))
    csvfile(FROOT/'剪接表.csv',['卷号','路','开始','结束','首秒','止秒','首帧 0','末帧 0','素材','说明'],allshots)
    savej(FROOT/'放映表.json',data)
    print('CHANNELS',len(set(t['chan']for t in data)),len(data),len(anchors),len(allshots),sum(d['duration']for d in data),'seconds')
    return data
if __name__=='__main__':make()
