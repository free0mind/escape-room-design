"""Native read of all updated scenes, alternate shots, packed graphics and construction roots."""
from pathlib import Path
import bpy as b,sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,BASE,DEPT,OUT
tmp=BUILD/'port'
candidates='portable' in sys.argv
index=json.loads((tmp/'candidates.json').read_text()) if candidates else {str(p.relative_to(OUT)):[] for p in [*DEPT['04'].glob('*.blend'),*DEPT['05'].glob('*.blend')]}
items=json.loads((DEPT['04']/'inventory.json').read_text())
results={}
for rel,hashes in index.items():
    disk=(tmp if candidates else OUT)/rel
    if hashes:assert hashlib.sha256(disk.read_bytes()).hexdigest()==hashes[1]
    assert b.ops.wm.open_mainfile(filepath=str(disk),load_ui=True,use_scripts=False)=={'FINISHED'}
    s=b.context.scene
    assert not b.data.libraries
    assert all(o.type!='FONT' for o in s.objects)
    pictures={}
    for ob in b.data.images:
        if ob.source not in ['TILED','FILE','SEQUENCE']:continue
        if not ob.users:continue
        assert ob.packed_file and ob.filepath.startswith('//'),(rel,ob.filepath)
        p=((OUT/rel).parent/ob.filepath[2:]).resolve()
        assert p.is_file() and ob.packed_file.data==p.read_bytes(),(p,rel)
        w,h=ob.size
        assert w>=300 and h>=300 and ob.has_data,(rel,ob.name,ob.size[:])
        pictures[p.name]=[w,h]
    if disk.name=='ST12.blend':
        assert len(s.objects)==5054 and len(s.timeline_markers)==15 and len(pictures)==3
        assert s.frame_end==2736 and s.frame_start==1 and s.render.fps==24 and s.frame_current==2040
        assert all('ITEM-'+k in s.objects for k,v in items.items() if v['room']!='CAST')
        people={o.get('id'):len(o.data.bones) for o in s.objects if o.type=='ARMATURE'}
        assert len(people)==7 and set(people.values())=={16}
        cams=set()
        for f in [1,241,481,721,961,1201,1441,1681,1921,2161,2257,2353,2449,2545,2641]:
            s.frame_set(f);b.context.view_layer.update();cams.add(s.camera.name)
        assert len(cams)==15,cams
        for f,away in [(105,''),(1102,''),(1549,''),(2040,''),(2160,''),(2161,'P'),(2226,'P'),(2256,'P'),(2257,''),(2449,'FV'),(2490,'FV'),(2544,'FV'),(2545,'')]:
            s.frame_set(f)
            for o in s.objects:
                if o.type=='ARMATURE' and o.get('id') in ('P','F','V'):
                    parts=[q for q in o.children_recursive if q.type in ('MESH','CURVE')]
                    assert parts and all(q.hide_render==(o['id'] in away) for q in parts),(o['id'],f)
    elif disk.name=='ST12_低照度预演.blend':
        assert len(s.objects)==5137 and len(s.timeline_markers)==8 and len(pictures)==3
        assert s.frame_end==1920 and s.frame_start==1 and s.render.fps==24
        lamps=[l for l in b.data.lights if l.name.startswith('CUT-')]
        assert len(lamps)==83
        assert len([o for o in s.objects if o.type=='ARMATURE' and len(o.data.bones)==16])==7
        for j in range(8):
            s.frame_set(1+j*240+87)
            assert s.camera.name.startswith('CAM-%02d'%(j+1))
            assert all(l.name.startswith('CUT-%02d'%(j+1)) for l in lamps if l.energy>.001)
            assert sum(l.energy for l in lamps)>3
    elif disk.name=='ST12_走位排演.blend':
        import math
        from portals import slots,pivots,state
        from mathutils import Vector
        d=json.loads((DEPT['03']/'走位点列.json').read_text())
        assert {u['guests'] for u in b.data.scenes}=={4,5,6,7}
        assert s['guests']==7 and len(pictures)==0 and not b.data.texts
        def curves(o):
            return {(fc.data_path,fc.array_index):fc for la in o.animation_data.action.layers for st in la.strips for bag in st.channelbags for fc in bag.fcurves}
        np=0;ma=0
        for sc in b.data.scenes:
            n=str(sc['guests']);tracks=d['runs'][n]['tracks']
            assert sc.frame_start==1 and sc.frame_end==100800 and sc.render.fps==24 and len(sc.timeline_markers)==101
            assert sc.camera.data.type=='ORTHO' and len([o for o in sc.objects if o.type=='CAMERA'])==4
            raw={o.get('track'):o for o in sc.objects if 'track' in o and 'radius_m' in o}
            assert set(raw)==set(tracks)
            for k,p in tracks.items():
                fc=curves(raw[k]);assert set(fc)=={(a,i) for a in ['location','scale'] for i in range(3)}
                assert abs(raw[k]['radius_m']-p['r'])<1.e-5
                for time,x,y in p['p']:
                    f=24*time+1
                    pos=tuple(fc[('location',j)].evaluate(f) for j in range(2))
                    err=math.dist(pos,(x,y));ma=max(ma,err)
                    assert err<.001,(n,k,time,pos,x,y)
                    assert fc['scale',0].evaluate(f)>.99,(n,k,time)
                    np+=1
                if p['p'][0][0]>1:assert fc['scale',0].evaluate(p['p'][0][0]*24)<.01
                assert fc['scale',0].evaluate(p['p'][-1][0]*24+3)<.01
        assert np==3394
        for o in [o for o in s.objects if 'reference' in o]:
            if o['reference']=='P26':
                fc=curves(o)
                for time,x,y,z in d['basin']:
                    p=[fc['location',i].evaluate(1+24*time) for i in range(3)]
                    assert math.dist(p,[x,y,z*.42])<.001,(time,p)
            else:assert math.dist(o.location[:2],items[o['reference']]['origin_m'][:2])<.003,(o.name,o.location[:])
        leaves=[o for o in s.objects if 'portal' in o]
        assert len(leaves)==14
        for o in leaves:
            k=o['portal'];p=pivots(k)[o['leaf']]
            assert math.dist(o.location[:2],p['origin'])<.0001
            assert abs(p['span']-o['reach_m'])<.0001
            for a,op,cl,z in slots[k]:
                for tm in [a,(a+op)*.5,op,cl,(cl+z)*.5,z]:
                    t=state(k,tm)[1]*math.pi*.5
                    angle=curves(o)['rotation_euler',2].evaluate(24*tm+1)
                    assert math.dist((math.cos(angle),math.sin(angle)),[p['ax'][i]*math.cos(t)+p['normal'][i]*math.sin(t)for i in range(2)])<.0001
        digits=[(int(o.name.split()[1]),int(o.name.split()[-1]),curves(o)['scale',0]) for o in s.objects if o.name.startswith('Clock ') and ' = ' in o.name]
        assert len(digits)==40
        for tm in range(4200):
            lit=sorted((i,n)for i,n,c in digits if c.evaluate(tm*24+1)>.5)
            assert ''.join(str(n) for i,n in lit)=='%02d%02d'%divmod(tm,60),(tm,lit)
        print('WALK PASS',np,'max XY metres',ma,flush=True)
    elif disk.name=='ST12_回风替影.blend':
        assert s.frame_end==384 and s.render.fps==24
        actors=[o for o in s.objects if o.type=='ARMATURE']
        assert len(actors)==1 and actors[0].get('id')=='M2' and len(actors[0].data.bones)==16
        for frame,side,v in [(97,'R',(-.549,-.522,1.434)),(217,'L',(.498,-.513,1.313))]:
            s.frame_set(frame);r=actors[0]
            assert (r.matrix_world@r.pose.bones['palm.'+side].head-__import__('mathutils').Vector(v)).length<.002
    elif disk.name=='ST12_竖版预告.blend':
        assert s.frame_end==624 and s.render.fps==24 and s.render.resolution_x==1080 and s.render.resolution_y==1920
        assert len(s.timeline_markers)==6 and len(pictures)==2
        assert {o.get('id') for o in s.objects if o.type=='ARMATURE'}=={'M1'}
        for j,f in enumerate([1,97,193,289,433,529]):
            s.frame_set(f)
            assert s.camera.name.startswith('Lens / %02d'%(j+1)),s.camera.name
        assert len([o for o in s.objects if o.name.startswith('Rivulet ')])==14
        assert len([o for o in s.objects if o.name.startswith('P16 / capstan')])==2
        keys=next(o for o in s.objects if o.name=='Shallow meniscus').data.shape_keys
        s.frame_set(308)
        assert abs(keys.key_blocks['Rain 376'].value-1)<.001
    elif disk.name=='ST12_旧带源镜头.blend':assert s.frame_end==1140 and s.render.fps==12
    elif disk.name=='ST12_片头与片尾.blend':assert s.frame_end==552 and s.render.fps==24
    elif disk.name=='ST12_机关剖视.blend':assert s.frame_end==241
    else:
        k=disk.name.split('_')[0]
        if len(index)==83:
            c=s.collection.children[0]
            anchors=[o for o in c.objects if not o.parent]
            assert len(anchors)==1
            assert len(s.objects)==items[k]['objects']+3
            assert s.camera.data.type=='ORTHO' and len(b.data.lights)==2 and len(s.collection.children)==1
            assert b.context.screen and any(a.type=='VIEW_3D' for a in b.context.screen.areas)
            if items[k]['room']=='CAST':assert len(anchors[0].data.bones)==16
            b.context.view_layer.update()
            from mathutils import Vector
            from bpy_extras.object_utils import world_to_camera_view
            for o in c.objects:
                if o.type!='MESH':continue
                for co in o.bound_box:
                    p=world_to_camera_view(s,s.camera,o.matrix_world@Vector(co))
                    assert .05<=p.x<=.95 and .05<=p.y<=.95 and p.z>0,(rel,o.name,p)
        else:assert 'ITEM-'+k in s.objects and len(s.objects)>=items[k]['objects']
    results[rel]=dict(objects=len(s.objects),frames=s.frame_end,fps=s.render.fps,pictures=pictures)
    print('PASS',rel,results[rel],flush=True)
if candidates:(tmp/'loaded.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
else:(BUILD/'verified-scenes.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))

