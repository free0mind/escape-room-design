"""Time-accurate overview and individually addressable show cards."""
from folios import *
import electrics as e
from html import escape as he
from xml.etree import ElementTree as ET
def showsvg():
    p=Page(S2/'七十分钟总谱.pdf','七十分钟总谱',420,297)
    q=e.Panel(p,'70:00','十二号站    /    七十分钟总谱','RUN    +    PARALLEL   /   BASE','七十分钟总谱','导演与场监对表用。详见 70分钟流程图 和分秒提示。')
    q.lead('同一只演出钟     /     每格 5 分钟，左右对齐到秒。','实心为同行，浅色为隔景、动作或候场。')
    def X(t):return 49+350*t/4200
    for j in range(0,71,5):
        xx=X(j*60)
        q.line([(xx,64),(xx,195)],'#BCCDC8',.23,j%10!=0)
        q.text(xx,61,str(j).zfill(2),3.1,MUTED,'n','c')
    for j,z in enumerate('AB'):
        y=68+12*j
        q.text(15,y+5,'玩家 '+z,3.84,CO[z],'b')
        q.box(49,y-1,350,9.3,CO[z])
        for a,b in h['stats'][z]['windows']:
            q.box(X(a),y-1,X(b)-X(a),9.3,PALE)
        q.text(46,y+4.7,sl(h['stats'][z]['no_near']),3.03,STEEL,'m','r')
    labels=['入站','下井','答录机','分两路','合流','独行','照相','回升','尾声']
    tt=[0,390,720,1170,1890,2160,2640,3450,3930,4200]
    q.text(15,98.5,'段落',3.54,MUTED,'b')
    for j,(a,b)in enumerate(zip(tt,tt[1:])):
        q.box(X(a),91,X(b)-X(a)-.48,10.47,INK if j%2 else STEEL)
        q.text(X((a+b)/2),97.93,labels[j],3.66,WHITE,'b','c',X(b)-X(a)-1)
    for j,k in enumerate(ROLES):
        y=106+j*10.2;c=CO[k]
        q.text(15,y+5,k,3.55,c,'n');q.text(22,y+5,ROLES[k],3.55,INK,'c')
        q.box(49,y,350,7.76,'#F0F3EF')
        for z in rows:
            if k not in z['actions']:continue
            a,b=z['start'],z['end']
            q.box(X(a),y,X(b)-X(a),7.76,c if k in z['near']else'#A7C4C3')
            q.box(X(a),y,.14,7.76,WHITE)
        for z in rows:
            for d in z['lines']:
                if d['role']==k:q.line([(X(d['at']),y),(X(d['at']),y+3.01)],'#FFB83A',.508)
    q.text(15,161.5,'画外音',3.46,INK,'b')
    for z in rows:
        for d in z['lines']:
            if d['role']=='VO':
                x=X(d['at'])
                q.line([(x,156.75),(x,162.21)],DUSK if z['track']=='B' else CLAY,.73)
    qu=list(csv.DictReader((D['05']/'动作窗口.csv').open(encoding='utf-8-sig')))
    for j,k in enumerate(['T1','T2','J1–J6']):
        y=165+8.6*j
        q.text(15,y+5,k,3.52,INK,'n')
        q.text(30,y+5,['升沉','俯仰','隔景'][j],3.37,MUTED)
        q.line([(49,y+3),(399,y+3)],ASH,.27)
        for d in qu:
            if d['对象']!=k and not (j==2 and d['对象'].startswith('J')):continue
            start=X(sec(d['申请']));stop=X(sec(d['最晚画面']))
            q.box(start,y+(.12 if d['对象']!='J3' else 3.74),max(.26,stop-start),5.98 if j!=2 else 3.33,CLAY if j<2 else STEEL)
    q.line([(14,198),(406,198)],INK,.3)
    q.text(14,206,'八处演出切片',4.62,INK,'b')
    q.text(406,206,'角标为演出起点。两路的 26:38 同时发生。',3.61,MUTED,'c','r')
    for j,(title,zone,t,units,desc)in enumerate(CUTS):
        x=14+98.6*(j%4);y=211+27.5*(j//4);col=CLAY if j in (0,2,4,6)else STEEL
        q.box(x,y,96.03,25.44,SNOW);q.box(x,y,1.02,25.44,col)
        q.text(x+4,y+6.21,t,3.88,col,'n');q.text(x+22,y+6.21,title,4.08,INK,'b')
        q.text(x+92,y+6.11,zone+' / '+units,3.21,MUTED,'n','r')
        for n,r in enumerate(split(desc,87,3.276)):
            q.text(x+4,y+13.38+n*5,r,3.276,INK,'c')
    q.text(14,272,'玩家浅色段没有可对话的演员在身边。演员行内黄线为台词，L 全场只有一声“姐”。底部短条表示演出意图窗口，不能据此操作设备。',3.58,MUTED)
    q.doc.append('</g></svg>')
    content='\n'.join(q.doc)
    (S2/'七十分钟总谱.svg').write_text(content)
    p.next();p.done()
def flow():
    out=[]
    def add(x):out.append(x)
    def rect(x,y,w,h,c,r=0):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')
    def stroke(pts,col,w=1,da=False,cap=False):
        line=' '.join(str(x)+','+str(y)for x,y in pts)
        dash='stroke-dasharray="6 5"'if da else''
        add(f'<polyline points="{line}" stroke="{col}" stroke-width="{w}" fill="none" {dash}/>')
        if cap:
            x,y=pts[-1];add(f'<path fill="{col}" d="M{x-7} {y-8}l7 11 7-11Z"/>')
    def tx(x,y,txt,h=16,c=INK,weight=400,an='start',mono=False,wmax=0,font=''):
        txt=str(txt)
        family=f' font-family="{font}"' if font else ' font-family="Menlo,Consolas,monospace"'if mono and txt.isascii()else''
        actual=width(txt,'m' if family and txt.isascii()else'c',h)
        fit=''
        if wmax and actual>wmax:
            if actual>wmax*1.34:print('tight',txt,actual,wmax)
            fit=f'textLength="{wmax}" lengthAdjust="spacingAndGlyphs"'
        add(f'<text x="{x}" y="{y}" font-size="{h}" fill="{c}" font-weight="{weight}" text-anchor="{an}" {family} {fit}>{he(txt)}</text>')
    def dot(x,y,r,c,fill=WHITE):add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke-width="3" stroke="{c}"/>')
    def globalclock(q):return 303+1217*q/4200
    def ls(q):return ('同行  '+' · '.join(ROLES[k]for k in q['near']))if q['near']else '无陪同'
    def link(q):
        lane=q['track'] if q['track']!='ALL'else'A'
        add(f'<a href="全场联排.html#t={q["start"]}&amp;lane={lane}" id="{q["id"]}" target="_top"><title>{he(q["id"]+"   "+q["clock"]+"   "+q["title"]+"  /  "+q["light"])}</title>')
    def tag(q,x,y):
        if q['cut']:
            rect(x,y-17,58,24,RUST,2);tx(x+29,y,'POV '+str(q['cut']).zfill(2),13,WHITE,600,'middle',True)
    def card(q,x,y,i,short=False):
        a=q['start'];col=CO[q['track']];w=694 if short else 1470
        mark=q['id'];m=q['music']
        dev='  '.join(dict.fromkeys(d['id']for d in q['devices']))
        actor=' / '.join(ROLES[k]for k in q['actions'])or'画面'
        technical='  '.join(v['id']for v in q['sounds'])
        link(q)
        hh=97 if short else 78
        rect(x,y,w,hh-3,'#F6F5ED' if i%2 else WHITE)
        if q['cut']:rect(x,y,5,hh-3,CLAY)
        dot(x-15,y+17,6.77,col,col if q['near']else WHITE)
        tx(x+15,y+26,q['clock'],21,col,700,mono=True)
        tx(x+15,y+50,mark,14,MUTED,500,mono=True)
        tx(x+113,y+26,q['title'],20,col,640,wmax=284)
        if short:
            tx(x+431,y+24,ls(q),15,MUTED,600)
            tag(q,x+615,y+23)
            tx(x+113,y+53,q['player'],16.3,INK,wmax=560)
            tx(x+113,y+78,m+'    '+dev,14.1,STEEL,600,mono=True,wmax=252)
            tx(x+364,y+78,actor,14.2,MUTED,wmax=187)
            tx(x+670,y+78,q['zone']+'  '+NAMES[q['zone']],14.8,col,500,'end')
        else:
            tx(x+113,y+55,q['zone']+'   '+NAMES[q['zone']]+'     /    '+ls(q),15,MUTED,500)
            tag(q,x+325,y+24)
            tx(x+408,y+26,q['player'],17.1,INK,wmax=698)
            tx(x+408,y+54,'光     '+q['light'],15.7,STEEL,wmax=645)
            tx(x+1110,y+25,m+'     '+dev,16.1,CLAY if q['cut']else STEEL,650,mono=True,wmax=340)
            tx(x+1110,y+54,technical,14.84,MUTED,500,mono=True)
        add('</a>')
    w=1632;hh=304
    rect(0,0,w,hh,INK)
    tx(61,52,'STATION 12     /     RUN OF SHOW     /     02',16,'#C1CECC',500,mono=True)
    tx(58,122,'十二号站　七十分钟流程图',44,WHITE,660)
    tx(60,168,'从上往下读。中段分成两路，同时发生。点段落可跳到全场联排。',20,'#D7E1D9')
    tx(1560,80,'186',52,'#F3C597',640,'end',True)
    tx(1560,130,'场记      /      每路 159 段',19,WHITE,600,'end')
    for i,k in enumerate('AB'):
        yy=210+32*i
        tx(61,yy+11,k+'    身边无陪同    '+sl(h['stats'][k]['no_near']),16,WHITE,600)
        rect(303,yy,1217,11,'#668087',2)
        for a,b in h['stats'][k]['windows']:rect(globalclock(a),yy,globalclock(b)-globalclock(a),11,'#F6C590',1.3)
    for m in [0,600,1170,1890,2640,3300,3930,4200]:
        x=globalclock(m)
        stroke([(x,202),(x,258)],'#F0F2EC',.8)
        tx(x,281,sl(m),14.47,'#D4E3DE',500,'middle',True)
    y=hh
    rect(0,y,w,69,PALE)
    dot(85,y+34,7,STEEL,STEEL);tx(105,y+40,'可对话演员同行',17)
    dot(311,y+34,7,STEEL,WHITE);tx(331,y+40,'自行移动或隔景观演',17)
    tx(606,y+40,'M   配乐    /    F   声效    /    T   体感    /    J   机关    /    Q   画面',17,STEEL,600)
    tx(1550,y+40,'橙标     8 处十秒预演',17,CLAY,600,'end')
    y+=69
    groups=chapter(rows)
    for j,(ch,qq)in enumerate(groups):
        if j==5:continue
        dual=j==4
        cc=INK
        if dual:
            stroke([(82,y-4),(82,y+27),(863,y+27),(863,y+55)],STEEL,3.5,cap=True)
            stroke([(82,y+27),(82,y+55)],CLAY,3.5,cap=True)
            tx(461,y+21,'19:30   两路同时开始',16,STEEL,600,'middle')
            y+=58
            for side,v in enumerate('AB'):
                x=64+side*781
                rect(x,y,723,69,CO[v])
                tx(x+20,y+43,groups[j+side][0],25,WHITE,640)
                tx(x+698,y+42,'19:30  /  31:30',17,WHITE,600,'end',True)
                stroke([(x+18,y+69),(x+18,y+69+97*len(qq)+21)],CO[v],3.7)
                for i,q in enumerate(groups[j+side][1]):card(q,x+33,y+74+97*i,i,True)
            y+=74+97*len(qq)
            stroke([(863,y),(863,y+30),(82,y+30),(82,y+59)],STEEL,3.55,cap=True)
            stroke([(82,y-4),(82,y+30)],CLAY,3.5)
            tx(480,y+24,'31:30    回值班台　／　证据合流',16,CLAY,600,'middle')
            y+=66
        else:
            rect(64,y,1504,61,cc)
            tx(83,y+39,ch,23.5,WHITE,650)
            tx(1116,y+38,str(len(qq))+' 段',18,'#C8DBD6',600)
            tx(1540,y+39,qq[0]['clock']+'    /    '+sl(qq[-1]['end']),19,WHITE,620,'end',True)
            y+=66
            stroke([(82,y-5),(82,y+len(qq)*78-2)],STEEL,3.32,cap=(j!=3))
            for n,q in enumerate(qq):
                card(q,97,y,n)
                y+=78
            y+=20
    rect(0,y,w,92,INK)
    tx(69,y+55,'70:00     /     最后一帧，父亲的手摸空了。',23,WHITE,600)
    tx(1568,y+55,'02    /    贯通走位    ·    时间均为全场分秒',17,'#C7D7CF',500,'end')
    y+=92
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{y}" viewBox="0 0 {w} {y}" role="document"><title>十二号站　七十分钟流程图</title><style>a:hover rect:first-of-type,a:focus rect:first-of-type{{fill:#FCE8CE}}a{{cursor:pointer}}</style><rect width="100%" height="100%" fill="#fbfaf6"/><g font-family="PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" stroke-linejoin="round" stroke-linecap="round">\n'+'\n'.join(out)+'</g></svg>'
    xml=ET.fromstring(svg)
    assert {x.get('id')for x in xml.iter('{http://www.w3.org/2000/svg}a')}==set(z['id']for z in rows)
    (S2/'70分钟流程图.svg').write_text(svg);print('height',y)
if __name__=='__main__':showsvg();flow()
