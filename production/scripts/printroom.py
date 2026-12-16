"""Original, in-world, vector artwork for the set. A3 PDF + editable text SVG in mm."""
from sheets import *
from math import sin,cos,pi,sqrt
import random
out=DEPT['06']/'平面置景';out.mkdir(exist_ok=True)
for t,font in [('NR','Arial Narrow Bold'),('BK','Arial Black'),('AB','Arial Bold')]:
    pdfmetrics.registerFont(TTFont(t,'/System/Library/Fonts/Supplemental/'+font+'.ttf'))
W,H=297,420
a=document(out/'ST12_平面置景.pdf',W,H,'十二号站 · 剧中图形与实物小样')
soot='#112f30';navy='#1a333f';cream='#e8dfc8';blue='#247075';pale='#94b7a8';clay='#be4028';light='#eae6d5';silt='#d5b676';ash='#6b7e77'
fonts={'NR':'Arial Narrow,Arial,sans-serif','AB':'Arial,sans-serif','BK':'Arial Black,Arial,sans-serif','M':'Menlo,monospace','MB':'Menlo,monospace','CB':'PingFang SC,Microsoft YaHei,sans-serif','CN':'PingFang SC,Microsoft YaHei,sans-serif'}
def begin(stem,label,color):
    global s,name
    name=stem
    a.bookmarkPage(name);a.addOutlineEntry(label,name)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><title>{label}</title>']
    box(0,0,W,H,color)
def finish():
    (out/(name+'.svg')).write_text('\n'.join(s+['</svg>'])+'\n')
    a.showPage()
    if not name.startswith("06_"):a.scale(mm,mm)
def box(x,y,w,h,c):
    a.setFillColor(HexColor(c));a.rect(x,y,w,h,stroke=0,fill=1)
    s.append(f'<rect x="{x}" y="{H-y-h}" width="{w}" height="{h}" fill="{c}"/>')
def circle(x,y,r,c,th=0):
    a.setLineWidth(th);a.setStrokeColor(HexColor(c));a.setFillColor(HexColor(c))
    a.circle(x,y,r,stroke=int(th>0),fill=int(not th))
    sty=f'fill="none" stroke="{c}" stroke-width="{th}"' if th else f'fill="{c}"'
    s.append(f'<circle cx="{x}" cy="{H-y}" r="{r}" {sty}/>')
def polygon(pts,c,width=0):
    a.setLineWidth(width);a.setStrokeColor(HexColor(c));a.setFillColor(HexColor(c));p=a.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:p.lineTo(*pt)
    if not width:p.close()
    a.drawPath(p,stroke=int(width>0),fill=int(not width))
    tag='polyline' if width else 'polygon'
    points=' '.join(f'{x:.3f},{H-y:.3f}' for x,y in pts)
    sty=f'stroke-width="{width}" fill="none" stroke="{c}"' if width else f'fill="{c}"'
    s.append(f'<{tag} points="{points}" {sty}/>')
def line(x,y,u,v,c=soot,th=.41):polygon([(x,y),(u,v)],c,th)
def txt(x,y,v,pt,c=soot,f='NR',align='l',w=None,exact=False):
    size=fontwidth(v,f,pt);width=w if w and (size>w or exact) else size
    x0=x-width if align=='r' else x-width/2 if align=='c' else x
    assert -.1<=x0<=W-width+.1 and y>0,(name,v,x0,width,y)
    a.saveState();a.translate(x0,y);a.scale(width/size,1);a.setFillColor(HexColor(c));a.setFont(f,pt);a.drawString(0,0,v);a.restoreState()
    weight='normal' if f in ['M','CN'] else '900' if f=='BK' else 'bold'
    s.append(f'<text x="{x0:.3f}" y="{H-y:.3f}" fill="{c}" font-family="{fonts[f]}" font-weight="{weight}" font-size="{pt}" textLength="{width:.4f}" lengthAdjust="spacingAndGlyphs">{escape(v)}</text>')
def imprint(n,code,title,ratio):
    box(11,392,275,17,navy)
    txt(16,398,'12    /    '+n,5.5,light,'MB')
    txt(69,398,title,5.3,light,'CB')
    txt(280,398,ratio,4.7,light,'MB','r')
    line(11,24,286,24,navy,.35);txt(11,15,code,3.78,navy,'CB',w=210)
    txt(286,15,'ST12   /   PROPS',3.8,clay,'MB','r')
def border(x,y,w,h,c,t=.38):polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],c,t)
def cut(x,y,w,h):
    for dx in (0,w):
        for dy in (0,h):
            line(x+dx+(1.42 if dx else -1.42),y+dy,x+dx+(4 if dx else -4),y+dy,ash,.19)
            line(x+dx,y+dy+(1.42 if dy else -1.42),x+dx,y+dy+(4 if dy else -4),ash,.19)
def emblem(x,y,r,c,l):
    circle(x,y,r,c);circle(x,y,r*.78,l)
    polygon([(x-r*.5,y-r*.34),(x,y+r*.68),(x+r*.5,y-r*.34)],c,r*.13)
    circle(x,y-r*.07,r*.21,c)
def wind():
    begin('01_观测站风暴挂图','R1    气象站旧挂图',cream)
    txt(15,396,'МЕТЕОСТАНЦИЯ   /   12',6.5,soot,'MB')
    txt(282,396,'СЕРИЯ  04   •   1984',5.8,soot,'AB','r')
    line(15,388,282,388,soot,.79)
    txt(13,341,'ПЫЛЬНАЯ БУРЯ',46,soot,'BK','l',270,True)
    circle(188,213,105,clay)
    for j in range(13):
        y=179-j*5.78;r=sqrt(105**2-(y-213)**2)
        line(188-r-4,y,188+r+4,y,cream,.7+j*.23)
    for j in range(19):
        y=121+j*7.7
        polygon([(0,y-2),(126,y+48),(255,y+83),(102,y+48),(0,y+1)],cream if j%5 else silt)
    polygon([(0,34),(0,129),(41,140),(117,124),(190,147),(245,129),(297,142),(297,34)],soot)
    for j in range(13):
        polygon([(0,100-j*5),(0,102-j*5),(72,129-j*4),(134,110-j*4),(199,130-j*3.8),(297,103-j*3.9),(297,101-j*3.9),(201,128-j*3.8),(134,108-j*4),(72,127-j*4)],blue if j%3 else pale)
    # Weather mast and a receiver house. One vanishing edge follows the slant of the dust.
    for x in [52,139]:
        line(x,120,94,282,soot,2.9)
        if x==52:line(35,123,94,282,soot,.51)
        else:line(179,122,94,282,soot,.51)
    for j in range(7):
        y=134+j*20;r=(282-y)*.268
        line(94-r,y,94+r,y,soot,1.14)
        line(94-r,y,94+r-5.4,y+20,soot,.96)
        line(94+r,y,94-r+5.4,y+20,soot,.96)
    line(94,115,94,302,soot,1.8)
    line(69,287,118,287,soot,1.59)
    circle(69,287,6.6,soot);circle(118,287,6.6,soot);circle(94,301,3.4,soot)
    polygon([(36,113),(36,151),(45,158),(129,158),(144,143),(144,112)],soot)
    txt(47,126,'12',24,cream,'BK')
    for j in range(5):box(91+8.5*j,135,5.8,8.2,silt if j!=2 else blue)
    for j in range(9):line(145,161+j*4,297,195+j*5.51,cream,.53 if j%2 else 1.12)
    txt(16,14,'ВЕТЕР   /   НАБЛЮДЕНИЯ НАД АРАЛОМ',6.41,soot,'MB',w=216)
    emblem(272,17,9,clay,cream);finish()
def ward():
    begin('02_病区录音挂图','R4    病区录音提示',navy)
    txt(16,395,'ПАЛАТА  02',6.94,light,'MB');txt(281,395,'СТАНЦИЯ  12',6.94,light,'MB','r')
    line(16,386,281,386,pale,.5)
    txt(12,310,'ТИШЕ',77,cream,'BK','l',270,True)
    # Red record spindle and six broken traces. The long, absent seventh trace points to the door.
    circle(148.5,184,106,cream);circle(148.5,184,101,clay)
    for j in range(9):circle(148.5,184,51+j*5,cream,.48)
    for k in range(3):
        t=k*pi*2/3-pi/6;pt=(148.5+cos(t)*31,184+sin(t)*31)
        circle(*pt,13.8,navy);circle(*pt,11.4,clay,.49)
    circle(148.5,184,8.8,cream);circle(148.5,184,4.3,navy)
    for j in range(6):
        x=72+26*j
        polygon([(x-5,92),(x-1,92),(x+1,103+3*j),(x+3,84),(x+5,92),(x+9,92)],navy,3)
    for y in [73,60]:
        pts=[]
        for j in range(750):
            x=16+j*265/749
            p=sum(math.exp(-((x-u)/5.4)**2) for u in [31,66,104,121,137,213]);pts.append((x,y+9*p*sin(x*1.04+(.7 if y==73 else 1.42))))
        polygon(pts,pale,1.05)
    txt(14,21,'ИДЁТ ЗАПИСЬ',32,cream,'BK','l',269,True);finish()
def paperpieces():
    begin('03_衣袋与录像带','H2 / H4 / H14 / P24   实物样签',light)
    imprint('03','H14 两版病签、配对腕带、录像贴纸和被服布标。全部图文只作近看细节。','衣袋与录像带    /    套样','1 : 1  •  mm')
    for j in range(2):
        x=21+143*j;y=298
        cut(x,y,112,71);box(x,y,112,71,cream);border(x+2,y+2,108,67,soot,.28)
        box(x+96,y+2,7,67,clay if not j else blue)
        for xx in [3.85,4.41]:circle(x+10,y+35.5,xx,ash,.3)
        txt(x+20,y+57,'ЛИЧНАЯ КАРТА',5.32,soot,'AB')
        txt(x+20,y+26,'02' if j==0 else '01',31,soot,'BK')
        txt(x+66,y+30,'ЛИДА' if not j else 'АНЯ',7.21,soot,'AB')
        line(x+18,y+22,x+91,y+22);txt(x+20,y+11,'12  /  16.04.90',4.6,soot,'MB')
        txt(x,288,['H14    旧衣内 · 莉达','备用签    阿妮娅'][j],3.5,navy,'CB')
        for ii in range(2):
            x1=x+ii*61;y1=246
            cut(x1,y1,46,22);box(x1,y1,46,22,navy);box(x1+2,y1+2,42,18,clay if j==0 else blue)
            txt(x1+23,y1+6,'Л-02' if not j else 'А-01',12.7,light,'NR','c')
        txt(x,235,'H4    腕带表面 · 46 × 22',3.5,navy,'CB')
        for k in range(2):
            x1=x+k*61;y1=154;cut(x1,y1,49,63)
            box(x1,y1,49,63,cream)
            border(x1+1.4,y1+1.4,46.2,60.2,soot,.46)
            box(x1+1.4,y1+42,46.2,19.6,soot);txt(x1+24.5,y1+48,'АРХИВ   /   12',5.31,light,'MB','c',41)
            txt(x1+24.5,y1+19,'Л-2' if not j else '08',18.2,clay,'BK','c')
            txt(x1+24.5,y1+8,'16.04.90' if not j else '17.04.00',5.16,navy,'MB','c')
        txt(x,143,'P24    病房带 · 49 × 63' if not j else 'P14    监控带 · 49 × 63',3.5,navy,'CB')
        x1=x;y1=118;cut(x1,y1,112,20);box(x1,y1,112,20,cream)
        txt(x1+5,y1+7,'ПАЛАТА 02    /    АПРЕЛЬ 1990' if not j else 'КАМЕРА 08    /    АПРЕЛЬ 2000',4.98,soot,'MB')
        box(x1+99,y1,10,20,clay if not j else blue)
    x,y=21,28;cut(x,y,166,85);box(x,y,166,85,cream)
    for j in range(2):line(x+2,y+2+j*81,x+164,y+2+j*81,navy,.32)
    txt(x+83,y+27,'12-08',40,soot,'BK','c')
    txt(198,70,'M1   胸前布标',4.36,navy,'CB');txt(198,60,'仅图形，非防护材料',3.49,navy,'CN');txt(198,52,'166 × 85 毫米',3.49,navy,'CN')
    finish()
def form():
    begin('04_值班记录复写联','R1   气象站复写记录',cream)
    line(17,386,280,386,soot,.54)
    emblem(30,364,12,soot,cream)
    txt(54,370,'МЕТЕОРОЛОГИЧЕСКИЙ ПОСТ   •   12',6.28,soot,'AB')
    txt(54,355,'ЖУРНАЛ НАБЛЮДЕНИЙ',12.9,navy,'BK')
    txt(280,371,'04 / 1989',5,soot,'MB','r')
    txt(280,355,'Ф. 12-Б',5.1,clay,'AB','r')
    x0=17;y0=172;w=263;h=146
    border(x0,y0,w,h,ash,.6)
    for j in range(1,30):line(x0+j*w/30,y0,x0+j*w/30,y0+h,ash,.48 if j%5==0 else .123)
    for j in range(1,16):line(x0,y0+j*h/16,x0+w,y0+j*h/16,ash,.39 if j%4==0 else .123)
    for j in range(7):txt(x0+j*w/6,163,f'{j*4:02d}',4.32,soot,'M','c')
    txt(17,327,'ВРЕМЯ  /  СКОРОСТЬ ВЕТРА',5.72,soot,'AB')
    txt(280,327,'АВТОГРАФ   02',5.29,soot,'MB','r')
    rng=random.Random(121989)
    for k,ink in enumerate([blue,clay]):
        z=[]
        for j in range(941):
            t=j/940
            on=.6*t+.15*sin(11*t)+.05*cos(56*t)
            f=(.22+on*.52+.03*sin(t*158)+rng.uniform(-.023,.024)) if not k else (.16+.28*t+.027*cos(58*t)+.16*math.exp(-((t-.63)/.016)**2)+rng.uniform(-.018,.02))
            z.append((x0+w*t,y0+f*h))
        polygon(z,ink,.47)
    rows=[('ВРЕМЯ','СРЕДН.','ПОРЫВ','КОД','ПРИМЕЧАНИЕ'),('00:00','05,7','08,1','02','ясно'),('04:00','07,2','09,3','02','дымка'),('08:00','09,3','11,2','02','пыль'),('12:00','14,4','21,2','04','нет связи'),('16:00','16,3','24,0','04','пыль'),('20:00','11,2','18,1','03','радио')]
    for j,row in enumerate(rows):
        y=138-13.64*j
        line(17,y-4.5,280,y-4.5,ash,.45)
        for x,word in zip([21,70,115,158,201],row):txt(x,y,word,5.4,soot if not j else blue,'AB' if not j else 'M')
    for x in (17,65,110,153,196,280):line(x,51.7,x,148,ash,.45)
    line(17,148,280,148,ash,.45)
    circle(254,52,23,clay,.7);circle(254,52,19,clay,.33)
    txt(254,50,'КОНТРОЛЬ',5.48,clay,'AB','c',36)
    txt(254,60,'12',7.7,clay,'BK','c')
    txt(254,42,'/  04  /',4.38,clay,'MB','c')
    txt(17,29,'НАБЛЮДАТЕЛЬ',4.8,navy,'AB');line(66,28,141,28,navy,.46)
    polygon([(69,30),(83,41),(75,29),(86,34),(88,30),(106,36),(92,33),(107,28),(113,39),(108,28),(127,32)],blue,.63)
    finish()
def plates():
    begin('05_六室板字','R1–R6   六室门牌版式',light)
    imprint('05','原牌 1900 × 580 毫米，按标注还原。R3 供选配，调度台上方可留空。','六室识别牌    /    缩版','NTS   •  mm')
    labels=['ВЕТЕР','ЮГ','СВЯЗЬ','БЛОК','СЕВЕР','ШЛЮЗ']
    for j,v in enumerate(labels):
        y=323-j*56.3
        x=14
        box(x,y,156,47.62,blue);border(x+2,y+2,152,43.62,pale,.41)
        for px in [x+5,x+151]:
            for py in [y+5,y+42.6]:circle(px,py,.83,soot)
        txt(x+78,y+14.5,'0'+str(j+1)+'   /   '+v,26.7,cream,'NR','c',130)
        txt(185,y+32,'R'+str(j+1),7.6,navy,'MB')
        txt(185,y+20,rooms['R'+str(j+1)][0],5.41,soot,'CB')
        txt(185,y+10,'1900 × 580',4.8,clay,'M')
        line(178,y,280,y,ash,.32)
    finish()
def sectors():
    begin('06_磁带与站内小标','P16   录音目录及钥匙牌',light)
    imprint('06','P16 卷盒、H2 钥匙挂签、P02 接收机工号。道具图形避开真实疏散与控制设施。','带库件与工号    /    实尺','1 : 1  •  mm')
    for j in range(2):
        x=19+j*135;y=255
        cut(x,y,121,121);box(x,y,121,121,navy if j else clay)
        txt(x+6,y+109,'АРХИВ    /    ЗВУК',5.44,cream,'MB')
        circle(x+60.5,y+63,36,cream);circle(x+60.5,y+63,30,blue)
        for k in range(3):
            t=k*pi*2/3+pi/2
            circle(x+60.5+16*cos(t),y+63+16*sin(t),8.5,cream)
        circle(x+60.5,y+63,3,navy)
        txt(x+7,y+9,'12-A' if not j else '12-Б',11.2,cream,'BK')
        txt(x+115,y+10,'04   /   90',5.4,cream,'MB','r')
    for j in range(3):
        x=19+j*89;y=151
        cut(x,y,76,76);box(x,y,76,76,cream);border(x+2,y+2,72,72,soot,.69)
        circle(x+38,y+38,32,navy,.69);circle(x+38,y+38,28,ash,.28)
        txt(x+38,y+47,'ПОСТ',5.53,soot,'AB','c')
        txt(x+38,y+21,['12','08','02'][j],25,clay,'BK','c')
    for j in range(4):
        x=19+j*67;y=92
        cut(x,y,54,34);box(x,y,54,34,silt);border(x+1.7,y+1.7,50.6,30.6,soot,.54)
        circle(x+9,y+17,3.4,navy)
        txt(x+31,y+10,['12','ЮГ','Б','02'][j],16,navy,'BK','c',31)
    for j in range(3):
        x=19+89*j;y=41
        cut(x,y,76,26);box(x,y,76,26,navy)
        txt(x+38,y+10,'СТАНЦИЯ   12',6.6,cream,'MB','c')
        box(x+5,y+4,66,1,clay)
    finish()
if __name__=='__main__':
    wind();ward();paperpieces();form();plates();sectors();a.save()

