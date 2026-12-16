"""Five small kinetic studies, with mechanical parts shown through open sections.
Blender -b --factory-startup --python-exit-code 1 -P production/scripts/kinematics.py
No drivers, network, playback handlers, or automated machine control are embedded.
The same sampled transforms feed the local section explorer.
"""
from pathlib import Path
import bpy as b,math,sys,json,gzip,time
from math import sin,cos,atan2,hypot,radians,degrees,pi
from mathutils import Vector as V
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BASE,BUILD,DEPT
import louvres as fins
from transfer import chain,gear_offset,rack_stop,rack_offset,pitch,pin_first,R,L
from meshstream import encoder
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='ST12 · Five independent motion studies';s.frame_start=1;s.frame_end=241;s.render.fps=24
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.world=b.data.worlds.new('Workshop');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.084,.109,.112,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.94
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
s['readme']='Local 0 to 10 seconds / frames 1–241. All examples played simultaneously for comparison only. Sectioned, simplified. No public access or construction.'
s['colour']='Orange input, turquoise follower, straw moving link, graphite steel frame, pale inspection marker'
s['scale']='m; +Z up. Use View Selected to orbit each mechanism. Recesses and guards omitted in section.'
data=json.loads((DEPT['04']/'inventory.json').read_text())
def material(n,col,metal=.45,rough=.37):
    c=tuple((i/255)**2.2 for i in bytes.fromhex(col))+(1.,)
    a=b.data.materials.new('M · '+n);a.diffuse_color=c;a.use_nodes=True
    bs=a.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=c;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;a.metallic=metal;a.roughness=rough
    return a
iron=material('Chassis','617477')
graphite=material('Backer','34464b')
shadow=material('Gasket','17272a',.14)
white=material('Upper platen','e0dfd0')
bright=material('Steel','a5b4ae',.67)
red=material('Output shaft','f3663d',.41)
deep=material('Drive','9c341c',.39)
green=material('Follower','40baad')
darkgreen=material('Guide','347a7c')
yellow=material('Slider','e6b54a')
clay=material('Sleeve','7b402b',.16,.86)
nms={};clusters={};cams={};offsets={};anchors={};act=[];gates={}
def make(n,d,p=(0,0,0),parent=None,absolute=False):
    o=b.data.objects.new(unit+' · '+n,d);section.objects.link(o)
    if not absolute:o.parent=parent if parent else root
    o.location=p
    return o
def group(n,p=(0,0,0),parent=None,layer='core'):
    o=make(n,None,p,parent)
    o.empty_display_size=.024;o.empty_display_type='PLAIN_AXES'
    anchors[o.name]=(o,unit,layer,n)
    return o
def init(code,title,off,focus,size):
    global section,unit,root
    unit=code;section=b.data.collections.new(code+' · '+title);s.collection.children.link(section)
    offsets[code]=off;nms[unit]=title
    root=make('Bench',None,(off,0,0),absolute=True);root.empty_display_size=.03
    anchors[root.name]=(root,unit,'core','Foundation')
    d=b.data.cameras.new(unit+' view');d.type='ORTHO';d.ortho_scale=size
    c=make('Camera',d,(3,-5,focus+2.1))
    c.rotation_euler=V((-3,5,-2.1)).to_track_quat('-Z','Y').to_euler()
    cams[code]=c
    d=b.data.lights.new(unit+' light','AREA');d.shape='RECTANGLE';d.size=3.28;d.size_y=2.27;d.energy=267;d.color=(.83,.909,1)
    o=make('Light',d,(-.43,-2.03,3.41));o.rotation_euler=V((.43,2.03,focus-3.41)).to_track_quat('-Z','Y').to_euler()
def part(n,p,verts,faces,m,parent=None,bevel=0,angles=(0,0,0)):
    me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();me.materials.append(m)
    o=make(n,me,p,parent);o.rotation_euler=angles
    if bevel:
        w=o.modifiers.new('Fillet','BEVEL');w.width=bevel;w.segments=2
        o.modifiers.new('Weighted','WEIGHTED_NORMAL')
    return o
def box(n,p,d,m,parent=None,bv=.0014,a=(0,0,0)):
    x,y,z=(v/2 for v in d)
    vs=[(a*x,b*y,c*z) for c in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return part(n,p,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,parent,bv,a)
def cy(n,p,r,h,m,axis='z',parent=None,N=32):
    v=[(r*cos(2*pi*i/N),r*sin(2*pi*i/N),z)for z in [-h/2,h/2] for i in range(N)]
    f=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,N+(i+1)%N,i+N) for i in range(N)]
    a={'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}[axis]
    o=part(n,p,v,f,m,parent,0,a)
    for face in list(o.data.polygons)[2:]:face.use_smooth=True
    return o
def strut(n,p,q,x,y,m,par=None):
    a=V(p);v=V(q)-a
    return box(n,a+v*.5,(x,y,v.length),m,par,.0009,v.to_track_quat('Z','Y').to_euler())
def studs(px,py,pz,w,d,m=bright,r=.009):
    for x in [-1,1]:
        for y in [-1,1]:cy('Fixing',(px+x*w/2,py+y*d/2,pz),r,.008,m,'z',N=6)
def plate():
    box('Base',(0,.042,.021),(1.568,.724,.042),graphite,bv=.009)
    for x in [-.61,-.22,.22,.61]:
        box('Support',(x,.031,.079),(.235,.496,.074),iron,bv=.006)
        studs(x,.031,.116,.178,.408)
    box('Cross rail',(0,.051,.101),(1.516,.238,.03),iron)
def seats(ex):
    k=ex+'A'
    with b.data.libraries.load(str(DEPT['04']/data[k]['file']),link=False) as (src,dst):dst.collections=list(src.collections)
    src=dst.collections[0]
    carriage=next(o for o in src.all_objects if 'seat carriage' in o.name)
    for o in [carriage,*list(carriage.children_recursive)]:section.objects.link(o)
    carriage.parent=root
    carriage.name=unit+' · Carriage'
    anchors[carriage.name]=(carriage,unit,'seats','Seat group')
    # The working deck remains visible when the upholstery is hidden.
    upper=group('Moving platen',(0,0,.237))
    for o in list(carriage.children):
        if 'Carrier' in o.name:o.parent=upper
    for x in (-.59,.59):box('Bracket',(x,.05,.033),(.107,.179,.016),bright,upper)
    return upper,carriage
# T1. The left crank drives a guided Scotch yoke. The shaft runs along local Y.
init('T1','Roll',-5.9,.58,3.08)
plate()
drive,seat1=seats('T1')
for y in [-.109,.288]:
    box('Foot',(0,y,.148),(.235,.073,.064),graphite)
    box('Bearing web',(0,y,.202),(.15,.061,.115),iron)
    cy('Bearing housing',(0,y,.237),.067,.08,darkgreen,'y')
    cy('Journal',(0,y,.237),.052,.087,bright,'y')
cy('Roll axis',(0,.09,.237),.038,.583,graphite,'y',drive)
cy('End cap',(0,-.204,.237),.039,.008,white,'y',drive)
box('Index',(0,-.211,.019),(.006,.005,.029),red,drive)
for x in (-.49,.49):
    box('Link plate',(x,.002,.042),(.045,.158,.039),iron,drive)
    cy('Floating journal',(x,.005,0),.014,.10,yellow,'y',drive)
    for y in (-.058,.074):box('Cheek',(x,y,.015),(.042,.014,.052),white,drive)
# One motor, moving the left side only. Face view leaves slot and pin visible.
cy('Reducer',(-.49,.118,.172),.053,.177,graphite,'y')
cy('Gear case',(-.49,.037,.172),.054,.03,iron,'y')
for i in range(9):cy('Fin',(-.49,.155+i*.011,.172),.042,.006,iron,'y')
cy('Brake',(-.49,.248,.172),.04,.034,deep,'y')
crank=group('Eccentric 20',(-.49,.002,.172))
cy('Crank disc',(0,0,0),.042,.028,deep,'y',crank)
box('Crank',(.011,-.016,0),(.03,.011,.015),red,crank)
cy('Crank pin',(.020,-.046,0),.0078,.065,red,'y',crank)
cy('Pin cap',(.020,-.084,0),.009,.008,yellow,'y',crank)
cy('Center dot',(0,-.019,0),.005,.012,white,'y',crank,N=12)
yoke=group('Cross slot',(-.49,-.049,.172))
for sign in [-1,1]:
    box('Slot edge',(0,0,sign*.0135),(.081,.027,.010),green,yoke)
    box('Return',(sign*.035,0,0),(.011,.027,.022),green,yoke)
    box('Cheek',(sign*.026,0,.032),(.011,.021,.032),green,yoke)
    box('Guide',(-.49+sign*.049,-.049,.172),(.013,.034,.093),iron)
box('Equalizer',(0,0,.053),(.066,.024,.013),green,yoke)
box('Microfloat',(0,.022,.065),(.036,.067,.019),darkgreen,yoke)
cy('Push rod eye',(0,-.001,.065),.011,.031,green,'y',yoke)
cy('Slide pin',(0,-.022,.065),.006,.021,yellow,'y',yoke)
cy('Damping guide',(.49,.006,.157),.036,.084,darkgreen)
cy('Lower seal',(.49,.006,.196),.039,.01,iron)
passive=group('Passive return',(.49,.006,.237))
cy('Plunger',(0,0,-.044),.018,.077,bright,'z',passive)
cy('Return bearing',(0,0,0),.024,.071,green,'y',passive)
for j in (-1,1):
    box('Envelope marker',(j*.708,-.014,.161),(.053,.064,.088),iron)
    box('End buffer',(j*.708,-.014,.213),(.05,.064,.019),shadow)
# T2. Motor, single moving stage, guide posts, independent retention envelopes.
init('T2','Heave',-3.65,.58,3.14)
plate()
platen,seat2=seats('T2')
cy('Column base',(0,.089,.179),.092,.126,deep)
for z in [.124,.209,.238]:cy('Collar',(0,.089,z),.099,.012,iron)
box('Right angle housing',(0,.113,.145),(.225,.141,.057),deep)
cy('Motor',(.195,.115,.156),.038,.181,red,'x')
for j in range(7):cy('Cooling',(.134+j*.019,.115,.156),.043,.005,deep,'x')
cy('Holding brake',(.297,.115,.156),.04,.031,yellow,'x')
lift=group('Single rising stage',(0,.089,.237))
cy('Thrust tube',(0,0,-.029),.056,.119,red,'z',lift)
cy('Thrust cap',(0,0,.031),.082,.018,yellow,'z',lift)
for sign in [-1,1]:
    x=.59*sign
    box('Linear guide',(x,.087,.176),(.13,.153,.12),darkgreen)
    cy('Gland',(x,.086,.238),.066,.015,green)
    cy('Guide',(x,.086,-.029),.038,.127,bright,'z',platen)
    box('Guide cap',(x,.083,.021),(.161,.159,.025),green,platen)
    box('Catch case',(x,-.034,.178),(.092,.064,.123),graphite)
    box('Independent retainer',(x,-.049,.214),(.096,.059,.044),yellow)
    box('Separate holding member',(x,-.024,-.023),(.049,.017,.117),bright,platen)
    box('Upper cleat',(x,-.016,.031),(.091,.054,.016),green,platen)
    cy('Status mark',(x,-.081,.213),.008,.009,shadow,'y')
    box('Survey mark',(x*.747,.011,.176),(.014,.069,.112),iron)
    for i in range(7):box('Scale tick',(x*.747,-.024,.136+i*.013),(.010,.004,.003),white)

def surround(w,h,depth):
    trim=group('Section trim',layer='trim')
    for j in [-1,1]:
        box('Side trim',(j*(w/2-.038),0,h*.5),(.076,depth,.92*h),graphite,trim,bv=.008)
        for z in np.arange(.227,h-.227,.287):
            cy('Flange',(j*(w/2-.038),-.5*depth,z),.012,.023,bright,'y',trim,8)
    box('Sill',(0,0,.166),(w,depth,.291),graphite,trim,bv=.008)
    box('Datum',(0,-depth*.516,.192),(w-.18,.007,.065),iron,trim)
    for i in range(9):
        box('Hazard bar',(-.28+i*.07,-depth*.537,.192),(.029,.009,.066),yellow,trim,a=(0,.23,0))
    return trim
# G1. The sleeve is a flat fabric silhouette; isolated inside the scenic panel.
init('G1','Sleeve',-.94,1.39,5.81)
trim1=surround(2.5,2.78,.194)
box('Header',(0,0,2.691),(2.5,.192,.168),graphite,trim1)
p0=(.28,.041,1.04);p1=(1.12,.041,2.08)
def g1pos(q,y):return (.28+.84*q,y,1.04+1.04*q)
runlen=hypot(.84,1.04)
for dx in (-.043,.043):
    dy=-dx*.84/1.04
    strut('Guide',(.28+dx,.074,1.04+dy),(1.12+dx,.074,2.08+dy),.021,.03,iron)
for dx in (-.024,.024):
    dy=-dx*.84/1.04
    strut('Belt',(.28+dx,.039,1.04+dy),(1.12+dx,.039,2.08+dy),.006,.017,yellow)
pulleys=[]
for j in (0,1):
    wh=group('Sleeve pulley '+str(j),g1pos(j,.038))
    pulleys.append(wh)
    cy('Belt wheel',(0,0,0),.031,.027,deep if j==0 else darkgreen,'y',wh)
    cy('Hub',(0,-.008,0),.013,.026,bright,'y',wh)
    box('Rotation tab',(.018,-.015,0),(.019,.005,.005),yellow,wh)
    cy('End case',g1pos(j,.075),.046,.036,red if not j else iron,'y')
sled=group('Sleeve carriage',p0)
box('Bearing plate',(0,-.035,0),(.139,.013,.115),green,sled,a=(0,atan2(.84,1.04),0))
cy('Pivot',(0,-.055,0),.031,.042,yellow,'y',sled)
with b.data.libraries.load(str(DEPT['04']/data['H7']['file']),link=False) as (src,dst):dst.collections=src.collections[:1]
sil=next(o for o in dst.collections[0].all_objects if not o.parent)
for ob in [sil,*list(sil.children_recursive)]:section.objects.link(ob)
sil.parent=sled;sil.location=(0,-.102,.025);sil.scale=(.77,.119,.958)
for i in range(13):
    box('Slat',(-.914,-.035,.441+.164*i),(.33,.07,.091),iron,trim1,.007,(.34,0,0))
for z in (1.02,2.143):
    box('Edge reading point',(.157+(.906 if z>1.5 else 0),.068,z),(.04,.036,.092),green)
# G3. The end cranks make a translating parallelogram, with the drive on the lower spindle.
init('G3','Blades',2.17,1.402,5.68)
trim3=surround(2.81,2.79,.193)
box('Lintel',(0,0,2.735),(2.81,.192,.11),graphite,trim3)
blades=[]
for j in range(12):
    z=.45+j*.192
    s0=group('Blade '+str(j+1),(0,0,z))
    blades.append(s0)
    box('Slat',(0,0,0),(fins.leaf_width,fins.depth,fins.leaf_height),darkgreen if j%2 else iron,s0,.004)
    box('Fold',(0,-.009,-.079),(2.47,.001,.009),bright,s0,bv=.0001)
    cy('Spindle',(.022,0,0),.010,2.665,graphite,'x',s0,20)
    for sign in [-1,1]:
        cy('Bearing',(1.284*sign,0,z),.027,.029,bright,'x',N=20)
    cy('Cheek',(1.313,0,0),.019,.024,red if not j else green,'x',s0,24)
    angle=-fins.index
    box('Rocker',(1.312,fins.arm/2*cos(angle),fins.arm/2*sin(angle)),(.015,fins.arm+.015,.015),red if not j else green,s0,.004,(angle,0,0))
    cy('Link pin',(1.330,fins.arm*cos(angle),fins.arm*sin(angle)),.0075,.042,yellow,'x',s0,20)
coupled=group('Tie rod',(1.342,.036,.416))
box('Link',(0,0,1.056),(.012,.017,2.143),yellow,coupled)
for i in range(12):
    cy('Eye',(0,0,i*.192),.012,.015,yellow,'x',coupled,N=24)
    cy('Inspection cap',(.008,0,i*.192),.006,.004,graphite,'x',coupled,N=16)
cy('G3 brake case',(-1.34,0,.45),.058,.096,deep,'x')
cy('G3 driven indicator',(-1.382,0,.45),.039,.026,red,'x')
# G6. Two sets of mirrored F/M/N leaves, fixed and moving racks, pinion centres offset inward.
init('G6','Transfer',5.36,1.469,5.84)
trim6=surround(2.54,2.92,.35)
for y in (.122,.004,-.114):box('Guide',(0,y,2.643),(2.385,.065,.023),iron)
Z=2.745
rackdepth=.004
def rack(cx,sign,front=False,parent=None):
    y0=rackdepth+R*(-1 if front else 1)
    y=y0+.011*(-1 if front else 1)
    col=red if front else green
    box('Rack bar',(cx,y,Z),(L,.011,.024),col,parent)
    # The rack pitch points are drawn; tooth form is only an indication.
    center0=.973+rack_offset if front else rack_stop
    for j in range(-32,24):
        d=pin_first+pitch*(j+.5)-center0
        if abs(d)>L*.5-.004:continue
        box('Tooth',(cx+d*sign,y0+.001*(-1 if front else 1),Z),(.0068,.011,.021),col,parent,.0006)
    for j in [-1,1]:
        ty=.103*(-1 if front else 1)
        box('Rail tie',(cx+j*.159,(ty+y)*.5,Z),(.023,abs(ty-y),.03),iron,parent)
        box('Rail riser',(cx+j*.159,ty,Z-.046),(.033,.028,.111),iron,parent)
def toothwheel(wh,sign):
    cy('Pitch disc',(0,0,0),R-.006,.026,yellow,'z',wh,64)
    cy('Core',(0,0,.003),.036,.028,graphite,'z',wh,36)
    cy('Spindle',(0,0,-.014),.014,.074,white,'z',wh,32)
    for j in range(24):
        a=j*pi/12
        box('Tooth',(cos(a)*.057,sin(a)*.057,0),(.011,.0059,.023),yellow,wh,.0007,(0,0,a))
    box('Datum',(.025,0,.018),(.03,.006,.006),red,wh)
for sign in [-1,1]:
    key='Right' if sign>0 else 'Left'
    plates=[]
    for j,(x,y,col) in enumerate([(.943,.122,iron),(.958,.004,darkgreen),(.973,-.114,deep)]):
        leaf=group(key+' '+'FMN'[j],(x*sign,y,0),layer='leaves')
        plates.append(leaf)
        box('Panel',(0,0,1.476),(.39,.072,2.31),col,leaf,.009)
        box('Side pin',(-sign*.16,-.041,1.476),(.049,.022,2.30),graphite,leaf)
        for z in [.48,.94,1.40,1.86,2.32]:
            box('Rib',(0,-.043,z),(.37,.016,.056),iron,leaf)
            for dx in [-.119,.119]:
                cy('Hex',(dx,-.054,z),.012,.018,bright,'y',leaf,6)
        for j0 in range(4):box('Marks',(0,-.043,1.13+j0*.11),(.329,.009,.041),yellow,leaf,.002,(0,sign*.24,0))
    rack(sign*rack_stop,sign)
    near=group(key+' / N carrier',(sign*.973,0,0))
    rack(sign*rack_offset,sign,True,near)
    spine=group(key+' / M carrier',(sign*.958,0,0))
    box('Offset',(sign*gear_offset*.5,.004,Z-.042),(.166,.036,.027),yellow,spine)
    box('Clamp',(0,.004,Z-.058),(.038,.03,.074),darkgreen,spine)
    wh=group(key+' / idler',(sign*gear_offset,.004,Z),spine)
    toothwheel(wh,sign)
    y=.126
    box('Belt clamp',(0,.004+sign*.034,2.839),(.033,.013,.054),red,spine)
    box('Belt link',(0,sign*.017+.004,2.804),(.017,.051,.025),yellow,spine)
    box('Slider post',(0,.004,2.766),(.019,.016,.109),yellow,spine)
    gates[sign]=(plates,near,spine,wh)
# The drive pulleys are behind the plate mechanism in the top band.
wheels=[]
loop=group('Belt and top drive',layer='trim')
for sign in [-1,1]:
    box('Timing belt',(0,.004+sign*.034,2.853),(2.224,.005,.027),shadow,loop)
    wh=group('Drive pulley '+str(sign),(sign*1.112,.004,2.853),layer='trim')
    cy('Positive drive',(0,0,0),.033,.031,red,'z',wh)
    cy('Output shaft',(0,0,.007),.012,.04,bright,'z',wh)
    box('Index',(.023,0,.017),(.016,.004,.003),white,wh)
    wheels.append(wh)
cy('Reducer envelope',(1.112,.004,2.894),.052,.034,deep,'z',loop)
# Only keyframes are stored. Motion across unlike bays is not a shared cue.
def move(o,f,x=None,y=None,z=None):
    if x is not None:o.location.x=x
    if y is not None:o.location.y=y
    if z is not None:o.location.z=z
    o.keyframe_insert(data_path='location',frame=f)
def turn(o,f,axis,a):
    o.rotation_euler[axis]=a;o.keyframe_insert(data_path='rotation_euler',index=axis,frame=f)
samples=[]
for f in range(1,242):
    st=chain((f-1)/24);samples.append(st)
    for o in [seat1,drive]:turn(o,f,1,st['roll'])
    turn(crank,f,1,st['ecc'])
    move(yoke,f,z=.172+st['s'])
    move(passive,f,z=.237-st['s'])
    for o in [seat2,platen,lift]:move(o,f,z=.237+st['heave'])
    move(sled,f,*g1pos(st['sleeve'],.041))
    for o in pulleys:turn(o,f,1,st['sleeve']*runlen/.031)
    for o in blades:turn(o,f,0,st['lam'])
    move(coupled,f,y=st['linkY'],z=.45+st['linkZ'])
    for sg in [-1,1]:
        ls,nn,mm,wh=gates[sg]
        for o in [ls[1],mm]:move(o,f,x=sg*st['M'])
        for o in [ls[2],nn]:move(o,f,x=sg*st['N'])
        turn(wh,f,2,sg*st['rot'])
    for o in wheels:turn(o,f,2,st['phase']*.385/.034)
for a in b.data.actions:
    for la in a.layers:
        for strip in la.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
for f,n in [(1,'REST'),(30,'T1 / T2'),(94,'G3 OPEN'),(112,'G1 TRAVEL'),(143,'G6 CLOSING'),(228,'G6 CLOSED'),(241,'END')]:
    s.timeline_markers.new(n,frame=f)
s.camera=cams['G6'];s.frame_set(49)
s.render.filepath='//study/drive_'
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        vv=area.spaces.active;vv.overlay.show_overlays=False
        vv.region_3d.view_location=(0,0,1.21);vv.region_3d.view_distance=12.4
        vv.region_3d.view_rotation=V((-.153,.992,-.207)).to_track_quat('-Z','Y')
        vv.region_3d.view_perspective='ORTHO'
        vv.shading.color_type='MATERIAL';vv.shading.show_cavity=True;vv.shading.cavity_type='BOTH'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(DEPT['05']/'ST12_机关剖视.blend'),compress=True)
s.frame_set(1);b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
pack={};payload=bytearray();encode=encoder(dg,{},pack,payload)
for ob in s.objects:
    if ob.type not in ['MESH','CURVE','FONT']:continue
    p=ob
    while p and p.name not in anchors:p=p.parent
    assert p,ob
    clusters.setdefault(p.name,[]).append(ob)
for name,(ob,unit,layer,label) in anchors.items():
    if name not in clusters:continue
    encode(name,label,clusters[name],ob)
    if name in pack:pack[name].update(unit=unit,layer=layer)
positions=[]
for f in range(1,242):
    s.frame_set(f);b.context.view_layer.update()
    # Kinematic checks use the evaluated arm, link pin, platen and pitch wheel.
    st=samples[f-1]
    def pos(ob,pt=(0,0,0)):
        return ob.matrix_world@V(pt)-V((offsets[anchors[ob.name][1]],0,0))
    assert abs(pos(crank,(.02,0,0)).z-pos(yoke).z)<.00001
    assert abs(pos(drive,(-.49,0,0)).z-pos(yoke,(0,0,.065)).z)<.00001
    assert abs(pos(drive,(.49,0,0)).z-pos(passive).z)<.00001
    for j in range(12):
        v=pos(blades[j],(1.342,fins.arm*cos(-fins.index),fins.arm*sin(-fins.index)))-pos(coupled,(0,0,j*.192))
        assert v.length<.00001,(j,v)
    assert abs(pos(platen).z-.237-st['heave'])<.00001
    for sg in [-1,1]:
        assert abs(pos(gates[sg][3]).x-sg*st['pin'])<.00001
    poses=[]
    for name in pack:
        o,unit=anchors[name][:2]
        xf=np.array(o.matrix_world,dtype='<f4')
        xf[0,3]-=offsets[unit]
        poses.append(np.copy(xf.T))
    positions.append(poses)
out=BUILD/'machine';out.mkdir(exist_ok=True,parents=True)
(out/'manifest.json').write_text(json.dumps(pack,ensure_ascii=False,indent=2))
(out/'profile.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2))
(out/'geometry.gz').write_bytes(gzip.compress(payload,compresslevel=7,mtime=0))
(out/'poses.gz').write_bytes(gzip.compress(np.array(positions,dtype='<f4').tobytes(),compresslevel=7,mtime=0))
print('VERIFIED',len(s.objects),len(pack),len(payload)//48,'triangles /',len(samples),'steps',flush=True)
