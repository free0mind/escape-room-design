"""Tailor the hidden upper trouser rings to the inside of the civilian coats.

All coordinates are local to the rig, in metres. Keep the cloth opening, the
exposed lower legs, UV layout, bone positions and joint assignments unchanged.
Projection tests use the true folded coat around the waist, not a box.
"""
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROLES='VNG'
def eased(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)

def regions(obj,tag):
    mesh=obj.data
    hips=obj.vertex_groups['hips'].index
    by_bone={obj.vertex_groups[name].index for name in ('hips','thigh.L','thigh.R')}
    coat={'N':'wine','V':'coat','G':'visitorCoat'}[tag]
    leg='pant' if tag=='V' else 'jean'
    names=[m.name.removeprefix('MAT-').split('.')[0] for m in mesh.materials]
    mats=set(i for i,a in enumerate(names) if a==leg)
    outer=set(i for i,a in enumerate(names) if a==coat)
    assert mats and outer,(obj.name,coat,leg,names[:6])
    weight={v.index:v.groups[0].group for v in mesh.vertices if v.groups and v.groups[0].group in by_bone}
    denim=set()
    shell=[]
    for f in mesh.polygons:
        if f.vertices[0] not in weight:continue
        if f.material_index in mats:denim.update(f.vertices)
        elif f.material_index in outer and weight[f.vertices[0]]==hips:shell.append(tuple(f.vertices))
    assert shell and denim
    # The two pocket flaps are separate, much smaller pieces.
    edge={}
    for pts in shell:
        for i in pts:edge.setdefault(i,set()).update(pts)
    unseen=set(edge)
    islands=[]
    while unseen:
        a=unseen.pop();found={a};q=[a]
        while q:
            i=q.pop()
            for j in edge[i]&unseen:q.append(j);found.add(j);unseen.remove(j)
        islands.append(found)
    main=max(islands,key=len)
    assert len(main)==5*44,(obj.name,len(main))
    tree=BVHTree.FromPolygons([v.co[:]for v in mesh.vertices],[f for f in shell if f[0]in main])
    return tree,sorted(denim)

def clearance(tree,p):
    start=Vector((0.,0.,p.z))
    d=p-start
    if d.length<.001:return 1.
    end,n,j,r=tree.ray_cast(start,d.normalized(),.5)
    return r-d.length if j is not None else 1.

def fit(obj,tag,hip):
    me=obj.data
    if tag not in ROLES or me.get('st12_tailored'):return
    tree,ids=regions(obj,tag)
    initial=hip-(.108 if tag in 'NG' else .223)
    changes=[];before=[];after=[]
    for i in ids:
        v=me.vertices[i]
        if not initial+.012<v.co.z<hip+.159:continue
        p=v.co.copy();r=clearance(tree,p)
        if r==1.:continue
        before.append(r)
        # Use the inward lining allowance around the seam. Soften at the
        # opening where the trousers emerge and along the medial side.
        band=eased((p.z-initial-.012)/.058)
        t=min(1.,((p.x/.139)**2+(p.y/.100)**2)**.5)
        pull=.162*band*eased((t-.47)/.53)
        v.co.x*=1.-pull
        v.co.y*=1.-pull
        changes.append((v.co-p).length)
        after.append(clearance(tree,v.co))
    assert len(before)>120,(obj.name,len(before))
    me.update()
    me['st12_tailored']=1
    return dict(role=tag,vertices=len(me.vertices),adjusted=sum(r>1e-6 for r in changes),
        outside_before=sum(r<0 for r in before),outside_after=sum(r<0 for r in after),
        low_before_mm=round(min(before)*1000,2),low_after_mm=round(min(after)*1000,2),
        max_change_mm=round(max(changes)*1000,2))

def hem(obj,tag,hip,neck):
    me=obj.data
    if tag not in ('N','V','G','L') or me.get('st12_hem'):return
    hips=obj.vertex_groups['hips'].index
    upper=obj.vertex_groups['chest'].index
    knees=[obj.vertex_groups['thigh.'+side] for side in ('L','R')]
    knee_ids=[x.index for x in knees]
    groups={v.index:v.groups[0].group for v in me.vertices if v.groups}
    move=[[],[]];collar=0
    # Let the lowest edge of the fronts ride with the nearest knee.
    for v in me.vertices:
        i=v.index;x,y,z=v.co
        if i not in groups:continue
        bone=groups[i]
        if bone==upper and abs(z-neck-.118)<.00001 and abs((x*x+y*y)-.065**2)<1e-6:
            v.co=(x*.69,y*.68-.008,neck+.076)
            collar+=1
        if tag=='L' and bone in knee_ids and z>hip-.194:
            weight=max(0.,min(1.,(z-hip+.194)/.152))
            factor=1-.18*weight*weight*(3-2*weight)
            v.co.x*=factor;v.co.y*=factor
        if bone!=hips:continue
        if tag=='L':
            # Each ripped panel has two overlapping sections.
            if y>-.028 or z>hip+.029:continue
            if abs(x)<.148 and y>-.131:continue
        else:
            if y>.005 or z>hip-(.074 if tag!='V' else .133):continue
        move[int(x<0)].append(i)
    for j,ids in enumerate(move):
        if ids:
            obj.vertex_groups['hips'].remove(ids)
            knees[j].add(ids,1.,'REPLACE')
    assert collar==24 and min(map(len,move))>=6,(tag,collar,[len(a) for a in move])
    me['st12_hem']=1;me.update()
    return dict(hem_left=len(move[0]),hem_right=len(move[1]),collar=collar)
