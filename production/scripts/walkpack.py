"""Group an unmodified native ST12 scene for the optional moving eye-point review.
Exports room shells, panels and cast limbs. Detailed acting remains in the POV cuts.
"""
import bpy as b, json, gzip,sys
import math,numpy as np
from math import pi,sin,cos
from mathutils import Vector, Matrix
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT,rooms
from meshstream import encoder
s=b.context.scene;s.frame_set(2040);b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
tmp=BUILD/'walkmesh';tmp.mkdir(exist_ok=True,parents=True)
items=json.loads((DEPT['04']/'inventory.json').read_text())
pack={};output=bytearray();port={};actors={};equipment={}
enc=encoder(dg,{},pack,output)
def load(k,g,r=None,**kwargs):
    enc(k,k,g,r)
    assert k in pack,k
    q=pack[k]
    for j in ['mats','name','root','rig','nominal','tris','min','max']:q.pop(j,None)
    q.update(kwargs)
def belongs(o,pre):
    while o:
        if o.name.startswith(pre):return o
        o=o.parent
    return None
def geom(o):return o.type in ['MESH','CURVE'] and not o.hide_render
def pos(o):
    return o.matrix_world@((Vector(o.bound_box[0])+Vector(o.bound_box[6]))*.5)
def site(x,y,_):
    return 'K' if 4.2<y<5.8 else ('R'+str([1,2,3][(x>4.8)+(x>10.2)] if y<5 else [6,5,4][(x>4.8)+(x>10.2)]))
# Exclude the optical state masks in the survey shot. The actual wings come from the CAD handoff schedule.
fac=defaultdict(list)
def area(prefix):
    return next(c for c in b.data.collections if c.name.startswith('COL-'+prefix))
for col in [area('01 Architecture'),area('02 Pipework')]:
    for o in col.all_objects:
        if not geom(o):continue
        if belongs(o,'Acoustic portal optical state'):continue
        e=belongs(o,'Free outward swing')
        if e and e.name.split()[-1] in ('E1','E6'):continue
        tag=site(*pos(o))
        fac['frame/'+tag].append(o)
for a,g in fac.items():load(a,g)
for k,it in items.items():
    if it['room']=='CAST':
        if k=='L0':continue
        r=next(o for o in s.objects if o.type=='ARMATURE' and o.get('id')==k)
        groups=defaultdict(list)
        for o in r.children_recursive:
            if not geom(o):continue
            a=o
            while a.parent!=r:a=a.parent
            bone=a.parent_bone
            grp='body'
            if bone.startswith(('thigh','shin','foot')):grp='thigh.'+bone[-1]
            if bone.startswith(('upperarm','forearm','palm')):grp=bone
            if bone=='head':grp='head'
            groups[grp].append(o)
        acts={}
        for part,objs in groups.items():
            root=[0,0,0] if part=='body' else list(r.data.bones[part].head_local[:])
            name=k+':'+part
            load(name,objs,r)
            acts[part]=[name,root,list(r.data.bones[part].tail_local[:]) if part!='body' else [0,0,0]]
        assert len(acts)==10,(k,acts.keys())
        actors[k]=acts
        continue
    if k in ['H1','H2','H3','H4','H5','H8','H14']:continue
    r=b.data.objects['ITEM-'+k]
    gr=next(c for c in r.users_collection if c.name.startswith('COL-'))
    objects=[o for o in gr.all_objects if geom(o)]
    if k in ('G3','G6','P14','P22','P16','T1A','T1B','T2A','T2B'):
        keep=[];special=defaultdict(list)
        for o in objects:
            if k=='G3' and o.name.startswith('GEO-Louver'):
                special[k+'/'+str(round(o.location.z*1000))].append(o)
            elif k=='G6' and belongs(o,'Fold '):
                q=belongs(o,'Fold ');sign,i=q.name.split()[1:];special[k+'/'+sign+'/'+i].append(o)
            elif k in ('P14','P22') and o.name.startswith('GEO-Picture tube'):
                special[k+'/screen'].append(o)
            elif k=='P16' and ('Spool arm' in o.name or 'Spool centre' in o.name):
                special[k+('/1' if o.location.x>0 else '/-1')].append(o)
            elif k.startswith('T') and belongs(o,k+' · seat carriage'):special[k+'/top'].append(o)
            else:keep.append(o)
        for part,g in special.items():
            root=g[0] if k in ('G3','P14','P22') else (belongs(g[0],'Fold ') if k=='G6' else r)
            load(part,g,root)
            if k in ('P14','P22'):
                port[k]=dict(dim=list(g[0].dimensions),pos=pack[part]['matrix'])
        objects=keep
    if objects:load(k,objects,r)
    elif k.startswith('H'):print('omitted marker',k)
expected={'G3':12,'G6':6,'P16':2,'P14':1,'P22':1,'T1A':1,'T1B':1,'T2A':1,'T2B':1}
for k,num in expected.items():
    assert sum(g.startswith(k+'/') for g in pack)==num,(k,num)
for i in range(6):
    f=2161+96*i;s.frame_set(f);b.context.view_layer.update()
    rr=b.data.objects['K backcloth R'+str(i+1)]
    assert abs(rr.scale.x-1)<.01
    load('set/R'+str(i+1),rr.children_recursive,rr)
# A shaft strip tiling the back of each viewing window. It never obstructs the crossing.
for sign,key,frame in [(1,'G2',247),(-1,'G5',971)]:
    s.frame_set(frame);b.context.view_layer.update()
    origin=b.data.objects['Moving shaft '+str(sign)]
    for j,g in enumerate(sorted(origin.children,key=lambda a:a.name)):
        assert g.name.startswith('Strip ')
        load('slide/'+key+'/'+str(j),g.children_recursive,g)
s.frame_set(2400);b.context.view_layer.update()
load('ceiling',list(area('08 Ceiling').objects)+[o for o in area('02 Pipework').objects if any(w in o.name for w in ['joist','K cable'])])
# Generic objects for the space review. Body rings reference eye height rather than the top of the skull.
def surface(n,c):
    a=b.data.materials.new(n);a.diffuse_color=(*(v/255 for v in bytes.fromhex(c)),1)
    a.roughness=.76
    return a
grey=surface('Grey','272f33');navy=surface('Parka','172a2f');ink=surface('Boots','090c10');rust=surface('Hood edge','563724')
plain=surface('Dull','ffffff');skin=surface('Contact','665347')
def add(v,faces,m,sm=False):
    me=b.data.meshes.new('Fit');me.from_pydata(v,[],faces);me.update();me.materials.append(m)
    if sm:
        for i in me.polygons:i.use_smooth=True
    o=b.data.objects.new('Fit',me);s.collection.objects.link(o);return o
def box():
    return add([(x,y,z) for z in (-.5,.5) for x,y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],plain)
def sweep(profile,m,x=0,y=0,n=16):
    v=[];q=[]
    for j,(h,r,d,*offset) in enumerate(profile):
        for i in range(n):
            a=2*pi*i/n
            v.append((x+cos(a)*r,y+sin(a)*d+(offset[0]if offset else 0),h))
            if j:
                k=j*n+i;u=j*n+(i+1)%n
                q.append((k-n,u-n,u,k))
    q.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    return add(v,q,m,True)
unit=box()
torso=[sweep([(-.775,.151,.096),(-.69,.176,.119),(-.57,.151,.119),(-.34,.194,.126),(-.268,.21,.126),(-.213,.163,.095),(-.171,.106,.091)],navy),
       sweep([(-.248,.141,.13,.042),(-.204,.151,.134,.041),(-.161,.126,.128,.03),(-.142,.091,.11,.031)],grey),
       sweep([(-.176,.11,.094,.012),(-.151,.126,.113,.012),(-.123,.114,.106,.012)],rust),
       sweep([(-.17,.068,.087),(-.128,.087,.093,-.019),(-.038,.094,.103,-.018),(.035,.095,.097),(.098,.07,.084)],skin),
       sweep([(-.106,.082,.061,.046),(-.043,.105,.085,.028),(.036,.104,.119),(.072,.096,.112),(.124,.066,.081),(.135,.016,.024)],ink)]
feet=[];knees=[]
for d in [-1,1]:
    torso+= [sweep([(-.704,.04,.051,-.081),(-.614,.051,.062,-.034),(-.463,.062,.082),(-.31,.073,.083),(-.266,.069,.052),(-.245,.042,.043)],navy,d*.165),
             sweep([(-.766,.038,.043),(-.71,.045,.05),(-.66,.041,.033)],ink,d*.173,-.081)]
    feet+= [sweep([(.075,.052,.065),(.16,.06,.065),(.414,.067,.081),(.458,.065,.078),(.721,.08,.097),(.853,.08,.099)],grey,d*.087),
            sweep([(.003,.062,.129,-.041),(.057,.072,.133,-.047),(.109,.062,.084),(.164,.063,.067)],ink,d*.087)]
    knees+= [sweep([(.111,.05,.054),(.25,.067,.069),(.515,.079,.088),(.58,.079,.09)],grey,d*.092,-.315),
             sweep([(.497,.083,.164),(.531,.088,.24),(.61,.087,.234),(.66,.073,.16)],grey,d*.092,-.158),
             sweep([(.056,.062,.13,-.041),(.129,.075,.134,-.042),(.19,.061,.067)],ink,d*.092,-.313)]
b.context.view_layer.update()
for name,objs in [('cube',[unit]),('coat',torso),('feet',feet),('knees',knees)]:load(name,objs)
assert all(pack[k]['total']%3==0 for k in pack)
(tmp/'groups.json').write_text(json.dumps(dict(parts=pack,actors=actors,tubes=port),ensure_ascii=False))
(tmp/'data.gz').write_bytes(gzip.compress(output,compresslevel=5,mtime=0))
print('Eye review',len(pack),'groups',len(output)//48,'triangles',len(output),'bytes',flush=True)

