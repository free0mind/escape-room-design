"""Executed inside blend.py. Shallow, removable surface kits. All maps are original set graphics, packed inside each native file."""
from plan import dress
surface=col('10 Set dressing · bright inspection')
kit={}
def surfacekit(n):
    r,name,x,y,z,yaw=dress[n]
    c=col(n+' · '+r+' applied art',surface);pc[n]=kit[n]=c
    switch(c)
    rt=empty('ITEM-'+n,(x,y,z),yaw)
    rt['label']=name;rt['room']=r;rt['mode']='bright survey and set dressing inspection'
    switch(c,rt)
def artwork(file,x,y,z,width,height,tilt=0):
    m=mat('Print '+str(file),'d5c39b',rough=.83)
    link=m.node_tree.links.new;ns=m.node_tree.nodes
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    tex=ns.new('ShaderNodeTexImage')
    im=b.data.images.load(str(BASE/'.build'/('stock-'+str(file)+'.png')),check_existing=True)
    if not im.packed_file:im.pack()
    tex.image=im;tex.location=(-440,90)
    link(tex.outputs['Color'],bs.inputs['Base Color'])
    w=width/2;h=height/2
    d=mesh('Print '+str(file),[(-w,0,-h),(w,0,-h),(w,0,h),(-w,0,h)],[(0,1,2,3)],m)
    uvmap=d.uv_layers.new(name='Paper')
    for j,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uvmap.data[j].uv=v
    obj('GEO-Graphic '+str(file),d,(x,y,z),(0,tilt,0))
def pin(x,y,z):
    cy('Pin',(x,y,z),.008,.008,brass,'y',12)
def plaque(x,y,z,w,h,base,txt,paint):
    box('Enamel plate',(x,y,z),(w,.012,h),base,.004)
    letters(txt,(x,y-.007,z),h*.63,paint,limit=w*.87)
    for i in [-1,1]:cy('Eyelet',(x+i*(w/2-.013),y-.008,z),.003,.005,nickel,'y',8)
def rivetbar(z,x,w,y=-.048):
    box('Rolled steel',(x,y,z),(w,.046,.049),iron,.008)
    nn=max(3,int(w/.228))
    for i in range(nn):
        cy('Rivet',(x-(w/2-.049)+i*(w-.098)/(nn-1),y-.025,z),.010,.012,steel,'y',8)
def bundle(x,y,z,w):
    for i in range(3):
        cy('Control cable',(x,y-i*.009,z+i*.023),.0095,w,[rust,iron,dark][i],'x',10)
    for i in [-.43,.1,.34]:
        box('Staple',(x+w*i,y-.011,z+.021),(.029,.047,.088),steel,.003)
surfacekit('J1')
artwork(1,-.752,-.028,.294,.544,.769,.037)
for hh in [-1,1]:
    for ww in [-1,1]:pin(-.752+ww*.248+hh*.013,-.03,.294+hh*.352-ww*.009)
# weather station clipboard, dried wax pencil and ruled barometer chart
box('Record rail',(.256,-.028,.206),(1.507,.034,.039),iron,.004)
for j in range(3):
    x=.751-j*.472
    if j==0:
        box('Fiber board',(x,-.038,-.052),(.364,.031,.539),wood,.01)
        artwork(4,x,-.057,-.059,.327,.466,.029)
    elif j==1:
        box('Weather map backer',(x,-.037,-.056),(.453,.025,.427),green,.008)
        artwork(4,x-.073,-.054,-.035,.253,.36,-.055)
        artwork(4,x+.092,-.062,-.088,.246,.348,.048)
    else:
        box('Anemometer paper cabinet',(x,-.038,-.019),(.393,.089,.428),sea,.01)
        gauge(x,-.109,.022,.119,linen)
        plaque(x,-.085,-.153,.292,.053,dark,'м / с',off)
        for k in [1,-1]:cy('Cable lug',(x+k*.119,-.043,-.241),.024,.06,brass)
        path('Lead',[(x-.119,-.04,-.261),(x-.123,-.06,-.516),(x-.097,-.06,-.619),(x-.035,-.04,-.866)],.012,rubber)
    if j<2:
        box('Binder',(x,-.076,.168),(.11,.021,.051),nickel,.008)
        for xx in [x-.039,x+.039]:cy('Clip button',(xx,-.09,.159),.006,.011,iron,'y',9)
surfacekit('J2')
box('Intake surround',(0,-.002,0),(3.363,.077,.535),iron,.021)
for j in range(3):
    x=-1.118+1.118*j
    box('Intake black',(x,-.047,0),(1.051,.022,.368),rubber,.012)
    for k in range(7):
        box('Static slotted fin',(x,-.076,(k-3)*.047),(1.034,.058,.026),steel,.006,(-.54,0,0))
    for k in [-.35,.35]:box('Strap',(x+k,-.094,0),(.028,.025,.376),iron)
rivetbar(.219,0,3.323,-.066);rivetbar(-.219,0,3.323,-.066)
for x in [-1.126,1.126]:
    box('Wayfinding',(x,-.117,0),(.308,.035,.327),mustard,.008)
    for z in [.085,-.017]:
        for sign in [-1,1]:
            box('Down',(x+sign*.052,-.141,z-.03),(.142,.013,.035),dark,.002,(0,-sign*.573,0))
plaque(0,-.123,0,.704,.153,rust,'ЮЖНЫЙ СТВОЛ',off)
bundle(0,-.034,-.318,3.066)
surfacekit('J3')
# Matte analogue exchange. Sockets are unconnected, cords tucked well behind the desk.
box('Patchboard back',(0,.001,0),(2.635,.072,.752),wood,.017)
box('Patchboard',(0,-.052,0),(2.572,.063,.70),iron,.012)
for j in range(3):
    x=(j-1)*.68+.208
    box('Distribution panel',(x,-.096,-.011),(.632,.033,.616),green,.01)
    plaque(x,-.124,.209,.481,.091,off,['ПАЛАТА 02','СЕВЕР','ВЕНТИЛЯЦИЯ'][j],navy)
    for k in range(6):
        u=x+(k-2.5)*.09
        cy('Amber lamp',(u,-.119,.104),.019,.024,amber if k in (0,2+j) else dark,'y',10)
        for h in range(3):
            z=.019-h*.093
            cy('Patch ring',(u,-.129,z),.029,.031,brass if h!=1 else steel,'y',12)
            cy('Patch socket',(u,-.145,z),.018,.009,rubber,'y',12)
        box('Legend key',(u,-.126,-.263),(.053,.017,.021),linen)
for xx,zz,dx,colr in [(-.697,-.074,1.04,rubber),(-.427,.019,.77,rust),(.343,-.167,.5,rubber),(-.247,-.167,1.221,wood),(-.337,-.074,.412,dark)]:
    x0=min([.208+h*.68+(k-2.5)*.09 for k in range(6) for h in [-1,0,1]],key=lambda t:abs(t-xx))
    x1=min([.208+h*.68+(k-2.5)*.09 for k in range(6) for h in [-1,0,1]],key=lambda t:abs(t-xx-dx))
    z1=zz
    for u in [x0,x1]:cy('Jack sleeve',(u,-.183,z1),.019,.074,colr,'y',10)
    path('Cable loop',[(x0,-.215,zz),(x0+.022,-.23,zz-.09),((x0+x1)*.5,-.245,zz-.173-.148*dx),(x1-.04,-.242,zz-.15),(x1,-.217,zz)],.012,colr)
box('Memo rail',(-1.045,-.097,0),(.31,.035,.606),iron)
artwork(4,-1.045,-.125,.022,.275,.39,-.033)
plaque(-1.045,-.114,-.242,.28,.052,dark,'12-Б',off)
surfacekit('J4')
artwork(2,-.807,-.04,.316,.535,.757,.02)
for sign in [-1,1]:
    for t in [-1,1]:pin(-.807+sign*.245,-.042,.316+t*.352)
box('Service riser',(.945,-.052,-.004),(.056,.043,1.388),steel)
box('Band rail',(.024,-.029,-.431),(1.91,.076,.084),sea,.013)
for i in range(6):
    xx=.74-.276*i
    cy('Tap button',(xx,-.081,-.432),.028,.048,nickel,'y')
    cy('Connection',(xx,-.111,-.432),.014,.021,red if i==1 else navy,'y')
box('Ward clipboard',(-.133,-.049,.042),(.385,.035,.463),wood,.016)
box('Rest chart',(-.133,-.071,.024),(.327,.013,.407),linen)
for n in range(11):
    box('Rule',(-.133,-.079,.129-.027*n),(.301,.004,.002),navy)
for i in range(3):box('Binder',(-.21+.06*i,-.083,.219),(.029,.021,.062),steel)
letters('ЛИДА',(-.133,-.082,.169),.049,rust)
box('Call bell',(.422,-.031,.003),(.403,.076,.391),off,.027)
cy('Speaker bezel',(.422,-.089,.046),.115,.04,steel,'y')
cy('Speaker',(.422,-.115,.046),.093,.017,dark,'y')
for i in range(5):box('Protector',(.422,-.127,.046+.032*(i-2)),(.19,.011,.01),off)
plaque(.422,-.079,-.119,.331,.059,navy,'ВЫЗОВ',off)
path('Bell lead',[(.485,-.036,-.18),(.483,-.033,-.308),(.672,-.076,-.426),(.593,-.13,-.68),(.635,-.122,-.764)],.013,rubber)
cy('Pendant',(.635,-.124,-.811),.028,.112,red)
surfacekit('J5')
box('Cage lintel',(0,-.001,0),(3.445,.073,.475),sea,.01)
rivetbar(.218,0,3.487);rivetbar(-.218,0,3.487)
for sign in [-1,1]:
    for n in range(5):
        x=sign*(1.574-.156*n)
        box('Offset', (x,-.045,-.001),(.076,.015,.376),rust if n%2 else mustard,.002,(0,-.36*sign,0))
    for h in [-.089,.089]:cy('Air rail',(sign*1.195,-.092,h),.026,1.014,nickel,'x')
    for n in range(3):
        for z in [.062,-.043]:
            for a in [-1,1]:box('Up',(sign*(.662-n*.164)+a*.034,-.064,z),(.092,.023,.026),off,.002,(0,.683*a,0))
box('Signal panel',(0,-.048,0),(.622,.046,.346),iron,.019)
for k in [-1,0,1]:
    cy('Signal shroud',(k*.175,-.089,.058),.067,.066,dark,'y')
    cy('Signal lens',(k*.175,-.128,.058),.05,.024,amber if not k else steel,'y')
    letters(['I','II','III'][k+1],(k*.175,-.077,-.091),.08,off)
bundle(0,-.04,-.324,3.16)
surfacekit('J6')
box('Riser steel backer',(0,0,-.02),(.321,.042,2.228),iron,.012)
for j in [-1,1]:
    x=j*.083
    cy('Suction piping',(x,-.067,.06),.038,2.47,rust if j==-1 else steel)
    for z in (-1.02,-.45,.556,1.044):cy('Flange',(x,-.069,z),.058,.066,iron)
gauge(.0,-.135,.343,.138,linen)
pressurewheel(0,-.178,-.054,.124)
plaque(0,-.122,-.364,.259,.093,mustard,'ШЛЮЗ',navy)
for t in range(3):
    box('Bar',(0,-.126,-.596-t*.109),(.244,.055,.035),rust,.007,(0,.32,0))

