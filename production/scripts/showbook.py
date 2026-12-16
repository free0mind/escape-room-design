"""Two windows per sheet. Paired A/B pages share a clock, different rooms. A3 at full size."""
from sheets import *
from score import mm as clock, rows, R,music,vo,pulses
from collections import OrderedDict
from reportlab.lib.utils import ImageReader
from pathlib import Path
import json,os
red='#bf4628';ash='#597372';cream='#f6f4ea';coal='#0c2224';light='#e0ebe6'
w,h=420,297
pages=[]
titles=['南坡失联','沿蓝管下行','没有安全候车区','两条线同时送电','回升与换线','换天气']
quotes=['先留在门口，别跟下来。','以前她怕风，我给她下雨。她打雷。','要回升，两边必须同时送电。','长手会打雷。那是我妹妹。','你们先……','她听得懂。叫她莉达。']
notes=['从这件棉衣开始跟队。只拉空袖，表演者提前离开牵引投影。','不问谁愿坐动座。按场前选项落座，未取得独立许可时全程静置。','警官与姐姐给两个明确的方向。保留需要结伴的人，最后一次两边分别数人。','上下两格同时发生，先从这一页开两路钟。不要轮流演。','警官把灯交出去。最后一次离席之后，视线要能从两组人之间切到警帽上。','最后一声雷由姐姐来补。演员先接尾人，再接应门外的人。']
pics=['POV01_暗场','POV02_暗场','R3_调度室','POV04_暗场','POV07_暗场','POV08_暗场']
for j in range(1,7):
    rs=[r for r in rows if r['music']=='M%02d'%j]
    for k in range(0,len(rs),2):
        rr=rs[k:k+2]
        if j==4:assert len(rr)==2 and rr[0]['from_s']==rr[1]['from_s']
        pages.append((j,k,rr))
def go(c,id,level0,title,y=282):
    c.bookmarkHorizontalAbsolute(id,y*mm)
    c.addOutlineEntry(title,id,level=level0,closed=level0==0)
def line_fit(p,x,y,value,target,size,c=ink,face='CN',align='l'):
    sz=min(size,size*target/max(.1,fontwidth(value,face,size)));assert sz>=3.23,(sz,value)
    p.txt(x,y,value,sz,c,face,align)
def img(p,src,x,y,w,h):
    p.c.drawImage(str(src),x,y,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
def intro(p):
    go(p.c,'title',0,'使用说明')
    p.box(0,0,w,h,cream,cream)
    p.box(0,170,w,127,coal,coal);p.box(0,168,w,2,red,red)
    img(p,DEPT['04']/'场景图'/'POV06_暗场.jpg',200,171,220,124)
    p.txt(14,277,'СТАНЦИЯ 12    /    STAGE MANAGEMENT                         VER. 12.1',4.0,'#b2d6c9','MB')
    p.txt(12.5,240,'十二号站',25,cream,'CB')
    p.txt(14,217,'全程台本    /    舞台监督与演员合排',9,cream,'CB')
    p.txt(14,188,f"70:00    4–7    +    5             {len(rows)} CUES     /     {sum(len(r['beats']) for r in rows)} BEATS",4.8,'#e7b398','MB')
    p.txt(14,148,'01    从最左边开始读',6.4,petrol,'CB');p.txt(149,148,'02    到第 23 分钟，分成两路',6.4,petrol,'CB');p.txt(284,148,'03    每一次动作都要重新确认',6.4,petrol,'CB')
    for i,grp in enumerate([
        ['每格顶栏标起止时间、房间和玩家行动。左列的时码是相对全场开演的绝对时点。目标时刻到时，先看上一个人有没有做完。','中列只写在场角色。引号前的小数字是该格内开口的秒数。后续动作看左侧分秒提示。〔N〕替换为当场学生人数，不统计 NPC。','画外音旁有 VO 编号。录音方向另见画外音录制本。演员不读动作说明，停顿给耳朵听，也给队尾找方向。'],
        ['开场到 23:00 和 35:30 后，上格演完再看下格。双线区每页上格 A、下格 B，两个领队同时推进。主控只发一次联络请求。','P 先带 A 离开 K 到 S5。B 在 D45 内听车，等 A 收尾再进。两侧人数和后场清空分别确认。合流后先让队伍站稳，再讲长手。','名义时长不含入场说明和离场复盘。漏听不返演，不让玩家复述。点名与通行不能用剧情声替代。'],
        ['右列把音乐、局部声源、灯光和机关请求并排放在同一时间窗。空白请求表示沿用前态或由人完成。台本、音频与时钟均不接执行机构。','机关给行以独立许可、现场监护和区内无人为准。拒绝或不明即保留固定席、静态景和声音。动作开始后异常，立即交由独立保护与现场应急程序。','任何人提出停止，先停戏再处理。呼叫、应急照明和实际疏散口全程有效。操作要点结合当地审查和现场实测。']]):
        y=134
        for st in grp:y=p.para(14+i*135,y,st,117,4.25,6.55,ink);y-=6
        assert y>24,(i,y)
    p.line(14,27,406,27,ash)
    p.txt(14,13,'P   马拉特      F   阿妮娅      L   莉达      M   铝罐 / 伏行体      V   维克托      ｜      L0 只在旧带中出现',4.35,ink,'CB')
    p.txt(405,13,'00    /    %02d'%len(pages),4,petrol,'MB','r')
def panel(p,r,top):
    id=r['id'];a=r['track'];c=petrol if a=='A' else red if a=='B' else ink
    go(p.c,id,1,r['start']+'  '+('' if a=='ALL' else a+'  ')+r['beat'],top)
    p.box(10,top-123,400,123,'#a0b3ae',white,.22)
    p.box(10,top-14,400,14,c,c)
    p.txt(14,top-9.5,r['start']+' – '+r['end'],5.25,white,'MB')
    p.txt(70,top-9.1,id,4.6,'#fedcbc','MB')
    word='全队' if a=='ALL' else a+' 线'
    p.txt(98,top-9.35,word+'   /   '+r['zone'],4.48,cream,'CB')
    line_fit(p,149,top-9.55,r['beat'],64,5.75,white,'CB')
    p.txt(216,top-9.0,'玩家',3.85,'#e2e8df','CB')
    line_fit(p,231,top-9.36,r['player'],166,4.52,cream,'CB')
    for x in [166,293]:p.line(x,top-14,x,top-123,'#abbebb',.28)
    for x,z,tt in [(14,161,'时间   /   触发与所见所闻'),(171,287,'演员   /   站位、开口与台词'),(298,404,'声光与设备   /   现场条件')]:
        p.txt(x,top-22.2,tt,4.08,c,'CB');p.line(x,top-25.6,z,top-25.6,'#96aca9',.26)
    yt=top-33
    for m in r['beats']:
        shade=red if m['voice_over'] else petrol if m['device'] else ash
        p.txt(14,yt,m['clock'],3.70,shade,'MB')
        txt=(' / '.join(m['device'])+'  ' if m['device'] else '')+m['action']
        yt=p.para(34,yt,txt,127,3.84,5.48,ink)
        if m['voice_over']:
            v=m['recording'];p.txt(14,yt,v['take'],3.40,red,'MB');yt=p.para(34,yt,v['voice']+'「'+v['text']+'」',126,3.78,5.44,red,'CB')
        yt-=4.36
    assert yt>top-130,(r['id'],yt-top)
    y=top-33
    for k,act in r['actors'].items():
        p.txt(171,y,k,4.3,c,'MB');p.txt(178,y,R[k],3.58,ash,'CB')
        y=p.para(196,y,act['blocking'],92,3.77,5.21,ink)
        for m in r['beats']:
            if m['speaker']==k:
                p.txt(178,y,'+'+str(m['offset_s'])+'s',3.54,red,'MB')
                y=p.para(196,y,'「'+m['line']+'」',92,3.92,5.44,c,'CB')
        if act['then']:y=p.para(196,y,'随后  '+act['then'],92,3.58,5.23,ash)
        y-=4.15
    assert y>top-130,(r['id'],y-top)
    yy=top-33
    for label,ct,clr in [('音乐',music[r['music']].split(' · ')[0]+'  /  '+r['level'],petrol),('现场',r['sfx'],ink),('灯光',r['light'],ink)]:
        p.txt(298,yy,label,3.58,ash,'CB')
        yy=p.para(312,yy,ct,93,3.87,5.53,clr);yy-=4.26
    if r['trigger']:
        p.txt(298,yy,'请求',3.58,red,'CB')
        ct=' + '.join(x['id'] for x in r['trigger'])+'   '+r['trigger'][0]['clock']
        if r['trigger'][0]['go']=='FOLLOW_A':ct+='  跟随 A'
        p.txt(312,yy,ct,3.9,red,'CB');yy-=6
        yy=p.para(312,yy,r['trigger'][0]['command'],92,3.82,5.4,red);yy-=2.8
        for cmd in r['trigger']:
            x1,y1=cmd['xy_m']
            p.txt(312,yy,f'{cmd["id"]}    X {x1:.2f}    Y {y1:.2f} m',3.5,ash,'M');yy-=5.4
    p.box(296.8,top-120.8,110.2,19.3,light,light)
    p.txt(299,top-108.5,'核对',3.68,petrol,'CB')
    q=p.para(313,top-108.5,r['gate'],91,3.86,5.75,ink,'CB')
    assert yy>top-106 and q>top-126,(id,top-yy,top-q)
def make():
    cv=document(DEPT['01']/'ST12_全程台本.pdf',w,h,'十二号站 · 全程台本与舞台提示')
    p=Paper(cv);intro(p)
    for num,(j,k,pair) in enumerate(pages):
        p.next()
        title=f'{j:02d}    /    {titles[j-1]}'
        if k==0:go(cv,'seq'+str(j),0,title)
        p.box(0,0,420,297,cream,cream);p.box(0,294,420,3,red,red)
        p.txt(10,281.2,'十二号站',7,ink,'CB');p.txt(50,281.45,'ST12      /      CALLING SCRIPT',4.14,petrol,'MB')
        p.txt(157,281.45,title,5.43,ink,'CB')
        p.txt(410,281.45,'两格同时演出     /     A  调度室    +    B  病区' if j==4 else '全队同步      /      由上到下',4.5,red if j==4 else petrol,'CB','r')
        for idx,r in enumerate(pair):panel(p,r,274-idx*130)
        if len(pair)==1:
            p.box(10,21,400,123,coal,coal)
            img(p,DEPT['04']/'场景图'/(pics[j-1]+'.jpg'),10,21,218.6667,123)
            p.txt(241,125,'TRANSITION     /     %02d'%j,4.7,'#a6dbd0','MB')
            p.para(241,94,'「'+quotes[j-1]+'」',159,7.95,12.5,cream,'CB')
            p.para(242,53,notes[j-1],149,4.45,7.4,cream)
        p.line(10,15,410,15,ash,.25)
        p.txt(10,7,'目标时刻只提示。独立许可、人员清场和监护优先。每次中止后人工复核，禁止补发。',3.68,ash)
        p.txt(409,7,'ST12     /     12.1      ·      %02d    /    %02d'%(num+1,len(pages)),3.66,ink,'MB','r')
    cv.showPage();cv.save();print(len(pages)+1,'A3 pages',len(rows),'cues',len(pulses),'actions')
if __name__=='__main__':make()

