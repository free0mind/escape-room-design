
"""Live-archive unit. Four stage sets, old physical negatives, all movement
with 3D optics and articulated props. These sets do not extend the floor plan."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import handkit as hk
from filmindex import *
from atelier import *
import still_life as st,people as pe, furniture as fu,machines as ma,rigging as rg
from rigging import el,at
import measure,publish as library,shutil
CAMSET={}
P=D['04']
s.name='ST12 / 记忆与物证'
up=(-pi/2,0,0);FULL=tuple(V((0,0,0)))
WARM=(1.,.728,.471);COLD=(.39,.738,.886);BLOOD=(1,.087,.033)
def palettes():
    for k,c,m,r,t,sc,d in [
        ('primer','e3dfcf',.29,.56,'metal',1.12,.00041),('busstripe','b34327',.52,.39,'can',1.44,.00052),('lampgrey','253232',.46,.41,'metal',.61,.00013),
        ('pane','263f45',.43,.093,'can',3.1,.00023),('ochsand','bb8957',0,.85,'coarse',2.76,.011),('fern','82683f',0,.81,'cotton',.31,.0012),
        ('ironwall','384f49',.13,.65,'metal',1.73,.00051),('oilwood','58392c',.04,.459,'pine',.9,.00046),('topwood','885942',.11,.451,'pine',1.61,.00091),
        ('licorice','232322',.31,.39,'leather',.11,.00021),('flock','d3b89d',0,.83,'cotton',.261,.00034),('quilt','544136',0,.76,'cotton',.263,.00041),
        ('dullrose','aa573e',0,.81,'cotton',.23,.0004),('lawn','a69367',0,.7,'cotton',.354,.00038),('silt','76624f',0,.76,'cloth',.41,.00216),
        ('whitewash','e5dace',0,.74,'paper',2.11,.0018),('ub','879587',0,.57,'metal',2.7,.0012),('beech','b09a6d',.06,.31,'board',.428,.00061),
        ('sill','7c8467',.4,.61,'rust',.69,.00036),('west','434a50',.33,.5,'metal',1.09,.00064),
        ('soaked','806a52',.15,.142,'leather',.086,.00061),('tarnish','949367',.53,.39,'rust',.26,.00018)]:
        mat(k,c,m,r,t,sc,d)
    mat('skinwork','e4aa86',rough=.51,pat='paper',scale=.118,height=.00011)
    for k,c,em in [('glow','ffeba8',3.8),('sunsky','ebc085',1.32),('glassroom','efefdc',3.92),('glassbehind','2b606b',.52),('dusty','edb370',.41)]:
        mat(k,c,rough=.48,em=em)
    for k in ['P01','P02','P03','P04','P06','P15','P19','P20']:
        mat(k,pat=D['06']/('凭证/底图/'+k+'.jpg'),rough=.69)
    mat('toolprint','efd8a8',rough=.65,pat='paper',scale=.246,height=.0004)
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.199,.203,.221,1);bg.inputs[1].default_value=.125
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.use_persistent_data=True;s.cycles.samples=14;s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.render.resolution_x=1440;s.render.resolution_y=1080;s.frame_start=1;s.frame_end=last
    s.render.fps=24;s.render.filepath='//renders/negative_'
    b.context.preferences.filepaths.save_version=0
def xloc(x,p):return V((x,0,0))+V(p)
def mk(n,title,x,p=(0,0,0),yaw=0):
    # set grouping and matching film key
    codes={0:'BUS OUT',40:'CAL TAG WET TIN SPL',80:'BED MAT LET SHT',120:'REC',160:'VNT EAR',200:'HLD RIM END CRL PAL'}
    g=geo('Z%02d'%n,title,xloc(x,p),yaw,'O','旧卷片场','用于场内影像，摄影专景不计入 150 平面。')
    ASSETS[g.root['asset']].update(file='片场道具/'+g.root['asset']+'_'+title+'.blend',shots=codes[x].split())
    return g
def slide(g,t,p,r=None):return Geo(child(g.root,t,p,r or(0,0,0)))
def handle(g,x,y,z,w,ht=.26,cl='steel',r=.019):
    g.line([(x-w/2,y,z),(x-w/2,y-.045,z),(x-w*.427,y-.082,z),(x+w*.427,y-.082,z),(x+w/2,y-.045,z),(x+w/2,y,z)],r,cl,10,3)
def letters(g,words,p,h,col,ang=0,slender=.562):
    # Cut stencil text from outline curves, no font dependency on export.
    da=b.data.curves.new('type','FONT');da.body=words;da.size=h*1.38;da.extrude=.00066;da.align_x='CENTER';da.align_y='CENTER'
    f='/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
    if not b.data.fonts.get('ST12plate'):
        ft=b.data.fonts.load(f,check_existing=True);ft.name='ST12plate'
    else:ft=b.data.fonts['ST12plate']
    da.font=ft
    ob=simple('TMP','type',g.root.users_collection[0],da,p,g.root)
    ob.rotation_euler=(pi/2,0,rad(ang))
    b.context.view_layer.update()
    mesh=b.data.meshes.new_from_object(ob.evaluated_get(b.context.evaluated_depsgraph_get()))
    ix=g.add(ob.matrix_local@v.co for v in mesh.vertices)
    for face in mesh.polygons:g.face(tuple(face.vertices),col,base=ix)
    b.data.objects.remove(ob,do_unlink=True);b.data.curves.remove(da);b.data.meshes.remove(mesh)
def bushing(g,p,R,m='steel'):
    x,y,z=p
    g.stem(p,R,.027,m,16,1,.002);g.stem((x,y-.017,z),R*.61,.016,'nut',6,1,.002)
def rollbus():
    g=mk(1,'地质实习车',0,(0,3.6,0),-17)
    # Raised sill. Broad windscreen points left, pass door faces the lens.
    g.box((0,0,1.9),(8.439,2.388,2.196),'primer',.245,k=6)
    g.box((0,0,2.944),(7.982,2.223,.255),'primer',.108,k=4)
    for k in range(18):g.box((-3.63+.427*k,0,3.064),(.055,1.85,.041),'ivory',.014)
    for a in (-2.63,-.02,2.38):
        g.box((a,0,3.08),(.829,.937,.142),'primer',.043)
        g.box((a,0,3.157),(.711,.874,.041),'steel',.009)
    for sign in (-1,1):
        y=1.19*sign
        for ht,d,mt in [(.89,.151,'busstripe'),(1.169,.038,'lampgrey'),(1.402,.32,'busstripe'),(1.591,.044,'steel'),(2.769,.037,'busstripe')]:
            g.box((0,y,ht),(8.216,.055,d),mt,.009)
        for j in range(9):
            x1=-3.563+.878*j
            door=sign<0 and j in(1,7)
            if door:
                g.box((x1,y+sign*.045,1.576),(.845,.081,2.198),'lampgrey',.018)
                for side in (-1,1):
                    ux=x1+.21*side
                    g.box((ux,y+sign*.085,1.602),(.384,.054,2.134),'primer',.017)
                    for mid,h in [(1.184,.714),(2.093,.865)]:
                        g.box((ux,y+sign*.104,mid),(.298,.056,h),'black',.021)
                        g.box((ux,y+sign*.117,mid),(.258,.053,h-.052),'pane',.022)
                g.box((x1,y+sign*.082,.461),(.981,.244,.093),'darkmt',.024)
                continue
            for ofs,bw,h,mt in [(0,.859,1.052,'lampgrey'),(.019,.817,1.006,'steel'),(.029,.781,.974,'pane')]:
                g.box((x1,y+sign*ofs,2.132),(bw,.066,h),mt,.032,k=3)
            g.box((x1,y+sign*.064,2.393),(.781,.022,.046),'steel',.008)
            g.box((x1+.102,y+sign*.064,2.508),(.036,.019,.208),'lampgrey',.007)
            for ix in range(4):g.stem((x1-.31+.161*ix,y+sign*.036,1.221),.0092,.01,'steel',8,1)
        for f in (-3.39,3.289):
            g.box((f,sign*1.227,.84),(1.238,.048,.343),'primer',.054)
        for x1 in (-2.041,2.034):
            g.box((x1,sign*1.183,.801),(1.276,.168,.7),'black',.079)
            g.box((x1+(.57 if x1>0 else-.57),sign*1.117,.424),(.071,.186,.527),'black')
            hub=V((x1,sign*1.14,.523))
            g.tor(hub,.408,.119,'black',(0,1,0),42,12)
            g.stem(hub,.353,.225,'iron',38,1,.043)
            g.stem((x1,sign*1.257,.523),.305,.043,'primer',37,1,.014)
            g.tor((x1,sign*1.282,.523),.256,.03,'ivory',(0,1,0),32,7)
            g.stem((x1,sign*1.288,.523),.151,.096,'steel',18,1,.027)
            for j in range(8):
                a=tau*j/8
                g.stem((x1+.19*cos(a),sign*1.296,.523+.19*sin(a)),.023,.026,'nut',6,1)
                g.stem((x1+.266*cos(a+.16),sign*1.286,.523+.266*sin(a+.16)),.031,.023,'lampgrey',10,1)
            for j in range(35):
                a=tau*j/35
                g.box((x1+.516*cos(a),sign*1.14,.523+.516*sin(a)),(.022,.147,.048),'black',.007,(.15,-a,.03))
            g.line([(x1+.593*cos(a),sign*1.27,.504+.591*sin(a))for a in [i*pi/24 for i in range(25)]],.033,'steel')
        # indicator stalks
        g.line([(-3.824,y,2.674),(-3.871,sign*1.534,2.609),(-3.896,sign*1.567,2.271)],.029,'steel')
        g.box((-3.918,sign*1.598,2.216),(.084,.191,.267),'lampgrey',.041)
        for side in (-1,1):
            x1=4.19*side
            g.box((x1,sign*.521,2.117),(.116,1.008,1.086),'lampgrey',.05,k=3)
            g.box((x1+side*.024,sign*.521,2.117),(.103,.945,1.016),'pane',.048,k=3)
        g.line([(-4.31,.21*sign,1.601),(-4.309,.684*sign,2.22)],.015,'steel')
        g.line([(-4.32,.457*sign,1.964),(-4.32,.894*sign,2.492)],.012,'lampgrey')
        g.stem((-4.226,sign*.833,1.159),.152,.152,'steel',23,0,.04)
        g.stem((-4.309,sign*.833,1.159),.127,.042,'glow',21,0,.018)
        g.stem((-4.263,sign*.827,1.414),.057,.062,'orange',16,0,.008)
        g.stem((4.239,sign*.957,.881),.088,.05,'ribbon',16,0,.011)
    g.box((-4.267,0,1.182),(.064,1.194,.601),'lampgrey',.022)
    for i in range(11):g.box((-4.314,0,.942+i*.048),(.041,1.145,.019),'steel',.004)
    for side in (-1,1):
        g.box((side*4.221,0,.66),(.193,2.431,.227),'steel',.036)
        g.box((side*4.24,0,.668),(.194,2.448,.055),'lampgrey',.016)
    g.box((0,-1.236,1.393),(2.34,.044,.296),'toolprint',.012)
    letters(g,'ПОЛЕВАЯ   ПРАКТИКА',(0,-1.262,1.393),.169,'ink')
    g.box((-3.671,-1.243,1.401),(.349,.041,.29),'toolprint',.016)
    letters(g,'07',(-3.671,-1.268,1.414),.177,'ink')
    g.box((0,.002,.638),(7.36,1.936,.529),'lampgrey',.092)
    g.end()
def road():
    g=mk(2,'干涸公路',0,(0,4,0))
    r=random.Random(361)
    # terrain with two tyre ruts and transverse dunes
    for ix in range(55):
        for j in range(42):
            def v(i,k):
                x=(i-28)*.944;y=(k-17)*.878
                z=.08*(sin(.5*x+.91*y)+.44*cos(1.8*x+1.1*y)+.167*sin(4.3*x-2.37*y))
                return (x,y,-.037+z*min(1,max(0,(abs(y+.238*x)-1)*.31)))
            g.quad([v(ix,j),v(ix+1,j),v(ix+1,j+1),v(ix,j+1)],'ochsand',sm=True)
    for i in range(87):
        x=r.uniform(-15,15);y=r.uniform(-9,11)
        if abs(y+.26*x)<3 or y< -7:continue
        for j in range(r.randint(5,14)):
            a=r.uniform(-1,1)*pi;d=r.uniform(.11,.57)
            x2=x+cos(a)*.11;y2=y+sin(a)*.11
            g.line([(x2,y2,-.1),(x2-.23*d,y2+.016,.38*d),(x2+cos(a)*d-.305,y2+sin(a)*.2,.77*d)],[.011,.016,.003],'fern',5)
    for j in range(6):
        x=-17+7.29*j;y=8.86-.238*x
        g.cyl((x,y,-.11),(x-.07,y+.11,6.34),.14,'topwood',11,.083)
        g.box((x-.081,y+.11,5.86),(.123,2.38,.105),'oilwood',.012)
        for z in (-.88,0,.88):
            g.lathe((x-.07,y+.11+z,5.863),[(.04,.03),(.045,.13),(.092,.13),(.064,.157),(.056,.195),(.083,.199),(.054,.227)],'ironwall',11)
            if j==5:continue
            g.line([(x-.07+7.29*k/13,y+.11+z-.238*7.29*k/13,6.097-.417*sin(pi*k/13))for k in range(14)],.011,'black',6)
    # A true 3D skyline with salt pans to the north.
    for k in range(27):
        x=-26+2.1*k;h=1.7+1.05*sin(1.051*k)+.673*sin(2.264*k)
        g.ell((x,20.12+.871*sin(k),-.77),(5.012,3.294,1+h),'sand',14,7)
    g.box((0,22.93,9.28),(53,.124,25),'sunsky')
    g.box((0,1.21,20.31),(51,44,.153),'sunsky')
    for sign in [-1,1]:
        g.box((sign*24.976,1.08,9.51),(.19,44,25),'sunsky')
        for j in range(14):
            g.ell((sign*23,-8.33+j*2.94,-1),(5.32,4.6,2.19+.77*sin(j)),'sand',12,6)
    g.end()
def blind():
    g=mk(3,'风沙站窗',0,(-1.5,-5.53,0))
    for i in range(2):
        q=i*2-1
        g.box((q*2.161,0,1.263),(1.879,.341,3.847),'ochre')
        g.box((q*1.213,0,1.601),(.131,.236,2.04),'pine',.018)
        g.box((0,0,1.622+q*1.48),(3.08,.341,1.1),'plaster')
        g.box((0,-.09,1.631+q*.9),(2.58,.226,.144),'oilwood',.011)
    g.box((0,-.172,.71),(2.684,.354,.093),'pine',.012)
    g.box((-.47,0,1.616),(.044,.109,1.719),'metallic'if 'metallic'in MATS else 'iron',.005)
    g.box((.735,0,1.616),(.046,.108,1.706),'iron',.005)
    g.box((0,-.092,2.21),(2.319,.077,.041),'iron',.004)
    c=slide(g,'风沙板',(.01,.149,2.56))
    c.box((0,.077,-.921),(2.427,.075,1.756),'darkmt',.009)
    for j in range(9):
        c.box((0,.013,-.101-.199*j),(2.389,.061,.193),'pine',.009)
        for y in (-.961,.961):
            c.stem((y,-.02,-.084-.199*j),.017,.048,'iron',10,1)
    c.end();g.end()
def lum(name,x,seq):
    for k,(p,a,w,c,d)in enumerate(seq):
        light(name+str(k),xloc(x,p),xloc(x,a),w,c,d,groupname='场灯 / '+name)
def sunshade():
    rollbus();road();blind()
    lum('逆风',0,[((-4,7.22,10.6),(0,3.42,1.3),5736,(1,.69,.41),7.9),((-2,-3,6.32),(0,3.15,1),1711,(.92,.65,.4),6.21)])

def oldsite():
    x=40
    g=mk(4,'观察室旧址',x)
    g.box((0,0,-.125),(11,9,.24),'slab',.016)
    g.box((0,1.858,1.802),(11,.25,3.74),'whitewash')
    g.box((0,1.71,.714),(11,.058,1.45),'ub')
    for axis in [-1,1]:
        g.box((axis*4.42,0,1.79),(.182,4,3.64),'whitewash')
    for j in range(2):g.box((0,1.655,.05+.054*j),(11,.056,.061),'west',.009)
    g.box((-2.631,1.627,1.151),(1.325,.14,2.322),'lampgrey',.016)
    g.box((-2.631,1.536,1.125),(1.228,.09,2.238),'ironwall',.013)
    handle(g,-2.23,1.448,1.01,.143,r=.014)
    g.line([(-4.28,1.573,2.891),(3.051,1.573,2.891),(3.196,1.573,2.738),(3.196,1.573,.15)],.024,'graphite',12)
    for j in range(14):
        z=1.23+.26*sin(j)
        g.box((.65,1.644,.381+j*.18),(.024,.044,.015),'brass')
    for j in range(4):
        g.line([(-2.4,1.594,2.88+j*.011),(-2.07+.5*j,1.523,2.595+.025*j),(1.22,1.607,2.918)],.006,'lampgrey',6,12)
    for u in (-1,1):g.box((u*.64,0,.00021),(.023,1.82,.00081),'primer')
    g.box((0,-.819,.00021),(1.37,.026,.00081),'primer')
    g.end()
    g=mk(5,'旧卷量尺椅',x,(-.21,-.02,0))
    g.lathe((0,0,.001),[(.282,0),(.334,.026),(.336,.051),(.331,.064),(.279,.082),(.238,.096),(.187,.133),(.153,.185),(.143,.231),(.125,.235)],'iron',51)
    g.tor((0,0,.051),.334,.005,'tarnish',(0,0,1),41,8)
    g.stem((0,0,.337),.078,.226,'steel',32,2,.011)
    g.stem((0,0,.432),.109,.093,'darkmt',32,2,.011)
    for h in [.244,.286,.327,.339,.403,.454]:g.tor((0,0,h),.083,.008,'steel',n=28)
    g.box((0,-.046,.49),(.632,.54,.069),'topwood',.016)
    g.box((0,-.067,.547),(.569,.49,.079),'boot',.029,k=4)
    for j in (-1,1):
        g.box((j*.273,.185,.908),(.056,.076,.904),'oilwood',.008,(-.057,0,0))
        g.beam((j*.273,.161,.443),(j*.32,-.16,.726),.048,.044,'oilwood',.008)
        g.box((j*.32,-.008,.712),(.078,.442,.047),'licorice',.018)
        for z in [.67,.842,1.032,1.256]:bushing(g,(j*.273,.143,z),.012,'bronz')
    g.box((0,.209,.981),(.548,.073,.709),'topwood',.016,(-.057,0,0))
    g.box((0,.165,1.006),(.506,.089,.606),'boot',.036,(-.057,0,0),k=4)
    for j in (-1,1):
        for i in range(13):
            g.ell((j*.223,.104+.0032*i,.758+i*.041),.0066,'tarnish',9,5)
    g.box((.226,.311,1.598),(.171,.053,2.113),'primer',.003)
    for i in range(104):
        z=.573+.01983*i
        w=.068 if not i%5 else .115
        g.box((.151+w*.5,.282,z),(w,.008,.006 if i%5==0 else .003),'lampgrey')
        if i%5==0:letters(g,str(55+i),(.281,.273,z),.017,'lampgrey')
    g.box((.135,.201,1.435),(.386,.289,.078),'darkmt',.027)
    g.box((.127,.009,1.435),(.404,.163,.145),'boot',.043,k=4)
    handle(g,.058,-.217,.385,.106,cl='steel',r=.01)

    g.end()
    # hand suspended in a false sleeve, wet highlights, three falling beads
    g=mk(6,'垂落的湿袖',x,(.03,-.438,1.744),14)
    pe.loft(g,[(.020,.049,.04),(.036,.063,.054),(.055,.067,.064),(.101,.056,.049),(.169,.076,.061),(.261,.058,.05),(.33,.069,.065),(.62,.093,.076),(.72,.10,.076)],'ub',30,.115)
    pe.hand(g,lambda *a:None,1,'.L',V((0,0,.054)),'L','soaked')
    for j in range(8):
        z=.022+.0043*j;g.tor((0,0,z),.065+.0038*cos(j),.0032,'pall',(0,.061,1),n=31,k=7)
    for i in range(7):
        x1=.045*sin(i*1.717)
        g.line([(x1,-.055,.065),(x1-.002,-.057,.011),(x1+.003,-.034,-.031-.018*sin(i))],[.004,.003,.002],'soaked',8,3)
    for j,x1 in enumerate((-.022,.009,.046)):
        z=slide(g,'昨夜的水'+str(j),(x1,-.003,-.215))
        z.ell((0,0,0),(.0039,.0042,.011),'drop',13,8)
        z.end()
    g.end()
    g=mk(7,'登记牌',x,(-.507,-.18,.876))
    g.box((0,0,0),(.518,.018,.177),'iron',.007)
    g.box((0,-.011,0),(.506,.006,.162),'toolprint',.002)
    letters(g,'К.   ВОЛКОВ',(0,-.015,.008),.053,'ink')
    q=slide(g,'登记号',(-.014,-.038,.02))
    q.box((0,0,0),(.536,.024,.186),'lampgrey',.005)
    q.box((0,-.013,0),(.508,.005,.161),'ink',.001)
    letters(q,'043-Б',(0,-.017,-.006),.101,'ivory')
    for side in (-1,1):
        q.stem((side*.249,-.018,0),.0083,.008,'silver',13,1)
        g.box((side*.242,.016,.007),(.054,.011,.128),'topwood',.005)
    q.end();g.end()
    g=mk(8,'检片轮',x,(2.394,.61,.772),-22)
    g.box((0,.053,.108),(.606,.196,.302),'ironwall',.021)
    g.box((0,-.04,.15),(.546,.038,.131),'lampgrey',.009)
    for j in range(5):g.box((-.157+.082*j,-.084,.124),(.056,.058,.093),'time'if j%3==0 else 'ivory',.007)
    for k in (-1,1):
        g.beam((k*.075,.05,.19),(k*.219,.048,.427),.073,.046,'graphite',.007)
        z=slide(g,'检片转轮'+str(k),(k*.219,-.044,.437))
        fu.reels(z,(0,0,0),.173,.052);z.end()
    g.line([(-.209,-.072,.302),(-.061,-.076,.309),(.038,-.076,.304),(.218,-.056,.301)],.0041,'boot')
    g.stem((0,-.08,.284),.036,.102,'darkmt',16,1)
    g.stem((0,-.137,.284),.019,.031,'ivory',12,1)
    g.box((0,.015,-.095),(.877,.538,.116),'pine',.016)
    for v in(-1,1):
        for j in(-1,1):g.box((.386*v,.184*j,-.45),(.074,.097,.628),'oilwood',.006)
    g.end()
    lum('观察',x,[((-2.425,-2.032,3.272),(0,0,.92),122,(1,.886,.715),1.62),
          ((1.75,-1.47,2.31),(-.243,.182,1.83),34,(.64,.74,.88),1.148),
          ((.806,.854,3.023),(-.10,-.24,1.52),153,(1,.86,.78),.923),
          ((3.224,.934,1.685),(2.36,.53,1.2),44,(1,.52,.32),.464)])
    return x
def covers(g,basez,w,d,c,m,fold,kind='quilt'):
    # heavy fabric curves around corners of the mattress
    def sample(i,j):
        x=i/39-.5;y=j/33-.5
        dx=max(0,abs(x)-.39)
        q=(w*max(-.409,min(.409,x))*(1+.014*sin(21*y+.3)*min(1,dx*75)),
              d*y,basez-.082*(.413-(abs(x)))**2-m*dx**1.38+.01*cos(21*x+7*y)*cos(17*y-13*x)+.006*sin(43*x+3*sin(y*11))+.006*sin(12.3*y))
        return V(q)+V(c)
    for j in range(33):
        for i in range(39):
            q=[sample(i+a,j+b0)for a,b0 in ((0,0),(1,0),(1,1),(0,1))]
            g.quad(q,kind,[(u/39,v/33)for u,v in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]],sm=True)
    for a in [0,39]:
        for j in range(62):
            p=sample(a,j*33/62)
            g.line([p,p+V((.004,0,-.024*fold))],.00128,'wrap',5)
    for c0 in [3,35]:
        g.line([sample(c0,j)+V((0,0,.0035))for j in range(34)],.004,'flock',6,2)
    for i in range(8):
        for j in range(8):
            y=j*4+1.83;u=i*4.34+4.11
            p=sample(u,y)+V((0,0,.005))
            g.ell(p,(.013,.013,.0068),'lawn',7,4)
            for a in range(5):
                t=tau*a/5
                g.ell(p+V((.019*cos(t),.02*sin(t),0)),(.012,.011,.005),'dullrose'if i%2==0 else 'flock',6,4)
def ironsmall(g):
    g.box((0,0,.379),(.699,1.539,.094),'lawn',.04,k=4)
    g.box((0,0,.304),(.698,1.543,.063),'oilwood',.013)
    for j in [-1,1]:
        y=.754*j
        for side in [-1,1]:
            g.stem((side*.331,y,.196),.018,.384,'tarnish',14)
            g.stem((side*.331,y,.024),.024,.047,'iron',14)
        if j>0:
            g.line([(-.331,y,.33),(-.33,y,.838),(-.293,y,.87),(.274,y,.87),(.33,y,.813),(.331,y,.33)],.017,'tarnish',12,4)
            g.beam((-.331,y,.656),(.331,y,.656),.023,.019,'tarnish',.004)
            for i in range(6):
                g.stem((-.266+i*.106,y,.488),.008,.339,'tarnish',10)
                g.stem((-.266+i*.106,y,.655),.014,.041,'bronz',10)
    g.box((.031,.455,.467),(.569,.363,.114),'flock',.05,(.076,.028,.101),k=5)
    for i in(-1,1):
        g.line([(.306*i,.286,.475),(.33*i,.423,.483),(.309*i,.613,.51)],.005,'bone',6,4)
    covers(g,.46,.901,1.236,(0,-.136,0),3.54,1.87)
def quietroom():
    x=80
    g=mk(9,'镇上第一间房',x)
    for i in range(33):
        g.box((0,-2.944+i*.191,-.033),(6.8,.19,.061),'topwood' if i%3 else 'oilwood',.0018,seed=i*.485)
        for j in range(5):
            g.stem((-2.1+j*1.061,-2.93+.191*i,-.0027),.003,.001,'nut',7)
    g.box((0,2.861,1.498),(6.6,.144,3.04),'whitewash')
    g.box((0,2.746,.062),(6.58,.061,.118),'pine',.006)
    g.box((-2.327,0,.33),(.187,5.701,.765),'plaster')
    g.box((-2.327,0,2.78),(.187,5.7,.604),'plaster')
    for j in (-1,1):g.box((-2.327,j*1.783,1.675),(.184,2.21,1.93),'plaster')
    for i in range(2):
        j=i*2-1
        g.box((-2.297,j*.709,1.588),(.207,.114,1.84),'ivory',.021)
        g.box((-2.226,0,1.585+j*.869),(.161,1.493,.113),'ivory',.009)
        g.box((-2.184,0,1.585+j*.846),(.212,1.649,.071),'topwood',.008)
    g.box((-2.408,0,1.612),(.046,1.396,1.707),'glassroom')
    g.box((-2.169,0,1.672),(.122,.056,1.776),'primer',.006)
    g.box((-2.167,0,1.987),(.13,1.411,.057),'primer',.004)
    g.box((2.184,.125,1.215),(1.11,.165,2.51),'whitewash')
    g.box((1.602,.04,1.118),(.134,.212,2.254),'pine',.009)
    g.box((1.59,.018,2.299),(2.201,.206,.208),'pine',.009)
    g.box((2.916,-.084,1.508),(.138,5.726,3.118),'whitewash')
    g.box((.265,2.711,1.761),(1.27,.053,.812),'quilt',.014)
    for j in range(3):g.box((.261,2.683,1.76),(1.26-.18*j,.008,.798-.127*j),None or 'dullrose'if j!=1 else'lawn',.0012)
    for j in range(47):
        g.line([(-.302+j*.024,2.71,1.366),(-.302+j*.024,2.692,1.289+.016*sin(j))],.004,'lawn',5)
    for j in range(9):
        a=tau*j/9
        g.ell((.261+.161*cos(a),2.662,1.76+.145*sin(a)),(.151,.012,.061),'lawn',10,5,R=(0,-a,0))
    g.ell((.27,2.651,1.766),(.113,.01,.112),'quilt')
    g.end()
    # small heater at the window
    r=mk(10,'窗台暖气与花盆',x,(-2.024,0,0),90)
    for j in range(11):
        r.box((-.433+.088*j,.006,.331),(.066,.186,.516),'sill',.029,k=3)
    for z in [.12,.536]:r.stem((0,0,z),.042,1.336,'ironwall',15,0)
    r.lathe((.138,.143,.776),[(.081,0),(.12,.151),(.134,.155),(.132,.178)],'oxide',28)
    for i in range(16):
        a=tau*i/16
        q=(.144+.124*cos(a),.143+.108*sin(a),1.116+.091*cos(6*a))
        r.line([(.144,.143,.92),q],.0048,'fern',6)
        r.ell(q,(.047,.028,.063),'green',6,6,(.7*sin(a),.7*cos(a),a))
    r.end()
    g=mk(11,'并排的小铁床',x,(-.171,1.887,0))
    for j in range(2):
        q=slide(g,'铁床'+str(j),((j-.5)*.854,.026*j,0),(0,0,.011 if j else-.012))
        ironsmall(q);q.end()
    g.end()

    g=mk(12,'拆开的父亲床架',x,(-.611,-.98,0),-11)
    g.box((-.657,.166,.037),(1.55,.094,.074),'oilwood',.006)
    for j in range(6):
        g.box((-.257-.186*j,-.253,.049),(.062,.745,.075),'topwood',.004)
        g.stem((-.257-.186*j,.066,.083),.008,.013,'steel',11)
    g.box((-.657,-.634,.044),(1.55,.094,.079),'oilwood',.005)
    c=slide(g,'抽出的床脚',(.144,.015,0))
    c.box((.042,-.239,.05),(.091,.891,.089),'topwood',.007)
    # slot and tongue and two holes cut into the exterior endcap
    for y in [.034,.194]:
        c.box((.058,y,.1),(.054,.073,.011),'bronz',.004)
        for j in [-1,1]:c.stem((.052,y+.018*j,.108),.01,.011,'ink',13)
    c.box((.05,-.433,.062),(.077,.121,.111),'oilwood',.014)
    c.box((.047,-.671,.205),(.073,.064,.346),'topwood',.005)
    c.stem((.047,-.671,.4),.041,.052,'topwood',16)
    d=slide(c,'左手掌',(.046,-.005,.129))
    d.ell((.017,.016,.03),(.049,.076,.023),'skinwork',30,15,R=(.19,-.04,0))
    pe.tailor(d,(.023,.039,.041),(.163,.33,.433),[(0,.036,.026),(.24,.051,.041),(.4,.06,.042),(.86,.061,.059),(1,.063)],'skinwork',.023,24)
    pe.tailor(d,(.126,.239,.31),(.245,.612,.787),[(0,.068,.063),(.13,.077),(.26,.071),(.29,.075),(.6,.083),(1,.065)],'quilt',.071,24)
    for j in range(5):d.tor((.124+.006*j,.238+.009*j,.324+.011*j),.074,.0049,'lawn',(.312,.609,.829),25,6)
    for j in range(4):
        x1=-.032+j*.019;v=.022*sin(j*.85);y=-.064+v
        d.line([(x1,-.007,.032),(x1-.014,y,.017),(x1-.016,y-.019,-.015),(x1-.008,y-.014,-.052-(.009 if j==2 else 0))],[.014,.0118,.0101,.0078],'skinwork',13,4)
        d.ell((x1-.008,y-.014,-.052),(.008,.008,.01),'man')
        d.ell((x1-.008,y-.021,-.049),(.0068,.0028,.0098),'blush')
    d.line([(.04,.035,.028),(.057,.007,.002),(.052,-.013,-.031),(.048,-.023,-.044)],[.019,.015,.012,.01],'skinwork',15,4)
    d.end();c.end()
    # second hand and small hand driver
    c=slide(g,'螺丝刀柄',(-.083,.164,.078))
    c.stem((0,0,.082),.00489,.163,'steel',15)
    c.lathe((0,0,.227),[(.022,-.067),(.023,-.057),(.018,-.047),(.022,.034),(.019,.051),(.015,.054)],'rubyglass',16)
    for i in range(13):
        a=tau*i/13
        c.stem((.019*cos(a),.019*sin(a),.235),.0027,.074,'ruby',7)
    c.stem((0,0,.15),.016,.029,'nickel',16)
    c.ell((-.036,.023,.249),(.029,.061,.071),'skinwork',23,16,R=(.29,0,.5))
    pe.tailor(c,(-.029,.048,.276),(-.174,.089,.639),[(0,.038,.03),(.21,.041),(.43,.062),(.67,.065),(1,.054)],'skinwork',.031,25)
    pe.tailor(c,(-.142,.08,.544),(-.24,.322,.77),[(0,.071,.062),(.04,.075),(.15,.072),(.31,.081),(.33,.078),(.74,.092),(1,.08)],'quilt',.056,19)
    for j in range(4):
        z=.268-.021*j
        c.line([(-.043,-.003,z),(-.03,-.031,z-.004),(.011,-.038,z-.008),(.028,-.012,z-.009),(.026,.007,z-.01)],[.014,.0116,.011,.01,.009],'skinwork',12,4)
        c.ell((.026,.007,z-.01),.009,'skinwork',10,7)
        if j==2:
            c.tor((-.014,-.035,z-.008),.0118,.00248,'brass',(1,0,0),19,8)
            c.box((-.011,-.047,z-.005),(.016,.0059,.015),'brass',.002)
            c.box((-.011,-.051,z-.005),(.012,.003,.011),'jade',.001)
    c.line([(-.051,.051,.254),(-.025,.041,.247),(.009,.034,.23),(.023,.017,.219)],.016,'skinwork',14,4)
    c.end()
    for j in range(5):
        a=.53+j*1.7;x1=.341+.127*sin(j*3.48);y=.322+.143*cos(j*.43)
        g.cyl((x1,y,.005),(x1+.056*sin(a),y+.056*cos(a),.004),.004,'tin',10)
        g.cyl((x1,y,.005),(x1+.004*sin(a),y+.004*cos(a),.004),.009,'tarnish',11)
    g.end()
    g=mk(13,'地铺与卷被',x,(.692,-.096,0),-17)
    g.box((0,0,.062),(.826,1.409,.127),'flock',.056,k=5)
    for i in range(14):
        g.box((-.369+.055*i,0,.126),(.00294,1.321,.001),'dullrose')
        for j in (-1,1):
            g.line([(-.369+.055*i,j*.65,.126),(-.369+.055*i,j*.699,.113),(-.369+.055*i,j*.706,.072),(-.369+.055*i,j*.696,.016)],.00147,'dullrose',7,4)
    g.box((-.017,.481,.179),(.619,.32,.119),'bone',.051,(-.072,-.049,-.017),k=4)
    # traditional rolled cover with separate scroll seams
    g.stem((-.033,.219,.274),.143,.679,'lawn',36,0,.047)
    for i in range(7):
        a=(i-3)*.083-.033
        g.tor((a,.219,.274),.144,.0076,'quilt',(1,0,0),28,8)
        for j in range(9):
            t=tau*j/9
            g.ell((a+.041,.219+.142*cos(t),.274+.142*sin(t)),(.017,.006,.017),'dullrose',8,5,(t,0,0))
    for j in [-1,1]:
        g.line([(-.033+j*.341,.219+(.13-.00171*i)*cos(i*.244),.274+(.13-.00171*i)*sin(i*.244))for i in range(67)],.009,'flock',8)
    g.end()
    g=mk(14,'两双小皮鞋',x,(-.209,-.081,.003),-9)
    for i in range(4):
        d=i>1;c=slide(g,'系带鞋'+str(i),((i-1.5)*.148+.019*d,.098*cos(i*2.457),0),(0,0,-.212+.127*i))
        scale=.86 if d else 1.;c.root.scale=(scale,scale,scale)
        mt='boot'if d else'licorice'
        c.ell((0,-.037,.012),(.052,.123,.015),'black',26,7)
        c.ell((0,-.063,.037),(.051,.094,.032),mt,26,13)
        pe.loft(c,[(.021,.043,.081,.013),(.049,.049,.076,.005),(.085,.043,.061,.012),(.12,.045,.051,.027)],mt,28,.012)
        c.ell((0,.025,.121),(.041,.049,.009),'ink',23,7)
        c.ell((0,.025,.123),(.033,.041,.008),'pitch',23,7)
        for j in [-1,1]:
            c.line([(.036*j,.011,.102),(.033*j,-.046,.087),(.021*j,-.073,.057)],.008,mt,7,2)
            for b0 in range(4):
                a=(j*.026,.003-.023*b0,.104-.011*b0)
                c.ell(a,.0058,'bronz',8,5)
                c.line([a,(j*.005,-.016-.021*b0,.114-.012*b0),(-j*.026,-.017-.02*b0,.097-.011*b0)],.0026,'lawn',6,3)
        for j in range(17):
            t=pi*j/16;c.ell((.051*cos(t),-.047-.104*sin(t),.031),.0017,'bone',6,4)
        c.end()
    g.end()
    g=mk(15,'翻开的回信',x,(-1.722,.277,.814),-22)
    # hand-cut paper curved at fold
    for j in range(2):
        c=slide(g,'信纸'+str(j),(-.075,.0,.002*j),(.01,0,-.055+j*.096))
        def uv(i,k):return (i/13,k/19)
        def co(i,k):return (.148*i/13,-.105+.21*k/19,.0024*sin(i*.5+k*.3)+.012*(abs(k-9.5)/9.5)**2)
        for i in range(13):
            for k in range(19):
                pts=((i,k),(i+1,k),(i+1,k+1),(i,k+1))
                c.quad([co(a,d)for a,d in pts],'P02' if j==0 else 'P01',[uv(a,d)for a,d in pts],True)
        c.end()
    g.end()
    g=mk(16,'家里的小木桌',x,(-1.587,.261,0),-12)
    g.box((0,0,.756),(.777,1.141,.096),'pine',.019)
    for j in (-1,1):
        for k in (-1,1):g.box((.321*j,k*.519,.374),(.069,.068,.748),'topwood',.005)
    g.box((.065,.305,.81),(.593,.433,.011),'flock',.004)
    g.lathe((.049,.209,.816),[(.041,0),(.058,.025),(.065,.054),(.071,.062),(.068,.063),(.057,.052),(.049,.024),(.037,.006)],'enamel',34)
    g.tor((.049,.209,.875),.068,.0018,'ruby',n=35)
    g.stem((.049,.209,.85),.057,.001,'water',26)
    z=slide(g,'老相机与定时器',(.072,-.229,.80),(0,0,.192))
    st.camera(z);z.end()
    g.end()
    lum('旧屋',x,[((-1.933,.073,2.063),(.731,.02,.379),146,(1,.802,.649),1.47),
         ((1.5,1.701,2.55),(-.116,.309,.477),69,(1,.595,.331),1.095),
         ((-.554,-2.464,1.215),(-.413,-.312,.384),17,(1,.841,.636),1.03)])
def tape():
    g=mk(17,'夜班答录带',120,(.025,-.037,.798),-7)
    g.box((0,.033,.061),(.321,.265,.121),'lampgrey',.022)
    g.box((0,.031,.123),(.317,.254,.027),'black',.009)
    g.box((0,.025,.14),(.311,.248,.019),'graphite',.006)
    g.box((-.062,.028,.151),(.149,.128,.011),'pitch',.004)
    for j in range(11):
        g.box((.024+j*.0097,.056,.152),(.0044,.115,.008),'black',.0011)
    for j in range(5):
        g.box((-.11+j*.033,-.072,.157),(.0265,.036,.023),'ivory'if j!=4 else'ribbon',.003)
        g.box((-.11+j*.033,-.063,.169),(.018,.0032,.00065),'coal')
    g.box((.095,-.064,.151),(.067,.037,.012),'pitch',.006)
    for i in range(4):g.box((.071+.011*i,-.059,.159),(.007,.005,.002),'lit2' if i==2 else'licorice',.001)
    for x in [-1,1]:
        g.stem((.149*x,-.067,.08),.015,.029,'silver',17,0)
        g.stem((.162*x,-.067,.08),.012,.008,'black',9,0)
    g.line([(-.136,.1,.091),(-.214,.157,.033),(-.321,.117,.009),(-.184,.292,.01),(-.167,.431,.013)],.0064,'licorice',10,7)
    g.box((-.062,.029,.166),(.113,.072,.021),'graphite',.004)
    g.box((-.062,.029,.178),(.107,.063,.006),'toolprint',.002)
    g.card((-.063,.047,.1819),.091,.016,'P15',up,(.057,.837,.473,.889))
    g.box((-.062,.024,.181),(.092,.026,.0011),'pitch')
    for j in [-1,1]:
        c=slide(g,'答录片轮'+str(j),(-.062+.024*j,.024,.183))
        c.stem((0,0,0),.011,.006,'ivory',18)
        c.stem((0,0,.003),.0064,.003,'vinyl',6)
        for i in range(6):
            a=tau*i/6
            c.box((.0052*cos(a),.0052*sin(a),.0041),(.0031,.0021,.0018),'ivory',.00057,(0,0,a))
        c.end()
    g.box((-.019,.009,.179),(.012,.007,.001),'ribbon')
    g.end()
    g=mk(18,'夜班桌与电话',120)
    fu.bureau(g,1.414,.861,.793,'ironwall',False)
    z=slide(g,'电话底座',(.409,.067,.791),(.0,0,-.147))
    st.phone(z);z.end()
    q=slide(g,'值班簿折角',(-.34,-.139,.801),(-pi/2,0,-.432))
    q.box((0,0,0),(.184,.005,.268),'toolprint',.002)
    q.card((0,-.003,0),.178,.264,'P06');q.end()
    g.end()
    lum('线路',120,[((-.216,.169,1.328),(.026,.03,.863),12,(.43,.81,1),.244),
      ((.267,-.127,1.384),(.0,.042,.895),4.6,(1,.443,.23),.211)])

def portal():
    x=160
    g=mk(19,'十年前的风道',x)
    g.box((0,0,-.096),(2.94,6.17,.192),'ironwall',.013)
    g.box((0,0,1.588),(2.94,6.17,.192),'ironwall',.013)
    for j in [-1,1]:
        g.box((.943*j,0,.716),(.176,6.15,1.714),'ironwall',.013)
        for k in range(9):
            y=-2.64+k*.584
            g.box((.856*j,y,.722),(.112,.068,1.699),'steel',.011)
            for z in [.06,1.441]:
                g.box((0,y,z),(1.689,.069,.065),'steel',.009)
                g.stem((.508*j,y,z),.019,.078,'brass',6,1)
    g.box((0,2.776,.732),(2.261,.132,1.63),'glassroom',.021)
    for i in range(9):
        x1=-.749+.18*i
        g.box((x1,2.247,.791),(.064,.119,1.7),'iron')
    g.end()
    g=mk(20,'旧红袖与鞋跟',x,(.007,.18,.006))
    g.box((0,-.004,.081),(.107,.255,.107),'boot',.046,(0,0,-.026),k=5)
    g.ell((0,.084,.053),(.054,.092,.051),'boot',24,10)
    g.box((0,.017,.039),(.108,.288,.046),'black',.02)
    for i in range(10):g.box((0,-.084+.023*i,.017),(.102,.011,.019),'vinyl',.004)
    for j in [-1,1]:
        for i in range(4):g.ell((j*.038,.118-.031*i,.12),.007,'tin',8,6)
        for i in range(3):
            g.line([(j*.038,.118-.031*i,.12),(0,.098-.03*i,.144),(-j*.038,.087-.031*i,.12)],.0034,'quilt',6,3)
    pe.tailor(g,(.004,-.016,.073),(-.008,.077,.217),[(0,.058),(.45,.053),(.8,.061),(1,.056)],'jean',.058)
    pe.tailor(g,(-.008,.077,.217),(.037,.55,.196),[(0,.057),(.23,.066),(.52,.086),(.66,.077),(.98,.07)],'jean',.065)
    pe.tailor(g,(.037,.529,.196),(.021,.814,.264),[(0,.072),(.175,.078),(.55,.095),(1,.098)],'jean',.066)
    pe.tailor(g,(.021,.792,.311),(.042,1.22,.489),[(0,.15,.106),(.032,.169,.159),(.46,.158,.173),(.67,.183,.16),(1,.147,.134)],'wine',.151)
    pe.tailor(g,(-.114,1.021,.528),(-.151,.614,.134),[(0,.069),(.34,.078),(.66,.064),(.88,.074),(.92,.056),(1,.054)],'ribbon',.127)
    g.end()
    g=mk(21,'红线标记的手',x,(.142,-.487,.335))
    pe.loft(g,[(-.31,.123,.085),(-.047,.106,.062),(.061,.081,.062),(.143,.081,.083),(.196,.078,.063),(.226,.072,.058),(.299,.063,.051),(.34,.061,.037)],'gauze',26,.16)
    # V gesture formed by bent and extended fingers above the raised wrist.
    g.ell((.006,.004,.379),(.068,.037,.079),'pall',26,17)
    for j in range(4):
        a=(j-1.5)*.026
        if j in [1,2]:
            pts=[(a,.011,.419),(a*2.21,.003,.478),(a*3.71,.005,.536-(j-1)*.009),(a*4.44,.011,.568-(j-1)*.009)]
        else:pts=[(a,-.004,.426),(a*1.113,-.022,.449),(a*1.04,-.051,.432),(a*.976,-.055,.402)]
        g.line(pts,[.016,.014,.013,.009],'pall',14,4)
        g.ell(pts[-1],(.009,.01,.014),'pall',11,7)
        if j in [1,2]:g.tor(pts[1],.016,.00486,'gauze',(.31*(2*j-3),.034,1),21,6)
    g.line([(.039,0,.374),(.089,-.012,.398),(.079,-.046,.423),(.043,-.055,.414)],[.027,.019,.016,.014],'pall',14,4)
    for j in range(13):
        a=j*.017
        g.tor((.003*sin(j),.005,.125+a),.059+.022*cos(a*5),.012,'canv'if j%5 else 'bone',(.245*sin(j),.035,1),n=28,k=7)
    for j in range(3):
        g.tor((.0,0,.271+.009*j),.073,.0042,'ribbon',(.126,.04,1),n=34,k=8)
    g.line([(-.018,-.067,.28),(-.034,-.074,.221),(-.059,-.09,.188),(-.055,-.079,.133)],[.0065,.006,.006,.0036],'ribbon',7,4)
    g.end()
    g=mk(22,'从格栅下伸出的掌',x,(-.091,-.213,.118))
    pe.tailor(g,(-.117,-.698,-.039),(0,-.061,.031),[(0,.072),(.37,.079),(.52,.078),(.76,.067),(.833,.065),(.923,.061),(1,.044)],'gauze',.085)
    for i in range(9):
        a=.081+i*.0311
        g.tor((-.157*a,-a,.038-.08*a),.061,.0099,'wrap'if i>2 else'ribbon',(.025*sin(i*2),1,.097),n=25,k=7)
    g.ell((0,.014,.044),(.064,.081,.044),'pall',22,14)
    for i in range(5):
        a=(i-2)*.023
        g.line([(a,.018,.04),(a*1.27,.091,.034),(a*1.418,.144-.012*abs(i-2),.05),(a*1.437,.167-.01*abs(i-2),.077)],[.015,.014,.0118,.0087],'pall',14,5)
        g.ell((a*1.437,.167-.01*abs(i-2),.077),(.0096,.0096,.012),'pall',9,5)
    g.end()
    lum('鞋跟',x,[((.48,1.446,1.344),(.026,-.12,.29),40,(.87,.974,1),.77),
                ((.682,.171,.681),(.013,.27,.188),5.6,(1,.768,.566),.39),
                ((-.577,-1.187,.731),(.093,.24,.22),7,(1,.441,.286),.42)])
def chamber():
    x=200
    g=mk(23,'门里的窄台',x)
    g.box((0,0,-.087),(9,12,.17),'rustfloor')
    g.box((0,1.78,1.883),(9,.185,3.782),'west',.088)
    for j in range(23):
        g.box((-4+j*.366,1.677,1.884),(.334,.046,3.786),'ironwall'if j%7 else 'steel',.011)
    for i in range(3):
        g.box((0,1.62,.112+i*1.367),(8.36,.051,.077),'time',.009)
    for j in [-1,1]:
        g.box((j*1.762,1.503,1.711),(.213,.445,3.421),'iron',.043)
        g.box((j*1.65,1.397,1.725),(.073,.119,3.456),'lit1',.011)
        g.box((j*1.421,1.581,1.356),(.152,.045,2.528),'steel',.014)
        for i in range(12):bushing(g,(j*1.42,1.545,.146+i*.212),.039)
        g.box((j*3.142,0,1.67),(.217,5,3.4),'dark',.009)
    g.box((0,1.567,1.27),(2.688,.072,2.534),'ironwall',.021)
    for j in range(17):
        g.box((0,1.512,.086+.152*j),(2.74,.068,.136),'graphite',.013,k=2,seed=j*.21)
        for k in [-1,1]:
            g.stem((k*1.24,1.469,.081+.152*j),.019,.04,'tarnish',10,1)
    for i in range(20):
        g.box((0,-2.863+i*.23,.0006),(5.751,.019,.002),'ironwall')
    g.end()
    g=mk(24,'隔窗的铁网影',x,(0,-.563,0))
    for j in [-1,1]:
        g.box((j*1.681,0,1.39),(.154,.166,2.794),'darkmt',.018)
        g.box((0,-.035,1.361+j*1.158),(3.21,.142,.102),'iron',.013)
    for j in range(24):
        x1=-1.599+.141*j
        g.box((x1,0,1.359),(.011,.015,2.416),'steel',.0016)
    for i in range(21):g.box((0,.014,.236+i*.112),(3.288,.015,.012),'iron',.002)
    g.end()
    lum('反面',x,[((-.488,1.293,2.776),(-.14,.034,1.675),144,(.42,.788,1),1.023),
           ((1.96,.97,1.311),(-.514,.176,.965),148,(1,.214,.083),.894),
           ((-.75,-1.17,2.44),(.236,.8,.974),34,(1,.729,.528),1.421)])
def mockup():
    palettes();sunshade();oldsite();quietroom();tape();portal();chamber()
    for tag in 'MLVUN':
        root,arm=pe.cast(tag,loc=((-12 if tag=='M'else 1),6,-11),yaw=0,zone='O')
        pe.idle(arm,0);rg.ARMS[tag]=arm
    s.frame_set(0)
    b.context.view_layer.update()
    measure.survey()
    assert len([a for a in ASSETS if a.startswith('Z')])==24
    for ft in list(b.data.fonts):
        if ft.name.startswith('ST12plate'):b.data.fonts.remove(ft)
    print('assets',len(ASSETS),'meshes',sum(v['tris'] for v in ASSETS.values()),flush=True)

def setup_shot(k,x,figures='',skip=None):
    skip=skip or []
    q=shots[k];t=q['start']
    c=cam('%02d %s · %s'%(q['num'],k,q['name']),xloc(x,(0,-3,1)),xloc(x,(0,0,1)),38)
    c.data.clip_start=.009
    c.data.dof.use_dof=True;c.data.dof.aperture_blades=7
    marker=s.timeline_markers.new(k+'    '+q['name'],frame=t);marker.camera=c
    for code,z in ASSETS.items():
        show=(code in figures if not code.startswith('Z')else k in z['shots']and int(code[1:])not in skip)
        for ob in list(parts[code].all_objects):
            if ob.type not in ('MESH','ARMATURE'):continue
            for prop in ['hide_viewport','hide_render']:
                key(ob,t,prop,not show)
    return c
def setpose(T,tag,p,ang,d,tg=None,sink=0):
    extra={}
    for bone in ('thigh.L','thigh.R','calf.L','calf.R','foot.L','foot.R'):
        if not sink or tag=='U':extra[bone]=(0,0,0)
    for side in ['L','R']:rg.palm(extra,side,.21 if tag in 'VN'else .41)
    extra.update(d)
    obj={i:(xloc(200,a),v,r) for i,(a,v,r)in (tg or {}).items()}
    rg.writepose(tag,T,xloc(200,p),ang,extra,obj,sink)
def leaning(T,a):
    rise=el(a,0,2.7);reach=el(a,1.274,4.526);shake=el(a,5.3,8.416)
    step=el(a,8.76,13.61);fall=el(a,14.86,21.61);last=el(a,19.413,22.864)
    x=-.633+.249*step;y=.806+.441*step
    f1=.706*fall;f2=.781*fall
    def sit(tag,loss):
        d={}
        h,ank,knee,hip=pe.dims[tag][:4]
        dlt=24*sin(pi*fall*.831)+4*fall
        for side,sn in [('.L',1),('.R',-1)]:
            bend=dlt*(1+sn*.12)
            # project knee flexion and feet in front as backs slide down the gate
            theta=math.degrees(math.acos(min(1,(1-loss/(hip-ank))/cos(rad(bend)))))
            d['thigh'+side]=(-theta-bend,-3*sn*fall,0)
            d['calf'+side]=(2*bend,0,0)
            d['foot'+side]=(theta-bend-10*fall,0,0)
        return d
    wrist=V((-.002,.812,.954));wrist.z-=.483*fall
    target=wrist.lerp((x+.294,y-.11,.84-f1),1-reach)
    d={'head':(9+12*reach+6*last,-2+10*step,6+27*reach-14*step-10*last),'chest':(5-9*step+6*fall,2,7-3*step),
       'upper.R':(-9+6*fall,5+13*step,7),'fore.R':(-13-19*step,0,-13),'spine':(5-3*step,0,0)}
    rg.palm(d,'L',.21+.32*el(a,4.21,5.474));d.update(sit('V',f1))
    setpose(T,'V',(x,y,-.019*fall),34-30*step,d,{'L':(target,(0,.21,-1),(-18-14*reach,-44*reach,1))},sink=f1)
    d={'head':(22-8*reach+6*shake,-12,(-38+23*rise+21*shake+9*sin(a*5.04)*sin(pi*shake))),
       'chest':(-6+9*fall,0,-7*reach),'spine':(1,0,-5),'upper.L':(-21-26*fall,-10,3),'fore.L':(-14+6*step,1,0)}
    ht=V((.072,.798,1.015-.497*fall));d.update(sit('L',f2))
    rg.palm(d,'R',.4+.286*step)
    setpose(T,'L',(.411,1.187-.124*fall,-.021*fall),-14+11*step,d,{'R':(ht,(.51,.147,-.833),(-16,8,0))},sink=f2)
def pushback(T,a):
    # shadow tableau: her back to the glass; both threats withdraw.
    push=el(a,1.86,3.917);jolt=el(a,3.499,3.962)*(1-el(a,4.112,4.949))
    ret=el(a,3.794,5.734);ne=el(a,0,2.276);lo=el(a,6.4,8.4)
    d={'head':(9+13*jolt,-19+6*push,34-61*el(a,1.31,6.3)),'chest':(5+11*jolt,8*jolt,0),'spine':(7-4*push,0,0)}
    tg={}
    for side,d1 in [('L',-1),('R',1)]:
        v=el(a,1.101+.32*d1,3.263+.427*d1);u=1-.22*lo
        rg.palm(d,side,.67-.43*v)
        tg[side]=((.04+d1*(.361+.633*v*u),.49+.105*v,.93+(.49+.18*d1)*v-.218*jolt),(.34*d1,.22,-1),(-31,64*d1,0))
    setpose(T,'L',(.039,.043-.111*jolt,0),173+6*push,d,tg,sink=.07+.061*jolt)
    d={'head':(12+8*ne,-18*ret,3-27*ret),'spine':(5+6*ne-18*ret,0,0),'chest':(13*ne,5,0),
       'upper.R':(-19-22*ne,7,3),'upper.L':(-26,-6,4),'fore.L':(-31,0,0)}
    setpose(T,'M',(1.757-.881*ne+1.037*ret,.974-.187*ne+.16*ret,0),-35+31*ret,d)
    low(T,(-1.721+.843*ne-1.109*ret,1.019-.124*ne+.136*ret,0),34-17*ret,a,jolt)
def low(T,p,yaw,a,rise):
    d={'spine':(59+2*sin(a*3.39)-8*rise,0,-5),'chest':(17-5*rise,6,8),'head':(-29-25*rise,4,11+13*sin(1.66*a)),
       'upper.R':(-93+24*sin(a*4.3),-7,4),'upper.L':(-66-23*sin(a*4.3),-16,0),'fore.R':(-6-17*rise,0,0),'fore.L':(-12,0,0),
       'thigh.L':(-48+15*cos(a*3),0,0),'thigh.R':(-47-15*cos(a*3),0,0),'calf.L':(86,0,0),'calf.R':(89,0,0),'foot.R':(-45,0,0),'foot.L':(-39,0,0)}
    setpose(T,'U',p,yaw,d,sink=.261-.049*rise)
def palms(T,a):
    v=el(a,.412,2.886)*(1-el(a,5.56,7.073));r=el(a,1.5,3.78)*(1-el(a,6.82,7.95))
    d={'head':(8-5*v,2,26),'chest':(6,-3,1)}
    rg.palm(d,'R',.56-.51*v)
    setpose(T,'N',(.383,.019,0),-95,d,{'R':((.042+.13*(1-v),-.128,.767+.718*v),(0,-.469,-1),(-9-163*v,-3,-3))})
    d={'head':(9,4,7),'chest':(9,-3,0)}
    rg.palm(d,'L',.54-.481*r)
    setpose(T,'L',(-.712,.084,0),84,d,{'L':((-.377+.33*r,-.14,.623+.746*r),(0,-.345,-1),(-9-169*r,1.7,0))})
def proc(k,x,c,t,u,duration):
    a=duration*u;v=u*u*(3-2*u);w=.73*u+.27*v
    loc=lambda p:xloc(x,p)
    fstop=4.6;offset=0;tilt=0;hand=.0
    if k=='BUS':
        hand=.081;tilt=2.6*sin(3*u)-2+1.8*cos(a*1.2)
        p=(-6.941+5.234*w,-3.713-.374*v,1.597-.302*v+.051*sin(8*a))
        q=(-.903-.696*w,3.621,1.431-.267*el(u,.68,.99))
        lens=24+6.54*w
        fstop=5.13
    elif k=='OUT':
        p=(-1.724+.113*w,-6.872,1.362+.213*w)
        q=(-1.127,.946,1.477+.197*w)
        z=rg.sub('风沙板')
        key(z,t,'rotation_euler',(1.499*(1-el(u,.682,.912))+.12*el(u,.91,.955)*(1-el(u,.955,.995)),0,0))
        lens=30.6;fstop=8.3;offset=-1.073*el(u,.3,.67)
    elif k in ['CAL','TIN']:
        p=(-.204,-3.836,1.254);q=(-.203,.24,1.231);lens=34.15
        if k=='TIN':
            h=el(u,.16,.91)
            rg.writepose('M',t,loc((.638,.071,0)),-16+2*h,{'head':(9-8*h,-26+14*h,6-12*h),'chest':(11-9*h,2,6),'upper.R':(-12,13,0),'upper.L':(-7,1,0),'fore.L':(-7-12*h,0,0),'fore.R':(-12,0,0)})
        else:offset=.53*(1-el(u,.23,.62))
    elif k=='TAG':
        p=(-.39,-1.326,.957);q=(-.509,-.247,.888);lens=48
        z=rg.sub('登记号')
        put(z,t,(-.647+.647*el(u,.302,.728),-.033,.322-.322*el(u,.426,.728)))
        turn(z,t,(0,-.05*(1-el(u,.603,.806)),0))
    elif k=='WET':
        p=(-.613,-1.673,1.431);q=(.013,-.32,1.467-.17*v);lens=57
        h=el(u,.035,.439)
        put(ROOTS['Z06'],t,loc((.03+.021*sin(a*2.74),-.476+.081*sin(3*u),2.224-.791*h)))
        turn(ROOTS['Z06'],t,(.114*sin(2.691*a),.134*cos(2.017*a),.327+.241*v))
        for i in range(3):
            z=rg.sub('昨夜的水'+str(i));p1=el(u,.316+.197*i,.463+.201*i)
            put(z,t,((-.022,.009,.046)[i],-.009,-.198-.95*p1**2))
        offset=(1-el(u,.16,.44))*.606-.124*h
        fstop=2.68
    elif k=='SPL':
        p=(2.061-.085*w,-.023,.981+.194*w);q=(2.273-.193*v,.537,1.129+.112*v);lens=46.8
        for j in [-1,1]:
            ob=rg.sub('检片转轮'+str(j));z1=(min(a,3.16)+max(a-3.16,0)*(1-el(u,.658,.972))*.256)
            turn(ob,t,(0,z1*(4.737+j*.226),0))
        offset=-.048;fstop=3.4
    elif k=='BED':
        p=(-.827+.379*v,-1.553,.252-.068*v);q=(-.673+.387*v,-.817,.194-.059*v)
        hand=.014;tilt=.75*sin(a*.86)
        lens=36.87+6.1*w;fstop=4;offset=-.082
        lift=el(u,.398,.534);out=el(u,.562,.878);reach=el(u,.713,.981)
        ob=rg.sub('螺丝刀柄');put(ob,t,(-.083-.258*lift,.164+.048*lift,.078+.28*lift))
        turn(ob,t,(.095-.464*lift,.028-.216*lift,.56*sin(6.66*a)*(1-lift)))
        ob=rg.sub('抽出的床脚')
        put(ob,t,(.144+.529*out+.198*reach,.015+.153*out,.013*out+.124*reach))
        turn(ob,t,(.019*reach,.093*reach,.262*out))
    elif k=='MAT':
        p=(-.214-.219*v,-1.453-.181*v,.167+.366*v);q=(.145+.251*v,-.041+.328*v,.127+.059*v)
        lens=31.167-7.39*v;tilt=-1.62;fstop=4.27
        li=b.data.objects['LGT-旧屋0'].data
        key(li,t,'energy',142-53*el(u,.021,.377)+63*el(u,.47,.92))
    elif k=='LET':
        p=(-1.632,-.028,1.208);q=(-1.681,.283,.811+.165*el(u,.5,.92));lens=54.5
        z=rg.sub('信纸1')
        t1=el(a,.66,4.92)
        turn(z,t,(.172*sin(t1*3.22),-2.75*t1,.037-.301*t1))
        put(z,t,(-.075,.0,.009+.07*t1))
        hand=.002;tilt=3*el(u,.46,.9)
        offset=-.014-.016*v
    elif k=='REC':
        p=(-.101+.094*w,-.171,1.113);q=(-.071,.005,.972);lens=50.4
        for j in [-1,1]:turn(rg.sub('答录片轮'+str(j)),t,(0,0,a*(4.18+.162*j)))
        fstop=6.04
    elif k=='VNT':
        p=(.538,-.291+.281*v,.482+.141*v);q=(.007,.126+.269*v,.164+.085*w)
        h=el(u,.271,.697);dx=el(u,.623,.996);hand=.00264
        z1=.105+.193*h-.129*dx
        ys=.195+.286*h+.659*dx;xs=.016+.031*h
        put(ROOTS['Z20'],t,loc((xs,ys,z1)))
        turn(ROOTS['Z20'],t,(-.19*h+.091*dx,.093*h,.051*h))
        grip=el(u,0,.273);z2=el(u,.66,.963)
        put(ROOTS['Z22'],t,loc((xs-.016-.08*(1-grip),ys-.136-.41*(1-grip)-.827*z2,z1-.077-.04*(1-grip)-.16*z2)))
        turn(ROOTS['Z22'],t,(.059*dx,0,-.087*h))
        lens=49.2;fstop=5.0
    elif k=='EAR':
        h=el(u,.052,.227);e=el(u,.271,.364);j=el(u,.582,.819)
        p=(-.298+.156*w,-1.186-.119*j,.518-.042*v);q=(.077,-.376,.376+.159*j)
        put(ROOTS['Z21'],t,loc((.078+.044*sin(3.7*a),-.412,-.638+.755*h-.76*e+.857*j)))
        key(ROOTS['Z21'],t,'scale',(.71+.48*j,)*3)
        turn(ROOTS['Z21'],t,(.024*sin(a*3.892),-.131+.079*cos(a*3),-.118))
        lens=37.08-5.11*v
    elif k=='HLD':
        p=(.425-.71*w,-3.765,1.072+.481*v);q=(0,.405,1.332)
        pushback(t,a);lens=38.2;offset=.188*el(u,.46,.87)
    elif k in ('RIM','END'):
        tm=a+12*(k=='END');v0=el(tm,0,10);v1=el(tm,10,17);v2=el(tm,18,23.97)
        p=(.732-.644*v0-.718*v1+.518*v2,-2.37-.372*v0-1.195*v1+2.879*v2,.972+.44*v0-1.188*v2)
        q=(.038-.146*v1+.133*v2,.855-.359*v2,1.301+.082*v0-.402*v1-.882*v2)
        lens=52.74-14.39*v1+1.24*v2;fstop=5.34;offset=.06
        leaning(t,tm)
    elif k=='CRL':
        p=(.714,-1.637,.432);q=(-.082-.138*v,.417,.469+.265*el(u,.343,.604))
        lo=el(u,.088,.474);lift=el(u,.394,.568);fade=el(u,.72,.944)
        low(t,(.989-1.122*lo-1.523*fade,.896-.466*lo+.476*fade,0),-18+32*lo-45*fade,a,lift)
        lens=33.5+7.427*w
    elif k=='PAL':
        p=(-.052,-1.173,1.389);q=(-.001,-.19,1.412+.165*el(u,.211,.416))
        lens=62;palms(t,a);fstop=5.9
    elif k=='SHT':
        p=(-1.762+.041*v,-.164-.163*w,.874-.011*w);q=(-1.558,.012,.859+.013*v);lens=43.3
        fstop=6.1;offset=.036*(1-v)-.024
    if hand:
        p=V(p)+V((hand*sin(a*4.391)*.233,hand*sin(a*5.38)*.11,hand*.36*cos(2.73*a)))
        q=V(q)+V((hand*cos(a*3.723)*.391,hand*sin(a*4.732)*.456,hand*.296*sin(4.846*a)))
    rg.headcam(c,t,loc(p),loc(q),lens,tilt)
    key(c.data.dof,t,'aperture_fstop',fstop)
    key(c.data.dof,t,'focus_distance',math.dist(p,q)+offset)
def animate():
    for k,h in shots.items():
        x=0 if h['num']<=2 else 40 if h['num']<=7 else 80 if h['num']<=10 or k=='SHT' else 120 if k=='REC' else 160 if k in ('VNT','EAR')else 200
        act={'TIN':'M','HLD':'MLU','RIM':'LV','END':'LV','CRL':'U','PAL':'NL'}.get(k,'')
        skip={'CAL':[6,7],'TAG':[6],'WET':[7],'TIN':[6,7],'SPL':[6,7],
          'MAT':[12],'LET':[12],'SHT':[12,15],'VNT':[21],'EAR':[20,22],
          'RIM':[24],'END':[24],'PAL':[24]}.get(k)
        c=setup_shot(k,x,act,skip)
        for f in list(range(0,h['duration']*24-1,3))+[h['duration']*24-1]:
            t=h['start']+f;u=f/(h['duration']*24-1)
            proc(k,x,c,t,u,h['duration'])
        print('CAMERA',k,flush=True)
    s.frame_set(1);s.camera=b.data.objects['CAM-01 BUS · 沙里那辆车']
    b.context.view_layer.update()
def renderfast(keys=None):
    animate()
    s.render.resolution_x=480;s.render.resolution_y=360;s.cycles.device='CPU';s.cycles.samples=3
    s.render.threads_mode='FIXED';s.render.threads=3;s.cycles.diffuse_bounces=1
    for k in keys or shots:
        code,_,val=k.partition(':')
        h=shots[code];f=h['start']+round((h['end']-h['start'])*float(val or .457))
        s.frame_set(f);s.render.filepath=str(TEMP/('check/f-'+k+'.jpg'))
        b.ops.render.render(write_still=True);print('PROOF',k,f,s.camera.name,flush=True)
