"""Typeset the archive handouts. All paper content is fictional.
Every printed rectangle uses physical millimetres. Lettering remains selectable.
"""
from paper import *
from book import csvfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3
from pypdf import PdfReader
import random,shutil,subprocess as sp
from math import sin,cos,tau
DIR=D['06']/'凭证'
PHOTO=D['06']/'照片'
MINI=DIR/'底图';MINI.mkdir(parents=True,exist_ok=True)
CARDS=DIR/'分张';CARDS.mkdir(parents=True,exist_ok=True)
FICTION='С Т А Н Ц И Я    1 2     •     Р Е К В И З И Т'
for tag,f in dict(ty='Courier New',tb='Courier New Bold',na='Arial Narrow Bold',b2='Arial Black',sc='Georgia Italic',be='Georgia Bold Italic',wk='Times New Roman Italic',pe='Brush Script',rw='Impact').items():
    ff=TTFont('II'+tag,'/System/Library/Fonts/Supplemental/'+f+'.ttf');fm.registerFont(ff)
    assert all(ord(c) in ff.face.charToGlyph for c in 'АБВГДОЯжийёщцч')
BG='#E0CEA4';OW='#F2E5C2';CARD='#BDAC83';K='#222E2B';R='#973221';B='#243E52';DARK='#443721';BROWN='#6F5633';BL='#244550';BOTTLE='#285048'
rng=random.Random(1908)
mm0=mm
records=[]
def photo(v):return next(PHOTO.glob(v+'*.png'))
def marks(p,w,h):
    for x,y,u,v in [(0,0,-1,-1),(w,0,1,-1),(w,h,1,1),(0,h,-1,1)]:
        p.line(x+u,y,x+u*3.86,y,ASH,.14)
        p.line(x,y+v,x,y+v*3.86,ASH,.14)
def mix(a,b,fac):
    return '#' + ''.join('%02x'%round(int(a[i:i+2],16)*(1-fac)+int(b[i:i+2],16)*fac)for i in (1,3,5))
def stock(p,w,h,seed=0,col=BG):
    rng.seed(355+seed)
    p.box(0,0,w,h,col)
    c=p.c;c.saveState()
    for i in range(int(w*h*.037)):
        a=rng.random()*.209
        p.circle(rng.random()*w,rng.random()*h,min(1.21,rng.expovariate(4.21)),mix(col,rng.choice([BROWN,K,OW,DARK,WHITE]),a))
    for j in range(8):
        c.setStrokeAlpha(.118-j*.012)
        p.box(j*.63,j*.63,w-1.26*j,h-1.26*j,None,mix(col,BROWN,.24-j*.032),.72)
    c.restoreState()
def numbered(p,x,y,word,size,r,c=R,wide=55):
    a=p.c;a.saveState();a.translate(x,y);a.rotate(r)
    a.setFillAlpha(.88);a.setStrokeAlpha(.75)
    p.box(-wide/2,-size*.946,wide,size*1.945,None,c,.71,.87)
    p.box(-wide/2+.935,-size*.946+1,wide-1.87,size*1.945-2,None,c,.192,.42)
    p.label(0,-size*.319,word,size,c,'na','c',maxw=wide-5)
    a.setFillAlpha(.33)
    for i in range(round(wide*1.76)):p.circle(rng.uniform(-wide/2,wide/2),rng.uniform(-size*.922,size*.899),rng.uniform(.062,.245),mix(c,BG,.46))
    a.restoreState()
def press(p,x,y,n,t,sz=15,col=R):
    p.circle(x,y,sz,None,col,.48)
    for m in [1.38,5.48]:p.circle(x,y,sz-m,None,col,.28)
    for i,ch in enumerate(t[:22]):
        a=(.61-i/(len(t)-1)*1.22)*3.14159
        p.label(x+sin(a)*(sz-4.24),y+cos(a)*(sz-4.24),ch,2.6,col,'tb','c',angle=-a*57.2958)
    p.label(x,y-3.08,n,9.6,col,'rw','c')
    p.label(x,y-sz+2.29,'БУТАФОРИЯ',2.24,col,'na','c',maxw=13.4)
def ink(p,x,y,t,h=4.31,c=K,bold=False):
    # slight baseline and ink-pressure irregularities of carbon type
    for a in t:
        p.label(x,y+rng.uniform(-.066,.061),a,h,c if rng.random()<.94 else DARK,'tb' if bold else'ty',angle=rng.uniform(-.4,.43))
        x+=width(a,'ty',h)
    return x
def crease(p,x,y,w,h,a=0):
    c=p.c;c.saveState();c.translate(x,y);c.rotate(a)
    for v,alpha in enumerate([.09,.135,.22,.15]):
        c.setFillAlpha(alpha)
        p.box(0,-.963+.52*v,w,h,mix(BG,OW if v>1 else BROWN,alpha))
    c.restoreState()
def many(p,x,y,txt,h=4.08,d=7.13,w=133,c=K):
    for t in txt:
        if t:assert ink(p,x,y,t,h,c)<=x+w,(t,x,w)
        y-=d
    return y
def note(p,x,y,t,size=7.58,w=134,rot=-3,col=B):
    p.label(x,y,t,size,col,'pe',angle=rot,maxw=w)
def lead(p,w,h,q,r,small):
    p.label(10,h-11.6,small,2.46,BROWN,'tb')
    p.label(10,h-24,q,9.1,K,'na',maxw=w-20)
    p.label(10,h-31.6,r,3.49,K,'ty')
    p.line(10,h-36,w-10,h-36,K,.427)
    p.label(10,5.9,FICTION,1.79,BROWN,'tb');p.label(w-10,5.9,'СТ-12 / МАКЕТ',1.86,BROWN,'tb','r')
def home(p,w,h):
    stock(p,w,h,1,OW)
    lead(p,w,h,'ДЕТСКИЙ ДОМ','Письмо от 16 мая 1980 г.             № 47','ПРИАРАЛЬЕ    •    ЛИЧНОЕ ДЕЛО     /    1')
    many(p,12,h-47,[
    'Уважаемый Виктор Павлович!','',
    'Мы получили сведения о том, что',
    'на станции нельзя жить с семьёй.',
    'В посёлке пока есть только одна',
    'небольшая комната.','',
    'Можно ли на первое время забрать',
    'к себе одну из сестёр, а вторую',
    'забрать позже, когда будет',
    'готово другое жильё?','',
    'Девочки каждый день спрашивают,',
    'можно ли им поехать вместе.',
    'Просим ответить в этом месяце.'],4.31,6.77,w=w-20)
    ink(p,12,37,'Воспитатель',4.32);p.line(51,36.7,w-19,36.7,K,.177)
    note(p,66,39,'Е. А. Орлова',6.55,72,-4)
    press(p,113,31,'47','ДЕТСКИЙ ДОМ',13.62)
    crease(p,0,100.5,w,.28)
def answer(p,w,h):
    stock(p,w,h,2,'#D7C59D')
    lead(p,w,h,'ОТВЕТ','23 мая 1980 г.                    № 47/2','ПРИАРАЛЬЕ    •    ЛИЧНОЕ ДЕЛО     /    2')
    for i in range(11):p.line(10,h-49-i*11.47,w-10,h-49-i*11.47,'#918969',.189)
    texts=['Елена Андреевна,','', 'я заберу обеих.','Аню и Лиду. В один день.','', 'Мою кровать можно разобрать.', 'Вместо неё поместятся две', 'детские. Мне хватит тюфяка.', '', 'Я приеду в субботу.', 'Виктор']
    for i,v in enumerate(texts):
        if v:note(p,13+(4 if i in (2,9)else 0),h-47-i*11.47,v,9 if i!=2 else 10.73,w-25,1.35*sin(i*.76))
    p.pathline([(13,125),(45,126.4),(88,126.15),(94,126.8)],B,.45)
    p.line(29,124.2,78,124.7,B,.33)
    numbered(p,107,34,'ПОЛУЧЕНО',5.66,8.9,R,51)
    p.box(12,15,15,12,None,BROWN,.227);p.box(33,15,15,12,None,BROWN,.227)
    p.label(19.5,18.3,'А',6.3,K,'na','c');p.label(40.5,18.3,'Л',6.3,K,'na','c')
    p.pathline([(13,28),(28,9.7),(48,27.4)],B,.46)
    crease(p,0,h*.487,w,.46)
def file(p,w,h):
    stock(p,w,h,11)
    lead(p,w,h,'ОБЪЕКТ  12','Отдел кадров.      19 апреля 1990 г.','АРХИВ     12   /   043-Б   /   1990 · 04')
    many(p,12,h-49,[
        'Заявление возвращено.','',
        'В выдаче материалов станции',
        'для лечения Вашей дочери',
        'Лидии отказано.','',
        'Вы не имели права забирать их',
        'со склада без согласования.','',
        'Руководитель группы обязан',
        'представить объяснение лично.','',
        'Приложение: запись телефонного',
        'разговора, одна кассета.'],4.25,6.99,w=w-20)
    crease(p,0,105,w,.46)
    numbered(p,106,48.5,'ОТКАЗАНО',8.25,-10,R,62)
    p.line(12,34,w-12,34,K,.278)
    p.label(12,26,'Начальник отдела',4.54,K,'tb')
    p.label(12,16,'Экз.  2 / 2     ДЕЛО ЗАКРЫТО',3.4,DARK,'ty')
    note(p,80,23,'Г. Климов',8.34,53,6)
def report78(p,w,h):
    stock(p,w,h,14,'#C6B691')
    lead(p,w,h,'КОНТРОЛЬНАЯ СЪЁМКА','Станция 12   /   том 3   /   27.X.1978','ФОТОЛАБОРАТОРИЯ       •      АРХИВ 043-Б')
    p.image(photo('1978_01'),10,h-118,98,73.5)
    for j in range(4):
        x=115;y=h-49-21*j
        p.label(x,y,['№','Том','Пост','Кадр'][j],3.27,BROWN,'ty')
        p.label(x,y-11,['043','03','12','01'][j],10.46,K,'rw')
    p.line(10,81,w-10,81,K,.29)
    many(p,10,73,['Наблюдение ведётся по заданию','военного ведомства.','',
        'Цель: противовес американской',
        'программе изменения человека.','',
        'Съёмку продолжать.'],4,6.47,w=w-20)
    numbered(p,109,26,'СЕКРЕТНО',5.92,10.68,R,50)
    crease(p,0,82,w,.43)
def seal(p,w,h):
    stock(p,w,h,4,'#D4CBAD')
    lead(p,w,h,'АКТ ЗАКРЫТИЯ','20 апреля 1990 г.             № 12/04','МЕТЕОСТАНЦИЯ · ОПЕРАТИВНОЕ ДЕЛО')
    p.label(11,h-55,'12',18.4,R,'b2')
    p.label(44,h-51,'КОРПУС  Б',6.84,K,'na')
    p.label(44,h-57,'ПОДЗЕМНЫЙ ЭТАЖ',3.49,K,'ty')
    many(p,12,h-74,['Объект закрыт. Персонал выведен.','Вход через шахту опечатан.','Телефонная линия отключена.','',
    'Последняя группа.    23 ч 41 мин','Руководитель — В. П. Соколов.','', 'Вывезены: три ящика документов,','две папки, одна катушка плёнки.'],3.98,6.98,w=w-21)
    p.line(12,70,w-12,70,DARK,.3)
    p.label(12,61,'Оставшиеся внизу',4.2,K,'ty')
    for y in [48,37,26]:p.line(12,y,w-12,y,BROWN,.23)
    numbered(p,96,41,'НЕТ ДАННЫХ',6.45,7.2,R,68)
    crease(p,0,96.6,w,.37)
def dates(p,w,h):
    stock(p,w,h,6,'#F1E7CD')
    lead(p,w,h,'ВРЕМЕННАЯ СВЯЗЬ','16.04.2000     Приёмная смена   № 9','СЛУЖБА ДЕМОНТАЖА    /    УЧАСТОК 12')
    many(p,12,h-50,['Для обследования перед сносом',
        'временно подключены питание',
        'и станционная телефонная сеть.','',
        'Контрольный звонок с поста 12',
        'принят.','',
        'Служебный вход закрыт.',
        'Ключ у старшего смены.'],4.38,7.41,w=w-21)
    p.line(12,82,w-12,82,DARK,.29)
    ink(p,12,74,'ВЫЗОВ ЛИФТА',4.47,K,True)
    p.box(12,40,w-24,23,None,K,.6)
    p.label(w/2,46.6,'КИНОЗАЛ',13,K,'na','c')
    p.pathline([(20,26),(49,26),(49,33),(64,21),(49,11),(49,19),(20,19)],None,0,K,True)
    numbered(p,101,30,'16  АПР  2000',4.96,4.33,B,53)
def proof(p,w,h):
    stock(p,w,h,12,'#675946')
    for no,f in enumerate(['1978_01','1978_02','1978_03','1978_04']):
        a=no%2;t=no//2;tw=130.5;th=tw*.75;x=12+a*142;y=h-134-t*124
        p.box(x-3.1,y-6.1,tw+6.2,th+12.1,'#292420')
        for i in range(19):
            for j in [0,1]:p.box(x+.84+i*6.98,y-4.49+j*(th+6.78),3.61,2.62,CARD,r=.27)
        p.image(photo(f),x,y,tw,th)
        p.label(x,y-12.7,'III    /    043-Б    •    0'+str(no+1),3.47,OW,'ty')
    p.label(10,h-15,'ФОТОЛАБОРАТОРИЯ     12',6.87,OW,'na')
    p.label(w-11,h-15,'27.10.78     /    КОНТАКТНЫЙ ОТПЕЧАТОК',3.61,OW,'tb','r')
    p.label(12,6,FICTION,2.06,BG,'tb')

def calendar(p,w,h):
    import calendar as cal
    stock(p,w,h,69,'#E3D9BD')
    p.box(6,h-37,w-12,31,BOTTLE)
    p.label(14,h-29,'АПРЕЛЬ',18,OW,'rw')
    p.label(w-13,h-29,'2000',18,BG,'na','r')
    p.label(10,h-46,'ВТОРНИК      •      18    /    04',5.74,R,'tb')
    p.label(w-11,h-46,'109',6,BROWN,'na','r')
    for j,t in enumerate(['ПН','ВТ','СР','ЧТ','ПТ','СБ','ВС']):
        x=19.4+j*18.13
        p.label(x,h-61,t,5.3,K if j<5 else R,'na','c')
        for i,a in enumerate(cal.monthcalendar(2000,4)):
            y=h-77-16*i
            if a[j]:p.label(x,y,str(a[j]),8.91,K if j<5 else R,'na','c')
            if a[j]==18:
                c=p.c;c.saveState();c.setStrokeColor(HexColor(B));c.setLineWidth(.5)
                c.ellipse(x-7.3,y-4.21,x+7.79,y+9.94,stroke=1,fill=0)
                c.ellipse(x-7.5,y-4.57,x+8.01,y+10.45,stroke=1,fill=0)
                c.restoreState()
    p.line(10,60,w-10,60,BROWN,.39)
    note(p,10,50,'Демонтаж. Восточный пост.',7.98,w-20,-1.2)
    for j in range(3):p.line(10,44-j*10,w-10,44-j*10,'#9A8C70',.22)
    note(p,13,37,'Вернуть ключ на вахту.',7.86,w-20,2.2)
    p.label(10,9,FICTION,2.16,BROWN,'tb')
    p.label(w-10,9,'СТ-12',3.79,BOTTLE,'na','r')
def route(p,w,h):
    stock(p,w,h,59,'#D3C698')
    p.box(9,h-14,5,5,R)
    p.label(16,h-14,'СЕВЕРНОЕ ПРИАРАЛЬЕ  •  1989',3.89,K,'tb')
    p.label(w-9,h-13,'V—IX',3.21,BROWN,'ty','r')
    p.label(8,h-39,'АВТОБУС',21.2,K,'rw')
    p.label(w-10,h-39,'№ 12',13,R,'na','r')
    p.line(9,h-44,w-10,h-44,K,.72)
    p.label(10,h-54,'ОСТАНОВКА',4.2,K,'na')
    for i in range(3):p.label(w-10-21*(2-i),h-54,'I II III'.split()[i],4.8,K,'na','r')
    for j,(name,times)in enumerate([('Посёлок','06.20 13.50 18.00'),('Порт','06.38 14.08 18.18'),('Восточный пост','06.44 14.14 18.24'),('Метеостанция','06.52 14.22 18.32'),('Разъезд','07.07 14.37 18.47'),('Склад','07.35 15.05 19.15')]):
        y=h-69-13*j
        c=R if j==3 else K
        p.line(9,y+8.75,w-10,y+8.75,BROWN,.21)
        p.label(10,y,name,4.8,c,'tb',maxw=55)
        for i,t in enumerate(times.split()):p.label(w-10-21*(2-i),y,t,4.3,c,'tb','r')
    p.line(9,71,w-10,71,K,.48)
    many(p,10,61,['Время местное.','Высадка по требованию.','При сильном ветре движение','может быть приостановлено.'],4.29,7)
    numbered(p,99,28,'ОТМЕНЕНО',7.3,9.4,R,61)
    p.label(10,8,FICTION,2,BROWN,'tb')
def register(p,w,h):
    stock(p,w,h,92,'#E0D1AA')
    lead(p,w,h,'ЖУРНАЛ СЪЁМКИ','Фотолаборатория   •   Том III   •   1978','ОБЪЕКТ  12     /     043-Б')
    for j,line in enumerate(['КАДР       СЪЁМКА        ПРИМЕЧАНИЕ','01         16 мм','02         16 мм','03         16 мм','04         16 мм','05','06','07','08']):
        y=h-52-j*12
        p.line(10,y-3,w-10,y-3,'#968269',.19)
        ink(p,11,y,line,4.54,K,j==0)
    for u in (32,70):p.line(u,59,u,h-43,'#968269',.19)
    for j,word in enumerate(['Левее','Крупный план','Отвести стул','В костюме']):
        note(p,75,h-64-j*12,word,6.45,56,2.2-j*.8)
    crease(p,0,h*.489,w,.36)
    ink(p,12,45,'Фотограф',4.22);p.line(45,45,w-12,45,BROWN,.23)
    note(p,56,44,'В. П. Соколов',7.92,74,2.13)
    p.line(11,33,w-11,33,K,.24)
    numbered(p,47,24,'НЕ СТИРАТЬ',5.4,-4,B,61)
    p.label(w-14,19,'III',8.04,BROWN,'na','r')
def bed(p,w,h):
    stock(p,w,h,53,'#DED2A8')
    lead(p,w,h,'ЛИЧНЫЕ ВЕЩИ','Опись   /   18.04.1990    Изолятор','СТАНЦИЯ 12   /   02')
    p.label(11,h-53,'Имя',5,K,'ty');p.line(24,h-53,w-11,h-53,BROWN,.23)
    note(p,36,h-51,'Лида',10,63,1.78)
    many(p,11,h-72,['1. Сменная рубашка','2. Серый шерстяной шарф','3. Снимок в рамке','4. Коробка из-под печенья'],4.61,10.71,w=127)
    p.line(11,90,w-10,90,BROWN,.38)
    p.label(11,80,'Кому выдать',4.4,K,'ty')
    for j in range(4):p.line(11,65-j*12.1,w-11,65-j*12.1,'#9D916D',.193)
    note(p,12,67,'Ане. Только в руки.',8,117,-.2)
    note(p,14,54,'Фотографию не забирать.',7.93,119,1)
    numbered(p,105,25,'02',8.7,-8.3,B,42)
    crease(p,0,h*.456,w,.31)
def yearbook(n):
    def art(p,w,h):
        stock(p,w,h,31+n,'#DFD5B6')
        f=photo(str(n)+'_合影' if n!=1980 else'1980_')
        pw=153 if n!=1980 else 141
        p.image(f,(w-pw)/2,9,pw,pw*(2/3 if n!=1980 else .75),'contain')
        p.label(9,3.28,'СЕМЬЯ    /    ДОМАШНИЙ АРХИВ',2.27,BROWN,'tb')
        p.label(w-10,2.7,str(n),4.61,DARK,'be','r')
        p.label(w/2,3.18,'•   МАКЕТ   •',1.91,BROWN,'ty','c')
    return art
def tagset(p,w,h):
    rng.seed(14)
    p.box(0,0,w,h,'#FAF8F0')
    p.label(11,h-12,'12  /  现场贴签',5.34,K,'b')
    p.label(w-12,h-12,'02    ·    1∶1    /   mm',3.03,BROWN,'c','r')
    p.line(11,h-17,w-11,h-17,K,.38)
    def begin(x,y,w,h,name):
        p.label(x,y+h+3.68,name,3.09,K,'c')
        p.c.saveState();p.c.translate(x,y);marks(p,w,h)
        stock(p,w,h,int(x+y),BG);p.box(0,0,w,h,None,BROWN,.21)
    def end():p.c.restoreState()
    def tape(x,y,title,code,day,band):
        begin(x,y,86,13.4,title)
        p.box(0,0,7,13.4,band)
        p.label(3.5,4.69,'A',5.17,OW,'na','c')
        p.label(10,5.47,code,4.34,K,'tb')
        p.label(10,1.75,'КОПИЯ  /  РЕКВИЗИТ',2.15,K,'ty')
        p.label(83,2.38,day,5,B,'pe','r')
        end()
    for y,copy in [(249,'01'),(219,'02')]:
        tape(12,y,'E04   /   家中答录带   '+copy,'17.04.00   •   23:53','Аня',R)
        tape(112,y,'A16   /   人事来电   '+copy,'19.IV.90   •   ОК','отдел кадров',R)
    begin(12,142,74,58,'Y14   /   家访复录带')
    p.box(4,44,66,9,BOTTLE)
    p.label(6,46.6,'ДОМАШНИЙ АРХИВ',4.76,OW,'na')
    p.label(67,46.6,'01',4.45,BG,'rw','r')
    for j,t in enumerate(['Наш дом, 1980 г.', 'Аня и Лида', '1983 / 1990']):
        p.line(5,32-10*j,69,32-10*j,BROWN,.22)
        note(p,6,33-10*j,t,7.13,61,1.1)
    p.label(6,5,'КОПИЯ   •   РЕКВИЗИТ',2.66,BROWN,'tb')
    end()
    for j in range(2):
        begin(100,173-31*j,87,17,'H03   /   相机包皮签'if not j else'H11   /   备用钥匙软签')
        p.box(2,2,83,13,None,BROWN,.32,.51)
        p.circle(9,8.5,3,None,K,.46)
        p.label(17,7.3,'В. П. СОКОЛОВ' if not j else'В. П. С.   /   12',5.29,DARK,'na')
        p.label(17,3.5,'ФОТО        •        РЕКВИЗИТ'if not j else'ЗАПАСНОЙ   •   РЕКВИЗИТ',2.23,DARK,'tb')
        p.box(74,3.6,7,9.7,BOTTLE if not j else R)
        end()
    begin(12,110,141,14,'Y14   /   侧脊')
    p.box(123,0,18,14,R)
    p.label(132,4.05,'01',7,OW,'rw','c')
    p.label(5,4.97,'Аня и Лида  /  1980  •  1983  •  1990',5.3,K,'pe')
    p.label(116,5.15,'МАКЕТ',3.2,BROWN,'tb','r')
    end()
    for j in range(2):
        begin(12+100*j,43,86,48,'Y12   /   公文盒   '+str(j+1))
        p.label(7,35,'ФОТОАРХИВ',6.67,K,'na')
        p.label(77,34,'12',9.3,K,'rw','r')
        p.line(7,29,78,29,K,.43)
        p.label(7,17,'043-Б',8.97,R,'tb')
        p.label(8,6,'ТОМ  III   /   1978—1990  /  МАКЕТ',3.42,BROWN,'tb')
        end()
    p.label(12,27,'虚构道具  /  每次换场前按下方尺条核对试印缩放。',3.13,BROWN,'c')
    for j in range(11):
        x=12+10*j;p.line(x,11,x,17 if j%5==0 else 14,K,.24)
    p.line(12,11,112,11,K,.24);p.label(118,11,'100 mm',3,K,'tb')

def wear(p,w,h,s,colors):
    rng.seed(1325+s)
    for k in range(round(w*h*.041)):
        q=rng.random();x=rng.uniform(4,w-5);y=rng.uniform(4,h-5)
        c=rng.choice(colors)
        p.line(x,y,x+q*.65,y+q*.17,c,min(.86,rng.expovariate(5)))
    for j in range(4):
        x,y=[(13,13),(w-12,13),(13,h-12),(w-13,h-13)][j]
        p.circle(x,y,1.51,mix(BG,K,.47))
        p.circle(x+.55,y+.54,1.22,BROWN)
        p.circle(x+.55,y+.54,.59,K)
        p.line(x-1.85,y-3.15,x-4,y-6,mix(BG,BROWN,.75),.5)
def poster(k):
    def art(p,w,h):
        rng.seed(710+k)
        paper,red,ink=[('#DBCC9D','#A73827','#202F2E'),('#E1D8B2','#B1462A','#265753'),('#D6C191','#A5402C','#25353F')][k]
        def poly(q,c=ink):p.pathline(q,None,0,c,True)
        def t(x,y,word,size,col=ink,w=232):p.label(x,y,word,size,col,'rw',maxw=w)
        stock(p,w,h,18+k,paper)
        if k==0:
            # Film. Perforated diagonal sheet and enlarged shutter, printing through three inks.
            p.circle(127,235,105,red)
            p.circle(127,235,79,ink)
            p.circle(127,235,70,None,paper,1.9)
            for j in range(7):
                c=p.c;c.saveState();c.translate(127,235);c.rotate(j*360/7)
                poly([(-3,61),(43,41),(13,-2),(-4,10),(-4,32)],paper)
                p.line(-.4,45,-.4,58,ink,.53)
                c.restoreState()
            p.circle(127,235,13.18,ink)
            p.circle(127,235,9.5,red)
            c=p.c;c.saveState();c.translate(w*.528,172);c.rotate(19)
            p.box(-111,-34,222,68,ink)
            for j in range(17):
                for a in (-1,1):p.box(-107.3+j*12.83,a*27.7-2.74,8.04,5.49,paper,r=.62)
            for j in range(4):
                p.box(-102.6+j*52.9,-21,46.5,42,red if j==2 else paper)
                if j==2:
                    p.circle(23.6,5,10.8,ink)
                    poly([(6,-20),(11,-11),(24,-8),(35,-11),(42,-20)])
            c.restoreState()
            p.box(16,312,135,52,ink)
            t(21,319,'СВЕТ',47,paper)
            t(18,78,'ГУБИТ ПЛЁНКУ',31.5)
            p.box(18,36,w-36,30,ink)
            p.label(w/2,45,'ЗАКРОЙ ДВЕРЬ',16.68,paper,'na','c')
            p.label(w-18,339,'16',28.94,red,'rw','r')
            p.label(w-18,328,'ММ',9,red,'na','r')
        if k==1:
            p.box(18,34,w-36,298,ink)
            p.circle(119,211,92,paper)
            # window perspective, tilted pillow, folded sheets
            poly([(102,133),(222,171),(222,311),(102,297)],red)
            for i in range(2):
                for j in range(2):
                    a=108+i*57;b=229-42*j+6*i
                    poly([(a,b),(a+48,b+8),(a+48,b+34),(a,b+28)],ink)
            poly([(107,174),(215,204),(215,296),(107,289)],ink)
            p.pathline([(154,302),(154,187)],paper,5)
            p.line(99,230,226,250,paper,5)
            for i in range(3):
                x=181+6*i;y=279-13*i
                p.pathline([(x+23,y),(130+i*7,y-7),(95-i*5,y-29-i*4),(54,y-31-i*3)],paper,2.64)
            poly([(63,164),(116,201),(238,149),(238,76),(68,76)],red)
            poly([(48,195),(109,213),(232,158),(137,114),(48,137)],paper)
            poly([(55,198),(111,211),(155,191),(92,165)],ink)
            poly([(134,108),(245,158),(245,104),(134,60)],ink)
            for i in range(4):
                p.pathline([(136,136-12*i),(221,171-12*i)],red,2.35)
            p.box(33,49,10,164,paper,r=4)
            p.line(34,173,131,133,paper,6)
            p.box(124,43,11,103,paper,r=4.6)
            t(18,338,'ТИШИНА',40,red)
            p.box(19,34,w-38,50,paper)
            p.box(27,66,112,12,red)
            for j in range(3):p.circle(37+j*10,72,2.45,paper)
            p.label(26,42,'БОЛЬНЫЕ ОТДЫХАЮТ',19,ink,'na')
            p.label(237,68,'02',11,red,'rw','r')
        if k==2:
            p.box(20,76,w-40,248,ink)
            p.circle(143,246,66,red)
            for i in range(12):
                y=119+i*6.65
                p.line(28,y,239,y+33,mix(paper,red,.02*i),2.87-i*.154)
            poly([(44,91),(107,248),(179,247),(217,90)],paper)
            poly([(51,81),(112,241),(170,241),(207,79)],ink)
            poly([(203,89),(153,117),(141,235),(180,189)],red)
            p.box(110,260,5,49,paper)
            poly([(116,303),(154,309),(227,323),(231,307),(157,279),(116,275)],paper)
            for j in range(3):
                x=129+35*j
                poly([(x,305+j*7),(x+15,307+j*7),(x+18,281+j*12),(x+3,277+j*12)],red)
            t(70,106,'12',77,paper)
            t(17,331,'ПЫЛЬНАЯ БУРЯ',34.3,red)
            p.label(w/2,45,'ПЕРЕЖДИ НА СТАНЦИИ',19.62,red,'na','c')
        p.line(18,26,w-18,26,ink,.618)
        p.label(18,17,['ФОТОЛАБОРАТОРИЯ','ИЗОЛЯТОР','МЕТЕОСТАНЦИЯ'][k]+'    /    12',4.34,ink,'tb')
        p.label(w-18,17,FICTION,2.82,ink,'tb','r')
        wear(p,w,h,k,[paper,mix(paper,ink,.24),mix(paper,red,.14)])
    return art

def horizontal(k):
    def art(p,w,h):
        stock(p,w,h,70+k,'#D5C496' if k else '#1B3B38')
        c=R if k else BG;d=K if k else OW
        p.box(7,7,w-14,h-14,None,c,2.23,4.5)
        p.box(11,11,w-22,h-22,None,c,.5,3.8)
        if k:
            p.circle(136,h/2,73,c)
            p.circle(136,h/2,61,K)
            for j in range(6):
                a=2*3.141593*j/6+.2
                p.circle(136+39*cos(a),h/2+39*sin(a),13.66,BG)
            p.circle(136,h/2,10,c)
            p.label(228,134,'ФОТОЛАБОРАТОРИЯ',48,d,'rw',maxw=371)
            p.label(228,82,'ИДЁТ ПРОЯВКА',38,c,'na')
            p.label(230,44,'ВХОД ЗАПРЕЩЁН',18,d,'tb')
        else:
            p.box(68,31,125,h-62,BG)
            p.label(130.5,67,'18',95,R,'rw','c')
            p.label(130.5,43,'ВТОРНИК',16.5,K,'tb','c')
            p.label(224,120,'ПОСТ  12',24,c,'tb')
            p.label(223,75,'АПРЕЛЬ  2000',46,d,'na')
            p.label(224,41,'ПЕРЕД СНОСОМ',18,BG,'tb')
        for a in (.06,.94):p.circle(a*w,h*.5,4.85,None,d,.5)
        p.label(w-22,19,FICTION,3.3,d,'tb','r')
        wear(p,w,h,9+k,[mix(BROWN,K,.23),mix(BG,K,.38)])
    return art
def catalogue():
    return [
        ('P01','来信',home,'B06 · Y13','1980 年，福利院问镇上只有一小间房，能否先接走一个。信里两人每天都在问，能不能一起走。'),
        ('P02','回函',answer,'B06 · Y13','维克托答应在同一天接两个孩子。拆了自己的床就能放两张小的，自己睡褥子。B 路先压住这一页。'),
        ('P03','军事旧卷',report78,'A05','1978 年军事部门为与美国抗衡留下的观察记录。页上有椅子和试坐者。编号与底片一同出现。'),
        ('P04','人事退件',file,'A15 · Y12','1990 年 4 月 19 日，申请被退回。未经准许从站里私取材料给女儿治病，须到人事处解释。附电话录音。'),
        ('P05','封存单',seal,'A05 · Q3','1990 年 4 月 20 日，最后一批人撤离，负责人为维克托。所留人员一栏只盖了“无资料”。'),
        ('P06','复机单',dates,'E12','2000 年 4 月 16 日，拆除勘验前临时接通电源和站内电话。呼叫井舱的位置在放映厅。'),
        ('P07','车表',route,'H19','1989 年夏季的公交时刻，因大风可暂停，盖注销戳。作候车室旧纸。'),
        ('P08','拆除班月历',calendar,'H07 · H17','拆除班的四月日历，18 日在周二。圈出当日，与实习队自带录像的日期相同。'),
        ('P09','拍摄表',register,'A09','1978 年第三卷，按序写下偏头、近景、挪椅、穿衣。用在底片架后的墙板。'),
        ('P10','私人物品表',bed,'B23','隔离病区只留一张莉达的物品表，上面写着照片不要拿走。'),
        ('P11','试坐到封衣',proof,'A04 · A19','同一把椅、同一把尺、四个画格。裁边前可整张使用，按卷片宽度等比缩放。',297,284),
        ('P12','两只枕头',yearbook(1980),'B03 · Q2','1980 年家访影像的工作照，留给影带作比照。',174,116),
        ('P13','妹妹的手',yearbook(1983),'Y25 · E05','1983 年，妹妹在姐姐头顶比兔耳朵。透明套与饼干盒各备一张。',174,116),
        ('P14','病房合影',yearbook(1990),'Y25 · B07','1990 年病中合照，保留方戒和手势。不要剪掉照片上缘。',174,116),
        ('P15','磁带与皮签',tagset,'E04 · A16 · Y12 · Y14 · H03 · H11','答录带标明 4 月 17 日 23:53。人事卷为 1990 年。家访带正签 74×58，侧签 141×14。皮签可随替件调整。',210,297),
        ('P16','关门避光',poster(0),'A20','光会毁掉胶片，关门。洗印室墙面张贴稿。',266,386),
        ('P17','病房安静',poster(1),'B16','病人在休息。挂图的替换稿，保留窗户和枕头轮廓。',266,386),
        ('P18','进站避风',poster(2),'H07','沙尘暴来时进站等候。老站务栏张贴稿。',266,386),
        ('P19','拆除班横牌',horizontal(0),'H17','18 日，星期二。拆除前的值班日期。按原牌留框。',575,188),
        ('P20','洗印室横牌',horizontal(1),'A20','正在显影，禁止进入。与 A20 竖版张贴稿分开使用。',646,211)]
def render(paper):
    code,title,fn,ref,desc,*size=paper
    w,h=size or(148,210)
    stem=code+'_'+title
    a=Page(CARDS/(stem+'.pdf'),stem,w,h);fn(a,w,h)
    a.next();a.done()
    records.append(dict(id=code,title=title,prop=ref,detail=desc,w=w,h=h,file='分张/'+stem+'.pdf',img='底图/'+code+'.jpg'))
    makejpeg(a.path,MINI/code,1900 if code in ['P19','P20','P11'] else 1360)
def makejpeg(file,name,side):
    sp.run(['pdftoppm','-scale-to',str(side),'-singlefile','-jpeg','-jpegopt','quality=93,progressive=y',str(file),str(name)],check=True)
def sheets():
    from pypdf import PdfWriter,Transformation
    # A3 reuses the vector pages. impose the long metre plates in two sections with 20mm overlap.
    head=TEMP/'check/headers.pdf'
    order=[(1,2),(3,4),(5,6),(7,8),(9,10),(11,),(12,13,13,14),(15,),(16,),(17,),(18,),(19,),(19,),(20,),(20,)]
    q=Page(head,'场内物料  ·  试印合版',297,420)
    templates=[]
    for i,order1 in enumerate(order,1):
        q.c.saveState()
        if len(order1)==2 or i>=12:q.c.translate(297,0);q.c.rotate(90)
        W,H=(420,297)if len(order1)==2 or i>=12 else(297,420)
        q.label(12,H-10,'十二号站     /     试印     02'+('        '+records[order1[0]-1]['id']+'     '+records[order1[0]-1]['title']+'    /    '+records[order1[0]-1]['prop'] if i in [9,10,11] else ''),3.61,K,'b')
        q.label(W-12,H-10,'%02d   /   15'%i,3.53,K,'tb','r')
        q.line(12,H-13,W-12,H-13,K,.32)
        q.line(12,11,112,11,K,.2)
        for j in range(11):q.line(12+j*10,11,12+j*10,14.2 if j%5==0 else 12.8,K,.19)
        q.label(116,10,'100 mm',2.46,K,'tb')
        pg=[]
        for j,k in enumerate(order1):
            r=records[k-1];w,h=r['w'],r['h'];angle=0;x=(W-w)*.5;y=(H-h)*.5;sc=1;off=0;clip=None
            if len(order1)==2:x=W/2-w-13 if not j else W/2+13
            if k==11:sc=.9;x=(W-w*sc)/2;y=(H-h*sc)/2
            if len(order1)==4:
                angle=90;x=W/2+(-7 if j%2==0 else 7+h);y=H/2+(7 if j<2 else-7-w)
            if i>=12:
                d=w*.5+10;off=0 if i%2==0 else w-d;x=(W-d)*.5;y=(H-h)*.5
                clip=(off,0,off+d,h)
                q.label(W-12,10,'左半幅   /   右侧搭接 20 mm'if off==0 else'右半幅   /   左侧搭接 20 mm',3.09,BROWN,'c','r')
                a=x+10 if off else x+d-10
                for b in (y-5,y+h+1):q.line(a,b,a,b+4,R,.28)
            q.c.saveState();q.c.translate(x,y);q.c.rotate(angle)
            marks(q,(d if clip else w)*sc,h*sc)
            if k not in [12,13,14,16,17,18]:q.label(5,h*sc+4,r['id']+'   '+r['title']+'   /   '+r['prop']+('   ·   90%'if sc<1 else''),3.21,K,'b')
            q.c.restoreState()
            tr=Transformation().scale(sc).rotate(angle).translate(x*mm-off*mm,y*mm)
            if W==420:tr=tr.rotate(90).translate(297*mm,0)
            pg.append((r,clip,tr))
        templates.append(pg);q.c.restoreState();q.next()
    q.done()
    dst=PdfWriter();pages=PdfReader(head).pages
    srcs={r['id']:PdfReader(DIR/r['file'])for r in records}
    for i,pg in enumerate(templates):
        page=dst.add_page(pages[i])
        for r,clip,tr in pg:
            src=srcs[r['id']].pages[0]
            if clip:
                l,b,R1,t=clip
                src.cropbox.lower_left=(l*mm,b*mm);src.cropbox.upper_right=(R1*mm,t*mm)
            page.merge_transformed_page(src,tr,over=True,expand=False)
        dst.add_outline_item(' · '.join(q['title']for q,_,_ in pg)+('  /  右'if i in [12,14]else('  /  左'if i in [11,13]else'')),i)
        page.compress_content_streams()
    dst.add_metadata({'/Title':'十二号站 · 现场纸物 / A3','/Author':'free0mind · ST12'})
    dst.write(DIR/'现场纸物_A3.pdf')
def index():
    savej(DIR/'印件.json',records)
    csvfile(DIR/'印件.csv',('编号','印件','对应模型','宽 mm','高 mm','内容与位置','单张 PDF'),([r[k] for k in ('id','title','prop','w','h','detail','file')]for r in records))
    (DIR/'读我.md').write_text('''# 现场纸物

本册为《十二号站》设计的虚构道具。人物、文书、机构、片上事件都为创作，日期以剧内时间为准。人物使用俄语姓名，演出按台本说中文，信息靠动作、放大的照片和录音重复呈现，现场不要求玩家读字。

- 合版按 A3 纵向、实际大小、单面印。每页外侧有 100 mm 校验线。先量线，再裁纸。P11 合版为 90%，单页保留原尺寸。
- 合版第 7 页一共四张，含两张相同的 1983 年合影。P12 工作照供排练比照，不另加进主线。第 12 至 15 页为两块长牌，每块两张，沿红色对位线对合，中间重叠 20 mm。
- 把 P01 压在 P02 上面。P03、P04 和 P05 是三份不同年份、不同用途的纸。过手的退件跟 Y12 走，陈列的那一份留在 A15。P06 靠值班台。按盒内托大小折纸，试排时检查举起照片后最末排能否看全头顶。
- 单张为纸面定妆稿。照片与横牌保留外框边，贴签留空供现场试贴。P16–P18 是替换张贴稿，使用时从原栏内撤下等面积旧纸。勿用画面作为真实指示或遮挡现场导视。
- 俄文采用创作译稿，正式制版前请由当地母语校对审字。纸面脚注中 РЕКВИЗИТ、МАКЕТ 和 БУТАФОРИЯ 均为道具标记。

| 编号 | 印件 | 模型 | 纸幅 | 中文读法与摆法 |
|---|---|---|---|---|
'''+''.join(f"| {r['id']} | [{r['title']}]({r['file']}) | {r['prop']} | {r['w']} × {r['h']} | {r['detail']} |\n"for r in records),encoding='utf-8')
if __name__=='__main__':
    for entry in catalogue():
        render(entry)
    index()
    sheets()
