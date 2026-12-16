"""Second, fully animated light plot for dark-adapted eyes.
Executed on a copy of the production stage. Original camera moves, FK, machines and
ensemble are preserved. All values below are Blender scene units only.
"""
import os,sys,math,json
from pathlib import Path
import bpy as b
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from plan import DEPT,BUILD
s=b.context.scene
assert s.frame_end==2736 and len(s.timeline_markers)==15
s.frame_set(1)
s.render.filepath='//renders/cut_'
s['readme']='ST.12  /  Dark stage  /  8 shots x 240 frames. Real exit signs and work light are independent at the venue. Internal virtual lamps are optical cues, not a wiring plan.'
s.render.resolution_x=1920;s.render.resolution_y=1080
s.cycles.samples=16;s.render.fps=24
s.view_settings.look='None'
# Keep exit markers unaffected. Dramatic practicals, letters, moving belt shapes are separate materials.
for m in b.data.materials:
    if not m.node_tree:continue
    if m.name not in ['MAT-Amber lens','MAT-Tube glass','MAT-Signal','MAT-Caged bulbs','MAT-P31 CRT']:continue
    for nd in m.node_tree.nodes:
        if nd.type=='BSDF_PRINCIPLED':nd.inputs['Emission Strength'].default_value*=.088
for light in list(b.data.lights):
    light.animation_data_clear();light.energy=0
# Remove unused survey cues. A reference file retains the original multi-angle work-light cut.
for mr in list(s.timeline_markers):
    if mr.frame>1920:s.timeline_markers.remove(mr)
s.frame_end=1920
co=b.data.collections.new('LX | Pointed shutters and reflected spill')
s.collection.children.link(co)
cool='bbd5d6';slate='7da2b7';dust='ffc085';sodium='ff8553';milk='ead5b0';steel='b2c1d9'
plot=[]
def lamp(j,id_,p,aim,alpha,rgb,keys,rad=.056,soft=.82,ty='SPOT'):
    base=1+(j-1)*240
    ratio={'Throat':1.19,'Aluminium':1.19,'Metal':2.75,'Tin rim':3.5,'Boot':2.8,'Louvre':3.8,
           'Five fingers':3.4,'Spine':4.8,'Belt lip':3.2,'Moving index':3.1,'Wrist':2.02,'Enamel':2.06,'Cap':2.99,
           'Gate track':5.,'Across':2.3,'Tall':3.,'Back':3.4,'Grazing spill':2.0,'Wireless':1.8,
           'Caught':3.06,'Folding back':3.81,'Scuff':1.68}.get(id_,2.0)
    keys=sorted((i,v*ratio)for i,v in keys)
    if keys[0][0]>0:keys.insert(0,(0,0))
    if keys[-1][0]<239:keys.append((239,0))
    assert keys[0][0]==0 and keys[-1][0]==239
    name='CUT-%02d / '%j+id_;li=b.data.lights.new(name,type=ty);ob=b.data.objects.new(name,li);co.objects.link(ob)
    ob.location=p;ob.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    li.color=[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    if ty=='SPOT':li.spot_size=math.radians(alpha);li.spot_blend=soft;li.shadow_soft_size=rad
    if ty=='POINT':li.shadow_soft_size=rad
    if ty=='AREA':li.shape='DISK';li.size=rad
    def key(t,v):
        li.energy=v;li.keyframe_insert('energy',frame=t)
    # A sampled smoothstep keeps all power non-negative, including fades adjacent to a scene cut.
    key(base-1,0)
    for (a,v),(z,w) in zip(keys,keys[1:]):
        for t in range(a,z,3):
            m=(t-a)/(z-a);key(base+t,v+(w-v)*m*m*(3-2*m))
    key(base+239,keys[-1][1]);key(base+240,0)
    plot.append(dict(shot=j,id=name,position_m=p,look_m=aim,cone_deg=alpha,rgb=rgb,type=ty,curve=keys))
    return ob
# Fixed, very low floor bounce. It keeps the near line legible to a dark-adapted eye.
for j,x,side in [(1,2.69,1),(2,7.3,1),(3,12.1,1),(4,11.9,-1),(5,7.47,-1),(6,7.25,-1),(7,8.75,-1),(8,3.04,-1)]:
    lamp(j,'Scuff',(x-.99,5-1.70*side,.31),(x+.7,5-2.51*side,.07),0,dust,[(0,.49),(239,.49)],.81,ty='AREA')
    lamp(j,'Grazing spill',(x+1.12,5-1.61*side,2.59),(x,5,1.13),0,slate,[(0,.44),(239,.44)],.82,ty='AREA')
# First reveal. The reaching arm arrives from a separate cut to the professor's right.
lamp(1,'Throat',(2.10,4.50,2.22),(3.11,4.704,1.54),41,milk,[(0,16),(70,27),(102,24),(111,.8),(144,0),(239,0)])
lamp(1,'Grip',(4.34,4.42,2.59),(3.74,4.57,1.74),59,cool,[(32,0),(74,21),(101,33),(113,2),(128,3.5),(146,0)])
lamp(1,'Metal',(1.95,3.28,2.66),(2.58,3.91,1.42),36,steel,[(0,4),(42,2.2),(96,3),(147,0),(162,7),(232,4),(239,2.2)])
lamp(1,'Afterimage',(3.60,4.51,2.52),(3.49,4.37,1.96),68,sodium,[(110,0),(130,1.2),(149,1.9),(208,.7),(239,.1)])
# Moving flats. Only a short length of the indicated strip is washed.
for j,sign in [(2,1),(5,-1)]:
    v=5+sign*.27
    lamp(j,'Belt lip',(7.09,5-.39*sign,2.28),(8.39,v,1.64),35,dust if j==2 else cool,[(0,12),(49,13),(122,23),(186,12),(213,15),(239,8.5)])
    lamp(j,'Moving index',(9.20,5-.45*sign,1.62),(8.25,v,1.46),43,cool if j==2 else dust,[(0,6),(35,3),(61,6),(130,2),(148,8),(183,5),(221,1),(239,3)])
    lamp(j,'Cuff',(8.3,5-1.11*sign,2.43),(9.25,5-1.76*sign,1.37),39,milk,[(0,3),(45,5),(129,9),(170,4),(239,3)])
    lamp(j,'Badge',(7.03,5-1.32*sign,2.55),(5.96,5-1.74*sign,1.53),34,slate,[(0,5),(54,3),(74,8),(104,6),(192,2),(239,1)])
# The height is deliberately read from the cuff upward.
lamp(3,'Upright',(11.15,4.46,1.81),(12.18,4.90,1.42),55,steel,[(0,2),(33,6),(88,21),(142,18),(194,4),(233,0)])
lamp(3,'Boot',(13.35,4.48,1.39),(12.18,4.91,.64),32,dust,[(14,0),(65,16),(105,7),(129,0)])
lamp(3,'Aluminium',(13.22,4.57,2.66),(12.03,4.91,2.23),29,milk,[(48,0),(92,7),(141,39),(158,28),(195,.2),(230,0)])
lamp(3,'Louvre',(12.84,3.57,2.74),(12.30,3.85,1.51),39,slate,[(0,4),(39,9),(93,3),(148,1),(198,5),(239,3)])
# The pause in the rain game is read through the two palms.
lamp(4,'Tin rim',(13.421,6.198,1.95),(13.01,6.77,.94),38,dust,[(0,6.3),(56,4),(97,.85),(178,.29),(224,3),(239,1)])
lamp(4,'Anya',(11.67,6.16,2.11),(12.46,6.90,1.56),46,milk,[(0,5),(41,9),(72,10),(142,3.2),(212,6),(239,3)])
lamp(4,'Spine',(12.93,4.76,2.25),(11.91,5.04,1.50),46,slate,[(0,3),(71,5.8),(123,5),(184,2.6),(239,1.5)])
lamp(4,'Five fingers',(10.715,5.693,2.14),(11.522,5.45,1.606),32,cool,[(5,0),(58,1),(99,5),(127,18),(144,21),(171,10),(207,2),(239,.2)])
# Two actors remain physically apart, only the cuts overlap in the sight line.
lamp(6,'Tall',(9.52,5.59,2.73),(8.83,5.12,2.08),42,milk,[(0,16),(79,24),(103,14),(144,11),(179,3),(225,0)])
lamp(6,'Back',(6.62,5.29,2.21),(7.39,5.08,1.60),48,slate,[(0,2),(46,6),(92,12),(162,14),(207,10),(239,2)])
lamp(6,'Across',(9.423,5.59,2.16),(8.36,5.32,1.70),33,cool,[(35,0),(84,1.2),(115,13),(139,28),(165,6),(195,0)])
lamp(6,'Sister',(8.83,6.25,2.15),(9.45,6.86,1.50),40,dust,[(0,4),(98,1),(150,1),(185,5),(239,2)])
# Last signal. A low edge shows the small double staying where the man had been.
lamp(7,'Cap',(7.13,5.44,2.34),(8.01,5.05,1.56),45,dust,[(0,16),(59,17),(112,23),(134,7),(141,0)])
lamp(7,'Folding back',(9.72,4.61,1.63),(8.90,5.12,1.15),43,steel,[(0,.4),(26,4),(86,7),(136,14),(155,.4),(180,.15),(239,0)])
lamp(7,'Caught',(8.515,6.369,1.346),(8.094,5.895,.635),37,cool,[(137,0),(147,2.6),(153,3.5),(172,2.3),(232,1),(239,.71)])
lamp(7,'Fall',(8.345,6.413,1.143),(8.038,5.89,.824),39,dust,[(155,0),(162,1.8),(168,12.5),(194,7.4),(220,5.3),(239,3.4)])
lamp(7,'Wireless',(7.49,6.07,2.42),(6.82,6.78,1.37),42,milk,[(0,1.5),(118,3),(141,.4),(201,6),(239,2)])
# The two halves of the last take share a sound but never have the two wrists illuminated together.
lamp(8,'Enamel',(3.55,6.40,2.07),(3.84,6.77,1.35),62,milk,[(0,3.2),(39,6),(83,2.15),(121,1),(129,0)])
lamp(8,'Behind glass',(1.89,4.47,2.33),(2.97,5.08,1.51),49,slate,[(0,6),(51,11),(89,6),(125,0)])
lamp(8,'Thunder',(4.17,5.55,2.54),(3.39,5.48,1.59),38,cool,[(20,0),(66,10),(92,18),(105,10),(123,0)])
lamp(8,'Wrist',(2.74,7.01,1.73),(2.41,6.53,1.12),62,dust,[(130,0),(143,5),(182,6),(222,1.3),(239,.6)])
lamp(8,'Return sleeve',(2.42,6.012,2.17),(1.89,6.90,1.50),52,milk,[(134,0),(153,7),(199,4),(239,1.4)])
lamp(8,'Gate track',(3.95,6.50,2.52),(3.10,6.04,1.89),44,steel,[(141,0),(169,8.5),(222,4),(239,.6)])
# A static, extremely narrow neutral reflection on the rear lining to preserve the opening.
for j,x,sign in [(1,3.03,1),(2,8.15,1),(3,11.99,1),(4,11.99,-1),(5,8.15,-1),(6,8.15,-1),(7,8.15,-1),(8,3.03,-1)]:
    level=[1.24,1.36,1.12,.79,.87,1.32,1.74,1.17][j-1]
    x1=x+(-.46 if j in (3,5,6,8) else .18)
    lamp(j,'Trace',(x1,5+.29*sign,2.31),(x1-.26,5+.56*sign,1.34),0,slate,[(0,level),(239,level)],.49,ty='POINT')
    lamp(j,'Return lip',(x-.861,5-.47*sign,2.36),(x,5,1.56),0,dust,[(0,level*.54),(239,level*.54)],.57,ty='AREA')
lamp(1,'Raking grip',(3.29,4.364,2.54),(3.94,4.65,1.76),49,milk,[(24,0),(76,8),(99,17),(123,2),(154,0)])
lamp(1,'Traces',(2.37,3.64,2.53),(1.51,2.91,1.56),55,slate,[(0,2),(100,1.5),(155,12),(225,5),(239,3)])
lamp(4,'Near palm',(12.66,6.24,2.17),(12.02,6.55,1.40),46,sodium,[(0,.46),(61,5),(111,6),(190,4),(239,.42)])
lamp(6,'Reverse spine',(7.82,5.49,2.69),(7.69,5.09,1.77),46,milk,[(0,8),(84,18),(189,14),(239,3)])
lamp(7,'Jaw',(9.09,5.51,1.80),(8.91,5.02,1.20),55,slate,[(0,2),(87,4.9),(122,11),(160,1),(205,.2),(239,.7)])
lamp(8,'Sill',(3.94,7.069,2.71),(3.71,6.07,1.30),41,slate,[(124,0),(148,4),(226,17),(239,7)])
for j,x,sign in [(1,3.03,1),(2,8.15,1),(3,11.99,1),(4,11.99,-1),(5,8.15,-1),(6,8.15,-1),(7,8.15,-1),(8,3.03,-1)]:
    v=[2.2,1.7,2.1,.71,1.14,1.6,2.15,1.06][j-1]
    lamp(j,'Rim spill',(x-1.07,4.935,2.166),(x+.137,5,1.418),0,cool,[(0,v),(239,v)],.65,ty='AREA')
lamp(3,'Shoulder rim',(12.972,4.76,2.42),(12.172,4.86,1.31),35,slate,[(38,.8),(126,12),(198,5),(221,0)])
lamp(7,'Uniform rim',(8.945,5.59,2.13),(8.02,5.085,1.401),43,milk,[(0,7),(85,12),(129,6),(142,0)])
(BUILD/'lxplot.json').write_text(json.dumps(plot,indent=1))
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=6
s.frame_set(860)
s.camera=next(m.camera for m in s.timeline_markers if m.frame==721)
b.context.view_layer.update()
if 'save' in sys.argv:
    s.render.image_settings.file_format='PNG'
    b.ops.wm.save_as_mainfile(filepath=str(DEPT['04']/'ST12_低照度预演.blend'),compress=True,relative_remap=False)
print('CUES',len(plot),'SCENE',len(s.objects),'CAM',s.camera.name,flush=True)

