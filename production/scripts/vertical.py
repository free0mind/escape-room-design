"""Portrait promo photographed on the original three mini-sets plus the deck and ward.
Called by inserts.py -- portrait. 624 frames of photography at 24 fps. The final
four seconds of hand-set typography are generated separately by tease.py.
"""
import bpy as b
import math,sys
from math import sin,cos,pi,radians,sqrt,exp
from mathutils import Vector as V
from plan import DEPT,BUILD

def linear(o):
    for lay in o.animation_data.action.layers:
        for strip in lay.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'

def compose(src):
    s=src['s']
    coll,asset,add,block,lamp,mesh,mat,lens,val,aim=(src[k] for k in 'coll asset add block lamp mesh mat lens val aim'.split())
    zinc,petrol,light,shadow,grain,amber,black,cold,warm,cream=(src[k] for k in 'zinc petrol light shadow grain amber black cold warm cream'.split())
    tin,op,rim,surf=(src[k] for k in 'tin op rim surf'.split())
    s.timeline_markers.clear()
    for o in list(s.objects):
        if o.type=='CAMERA' or o.name.startswith('Focus / '):
            b.data.objects.remove(o,do_unlink=True)
    s.name='ST12 · Test transmission'
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.frame_end=624
    s['timeline']='01 P16 · 1—96 / 02 H2 · 97—192 / 03 P18 · 193—288 / 04 P26 · 289—432 / 05 M1 · 433—528 / 06 M1 · 529—624'
    s['source']='Promotional photography. The spaces here are arranged for close-ups, distinct from the venue layout.'
    for obj in [surf.data.shape_keys,*[o for o in s.objects if o.name.startswith('Droplet')]]:
        for layer in obj.animation_data.action.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:
                            k.co.x-=68
                            k.handle_left.x-=68;k.handle_right.x-=68
                        fc.update()
    # Reduce spill on paper and preserve the single warm sweep over the key.
    for o in s.objects:
        if o.type=='LIGHT' and 7<o.location.x<13:o.data.energy*=.232
    # Fine practical elements, entirely within the editorial scene.
    def cyl(n,p,r,d,m,axis='y'):
        q=40
        v=[(r*cos(a*2*pi/q),r*sin(a*2*pi/q),j*d/2) for j in [-1,1] for a in range(q)]
        f=[(a,(a+1)%q,q+(a+1)%q,q+a) for a in range(q)]+[tuple(range(q-1,-1,-1)),tuple(range(q,2*q))]
        o=mesh(n,v,f,m,p)
        for a in o.data.polygons[:q]:a.use_smooth=True
        if axis=='y':o.rotation_euler.x=pi/2
        if axis=='x':o.rotation_euler.y=pi/2
        mod=o.modifiers.new('Fillet','BEVEL');mod.width=min(.002,r/5,d/6);mod.segments=2
        return o
    def stage(k):
        src['section']=coll(k)
        return src['section']
    def camera(n,f,mm,fstop,key,tilt=0.):
        def at(u):return (x+u[0],*u[1:])
        c,r=lens(n,f,mm,at(key[0][3]),fstop)
        for df,p,target,focus in key:
            aim(c,at(p),at(target),df+f)
            c.rotation_euler.rotate_axis('Z',radians(tilt));c.keyframe_insert(data_path='rotation_euler',frame=df+f)
            val(r,'location',df+f,at(focus))
        return c
    # 01 · P16 open reel / two spools and the guide rollers. 470 mm of tape per second.
    x=30.
    section=stage('04 · Last transmission')
    deck=asset('P16',(x,0,0))
    b.context.view_layer.update()
    for o in section.all_objects:
        if 'Mag tape' in o.name:o.hide_render=o.hide_viewport=True
    brass=mat('Guide / brass',(.392,.231,.115),.242,.845,True)
    oxide=mat('Iron oxide coating',(.137,.068,.046),.338,.508,True)
    slot=mat('Reel aperture',(.008,.011,.012),.582,.24)
    for sign in [-1,1]:
        cx=x+.237*1.34*sign;z=1.9*.769
        motor=add('P16 / capstan %s'%sign,None,(cx,-.299,z))
        motor.empty_display_size=.03
        b.context.view_layer.update()
        def couple(o,motor):
            b.context.view_layer.update()
            matx=o.matrix_world.copy();o.parent=motor;o.matrix_world=matx
        rollers=[o for o in list(section.all_objects) if any(t in o.name for t in ['Reel rim','Spool centre','Spool arm','Tape roll']) and ((o.matrix_world@((V(o.bound_box[0])+V(o.bound_box[6]))*.5)).x-x)*sign>0]
        assert len(rollers)==6,[(o.name,tuple(o.matrix_world.translation)) for o in rollers]
        for o in rollers:couple(o,motor)
        couple(cyl('Enamel insert',(cx,-.325,z),.044,.014,shadow),motor)
        couple(cyl('Cut brass hub',(cx,-.343,z),.022,.026,brass),motor)
        couple(block('Keyway',(cx,-.356,z),(.026,.002,.004),slot,.0008),motor)
        for i in range(6):
            a=i*pi/3
            couple(cyl('Lock',(cx+.051*cos(a),-.322,z+.051*sin(a)),.004,.006,slot),motor)
        for i in range(3):
            a=i*pi*2/3
            for r in [.085,.207]:
                couple(cyl('Index stud',(cx+r*cos(a),-.322,z+r*sin(a)),.006,.009,brass),motor)
        couple(block('Alignment mark',(cx+.245,-.31,z),(.034,.012,.021),amber,.002),motor)
        val(motor,'rotation_euler',1,(0,-1.68-.84*sign,0))
        val(motor,'rotation_euler',96,(0,-1.68-.84*sign-.47*95/24/.24656,0))
        linear(motor)
        # A common external tangent for the two circular rolls.
        rr=.24656;r=.029;gx=x+sign*.237;gz=1.048
        delta=V((gx-cx,0,gz-z));u=delta.normalized();k=(rr-r)/delta.length
        n=u*k+V((-u.z,0,u.x))*sqrt(1.-k*k)*sign
        a=V((cx,-.27,z))+n*rr;b2=V((gx,-.27,gz))+n*r
        st=block('Running tape',(a+b2)/2,((b2-a).length,.03,.004),oxide)
        st.rotation_euler.y=-math.atan2((b2-a).z,(b2-a).x)
        cyl('Guide',(gx,-.271,gz),r,.073,zinc)
        cyl('Guide hub',(gx,-.313,gz),.014,.014,brass)
    block('Across heads',(x,-.269,1.019),(.482,.032,.004),oxide)
    for i in range(24):
        block('Level scale',(x-.411+.035*i,-.253,.838),(.004,.016,.012 if i%4 else .038),light)
    for i in range(7):
        ca=cyl('Selector',(x-.456+.156*i,-.284,.45),.061,.081,grain)
        block('Selector notch',(ca.location.x,-.326,.478),(.005,.002,.04),light)
    d1=lamp('Through the shutter',(x+.742,-.48,1.76),(x+.168,-.296,1.356),cold,6.3,.089,.94)
    d2=lamp('Red leader',(x-.694,-.53,1.57),(x-.22,-.28,1.44),warm,4.5,.093,.691)
    lamp('Monitor',(x-.29,-1.55,1.88),(x-.29,0,1.596),(.45,.795,.895),3.45,.306,.116)
    for f,j in [(1,.08),(10,2.7),(12,.47),(15,6.66),(62,5.8),(90,1.3),(96,.32)]:val(d1.data,'energy',f,j)
    first=camera('01 · P16 / 47',1,52,3.8,[
        (0,(-.769,-.735,1.356),(-.32,-.288,1.443),(-.319,-.331,1.462)),
        (50,(-.462,-1.102,1.245),(-.212,-.281,1.382),(-.315,-.315,1.457)),
        (95,(.082,-1.53,1.167),(-.056,-.28,1.265),(-.136,-.316,1.133))],-9)
    # 02 · H2 / two empty bands under the lamp.
    x=10.
    stage('05 · The key')
    ray=lamp('Torch',(x-.37,-.417,.242),(x-.126,-.155,.012),(1,.547,.28),1.46,.147,.019)
    for f,z in [(97,.28),(119,.57),(139,.76),(153,.86),(187,.12)]:val(ray.data,'energy',f,z)
    for f,t in [(97,(-.38,-.42,.16)),(145,(-.22,-.47,.22)),(192,(.179,-.351,.26))]:
        aim(ray,(x+t[0],*t[1:]),(x-.094,-.171,.014),f)
    camera('02 · H2 / 02',97,60,6.8,[
        (0,(-.273,-.318,.277),(-.121,-.183,.005),(-.148,-.198,.009)),
        (60,(-.103,-.41,.406),(-.044,-.125,.019),(-.03,-.148,.009)),
        (95,(.001,-.452,.525),(-.01,-.089,.017),(.014,-.04,.006))],18)

    # 03 · The empty ward. A loose hem and seams drop over the foot of the bed.
    x=40.
    room=stage('06 · The ward')
    asset('P18',(x,0,0))
    asset('P19',(x-1.34,.26,0))
    ward=mat('Ward ceramic',(.117,.227,.196),.42,.26,True)
    wash=mat('Scrubbed enamel',(.213,.303,.266),.29,.32,True)
    wool=mat('Grey drill',(.128,.15,.134),.849,.013,True)
    stripe=mat('Old red twill',(.343,.044,.013),.694,.062,True)
    linen=mat('Pillow weave',(.346,.401,.41),.9,.004,True)
    for o in list(room.all_objects):
        if 'Pillow' in o.name:o.data.materials[0]=linen
        if 'Ticking' in o.name:o.data.materials[0]=wash
        if 'Bed rail' in o.name and o.type=='MESH':o.data.materials[0]=zinc
    block('Tile backing',(x-1.742,0,1.133),(.052,4.4,3.57),black)
    for j in range(15):
        for k in range(11):
            block('Tile',(x-1.709,(j-7)*.26,k*.255+.105),(.032,.256,.251),ward if (j*21+k)%9 else petrol,.003)
    for i in [-1,1]:
        cyl('Riser',(x-1.583,i*.718,1.4),.038,2.88,zinc,'z')
        for z in [.38,.582,1.124,2.14]:cyl('Clamp',(x-1.583,i*.718,z),.054,.072,grain,'z')
    for i in range(4):cyl('Heating pipe',(x-1.57,0,1.003+i*.085),.017,1.303,shadow)
    for i in range(15):
        block('Service grille',(x-1.68,0,1.479+i*.038),(.06,1.305,.016),zinc,.003)
    block('Floor',(x,0,-.05),(4.21,5,.1),petrol)
    block('Outer wall',(x,1.643,1.045),(4.2,.083,3.66),black)
    # Catenary falloff across the middle, rolled hem curled back at the free edge.
    v=[];fs=[];rows=84;cols=105
    for j in range(rows):
        u=j/(rows-1)
        for i in range(cols):
            t=i/(cols-1)
            ex=-.349+.031*cos(t*9-.7)+1.281*u+.017*sin(u*29+t*10)
            ey=-.701+1.103*t+.004*cos((t-.45)*16+u*22)
            fall=min(0,ey+.436);co=sin(21*u+3*t)**8
            ez=.684+.019*co+.007*sin(u*42+t*9)+.016*cos(t*22+u*8)+.009*cos(t*12-u*14)+fall*.946+.015*exp(-u*83)
            ey-=fall*.863+.004*cos(t*32+u*16)
            if fall<-.014:ey-=.007*cos(u*49)
            v.append((ex,ey,ez))
            if j and i:
                a=j*cols+i;fs.append((a-cols-1,a-1,a,a-cols))
    cloth=mesh('Faded blanket',v,fs,wool,(x,0,0))
    cloth.data.materials.append(stripe)
    for i,a in enumerate(cloth.data.polygons):
        a.use_smooth=True
        if (i//(cols-1)) in (3,5,6,7) or (i%(cols-1)) in (2,4,5):a.material_index=1
    md=cloth.modifiers.new('Piping','SOLIDIFY');md.thickness=.005
    # The ceiling fan intermittently cuts across the blue strip.
    wardstrip=lamp('Ward window',(x-.872,.986,1.602),(x-.53,0,.814),cold,10.48,.134,.74)
    night=lamp('Flash',(x-.465,-1.168,1.013),(x-.854,-.421,.874),warm,2.91,.07,.335)
    lamp('Transom',(x-1.36,-.61,2.53),(x-1.669,.014,1.22),(.35,.73,.91),6.76,.19,.72)
    for f,k in [(193,5.2),(207,16.6),(235,7.6),(258,1.761),(267,20),(274,8),(280,.43),(288,.27)]:val(wardstrip.data,'energy',f,k)
    for f,k in [(193,.16),(246,1.91),(260,1.62),(274,2.74),(278,.32),(288,.01)]:val(night.data,'energy',f,k)
    for i in range(6):
        o=block('Shutter',(x-1.73+.28*i,.724,1.29),(.079,.024,.895),shadow)
        for f,du in [(193,0),(288,.61)]:
            val(o,'location',f,(x-1.73+.28*i+du,.724,1.29))
            val(o,'rotation_euler',f,(0,-.25-du*.14,.37))
    camera('03 · P18 / 1990',193,44,2.75,[
        (0,(1.626,-.412,1.108),(-.44,-.069,.863),(.586,-.331,.775)),
        (43,(1.209,-.481,1.274),(-.454,-.116,.876),(-.482,-.161,.702)),
        (95,(.684,-.695,1.408),(-.614,-.11,.854),(-.768,-.009,.79))],3)
    # 04 · The storm falls. Frame 289 is the original shot's frame 357.
    x=20.
    stage('07 · Under the sand')
    camera('04 · P26 / 12',289,59,7.24,[
        (0,(-.235,-.415,.341),(-.046,.029,.124),(-.044,.041,.116)),
        (54,(-.054,-.366,.487),(-.012,.01,.117),(-.011,.016,.116)),
        (105,(.079,-.299,.619),(.017,.012,.094),(-.002,.011,.116)),
        (143,(.141,-.273,.739),(.021,.017,.123),(-.015,0,.116))],-7)
    # 05/06 · The mark on the chest precedes the outline of the can.
    x=0.
    stage('08 · Wax and aluminium')
    tin.animation_data_clear();rim.data.animation_data_clear()
    # Stitching and hardened streaks are placed in the original suit's bone space.
    patch=next(o for o in s.objects if o.name.startswith('GEO-Medical patch'))
    mount=patch.parent
    label=mat('Oilskin number',(.546,.421,.275),.684,.092,True)
    patch.data.materials[0]=label
    thread=mat('Waxed floss',(.224,.077,.029),.569,.076,True)
    canvas=mat('Railway duck',(.076,.096,.101),.531,.302,True)
    seep=mat('Amber under wax',(.102,.046,.013),.489,.073,True)
    wet=mat('Resin',(.216,.129,.062),.277,.073)
    # A ray against the original, non-planar cloth at each vertex keeps the marks
    # attached. The wet part is thicker at the bottom and leaves an uneven dry tide line.
    from mathutils.bvhtree import BVHTree
    body=next(o for o in mount.children if 'Torso' in o.name)
    cloth_tree=BVHTree.FromPolygons([q.co for q in body.data.vertices],[q.vertices[:] for q in body.data.polygons])
    def adhere(tid,x0,z0,w,L):
        phi=tid*3.491
        for skirt in [1,0]:
            vv=[];ff=[];n=61;r=15
            for i in range(n):
                t=i/(n-1)
                pz=z0-L*t
                a=x0+.0017*cos(16*t+phi)+.00031*sin(43*t+phi)+.00078*sin(25*t+phi)
                falloff=(sin(t*pi)**.29)
                h=falloff*w*(.343+.886*exp(-t*9)+.103*cos(11*t+phi)+.035*sin(56*t+phi)+.83*exp(-((t-.946)/.056)**2))
                if skirt:h=h*1.86+falloff*(.002+.00091*cos(104*t+phi))
                for j in range(r):
                    u=(j/(r-1)-.5)*2
                    px=a+h*u;z=pz+.0006*sin(u*6+t*11+phi)
                    pt=cloth_tree.ray_cast((px,-.42,z),(0,1,0))[0]
                    if pt is None:raise AssertionError((px,z))
                    dy=.00021 if skirt else .00038+h*.62*max(0,1-u*u)**.6
                    vv.append((px,pt.y-dy,z))
                    if i and j:
                        v=i*r+j;ff.append((v-r-1,v-1,v,v-r))
            o=mesh(('Discolouration ' if skirt else 'Rivulet ')+str(tid),vv,ff,seep if skirt else wet)
            o.parent=mount
            for pol in o.data.polygons:pol.use_smooth=True
    for tid,(px,pz,w,L) in enumerate([(-.084,1.642,.0061,.098),(-.061,1.672,.009,.131),(-.048,1.664,.004,.059),(-.029,1.673,.009,.183),(-.022,1.643,.0036,.134),(-.036,1.614,.005,.07),(-.007,1.656,.005,.066),(.025,1.669,.012,.157),(.037,1.64,.005,.067),(.061,1.668,.004,.127),(.077,1.608,.004,.082),(-.104,1.559,.008,.076),(-.066,1.545,.0036,.074),(-.054,1.478,.005,.031)]):
        adhere(tid,px,pz,w,L)
    for o in list(mount.children):
        if '12-08' in o.name:
            o.location.y=-.1851;o.data.materials[0]=shadow
        elif 'Torso' in o.name:o.data.materials[0]=canvas
        elif 'Seep mark' in o.name:
            o.hide_render=o.hide_viewport=True
    # Raised border and the seam around the patched cloth.
    block('Surround',(.013,-.1732,1.706),(.179,.0189,.095),shadow,.004).parent=mount
    for side in [-1,1]:
        for i in range(19):
            o=block('Stitch',(-.06+i*.00805,-.18455,1.706+side*.038),(.0047,.0012,.00137),thread,.00052)
            o.parent=mount;o.rotation_euler.y=.12*sin(i*.43)
        for i in range(9):
            o=block('Stitch',(.013+side*.078,-.1846,1.672+i*.00832),(.00141,.00124,.0047),thread,.00052)
            o.parent=mount;o.rotation_euler.y=.091*cos(i*.53)
    # Rubber sleeves remain as authored in the master.
    flood=lamp('Sweep',(-.26,-.504,1.45),(-.042,-.169,1.45),(.733,.815,.737),1.56,.189,.026)
    for f,pt,level in [(433,(-.3,-.445,1.312),.19),(457,(-.186,-.535,1.543),.74),(487,(.056,-.596,1.689),1.904),(506,(.28,-.443,1.892),1.61),(524,(.37,-.412,2.143),.13),(528,(.44,-.374,2.24),0)]:
        aim(flood,pt,(-.048,-.156,pt[2]),f);val(flood.data,'energy',f,level)
    edge=lamp('The patrol',(-.779,-.659,1.61),(0,-.144,1.74),(.504,.832,.943),3.13,.018,.411)
    for f,z,rot in [(433,.014,-8),(486,-.002,-16),(511,.006,-11),(529,0,-12),(578,-.014,-21),(597,-.004,-4),(624,.011,5)]:
        val(tin,'location',f,(0,0,z));val(tin,'rotation_euler',f,(0,0,radians(rot)))
    for f,q in [(433,.27),(479,1.04),(506,2.31),(520,.14),(529,1.32),(576,2.5),(591,11.71),(602,8.13),(616,.18),(624,0)]:val(rim.data,'energy',f,q)
    for f,q in [(433,.27),(482,2.3),(505,1.41),(521,0),(624,0)]:val(edge.data,'energy',f,q)
    blue=src['blue']
    for f,q in [(433,3.41),(470,2.57),(523,.36),(529,6.63),(580,9),(618,3.12),(624,.073)]:val(blue.data,'energy',f,q)
    camera('05 · 12-08',433,61,4.5,[
        (0,(-.514,-.593,1.342),(-.108,-.127,1.461),(-.13,-.119,1.469)),
        (52,(-.203,-.698,1.493),(-.032,-.134,1.68),(-.052,-.176,1.68)),
        (95,(.171,-.839,1.679),(-.032,-.131,1.852),(-.038,-.156,1.964))],-4)
    camera('06 · 500 mm',529,48,4.9,[
        (0,(-.481,-1.598,1.65),(-.004,-.013,2.078),(-.034,-.143,2.048)),
        (55,(-.052,-1.084,1.886),(-.031,-.041,2.204),(-.018,-.16,2.141)),
        (75,(.042,-.969,1.954),(-.022,-.036,2.253),(.006,-.159,2.193)),
        (95,(.199,-.802,1.993),(-.006,-.036,2.245),(.016,-.153,2.202))])
    s.camera=first;s.frame_set(37)
    b.context.view_layer.update()
    s.render.filepath='//frames/portrait_'
    p=(BUILD/'portraitQC.blend') if 'proof' in sys.argv else (DEPT['04']/'ST12_竖版预告.blend')
    b.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    print('PORTRAIT END',len(s.objects),p.name,flush=True)
