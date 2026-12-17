"""Editorial photography of the assembly, the wardrobe line and the evidence table.
Uses the collection origins from the published native file. No raster backplates."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from atelier import *
import cinema as ci
from cues import *
P=D['04']
meta=json.loads((P/'inventory.json').read_text())
def fill(scenery,sets):
    for code,p in sets.items():
        x,y,a,*extra=p
        z=meta[code];coll=b.data.collections[z['collection']]
        du={o:o.copy()for o in coll.all_objects};main=b.data.objects[z['root']]
        target=collect(code+' / '+z['title'],group(scenery))
        for org,d in du.items():
            target.objects.link(d)
            if org.parent:d.parent=du[org.parent]
            for mod in d.modifiers:
                if mod.type=='ARMATURE':mod.object=du[mod.object]
            d.animation_data_clear();d.hide_render=False;d.hide_viewport=False
            d.name='R'+code+' / '+org.name
        root=du[main]
        root.location=(x,y,z['anchor'][2]-z['bbox'][0][2]+(extra[0]if extra else 0.002))
        root.rotation_euler=rz(a);root.scale=(1,1,1)
def platebox(code,tag):
    return geo('FILM'+code,code,z='O',family=tag,review=False)
def gallery():
    tag='展示 / 服装间'
    # five equal-real-world-scale figures. The tallest figure has the aluminium column.
    x=43.5
    fill(tag,{'U':(x-2.16,.315,25),'V':(x-1.075,-.116,23),'N':(x-.23,-.293,6),'L':(x+.755,-.053,-23),'M':(x+1.886,.289,-21)})
    g=platebox('01',tag)
    g.box((x,0,-.109),(18,16,.218),'midnight',.058)
    g.box((x,2.995,2),(15,.17,5.43),'dark',.005)
    for i in range(-13,14):
        xi=x+.408*i
        g.box((xi,2.56,2.01),(.395,.054,5.276),'soot',.005)
        g.box((xi-.187,2.53,2.02),(.023,.04,5.276),'iron',.004)
        if i%4==1:
            g.box((xi,2.512,2.38),(.058,.063,1.464),'tin',.014)
            g.box((xi,2.472,2.38),(.023,.043,1.399),'opal',.008)
        g.box((xi,1.46,.006),(.393,.092,.012),'iron',.002)
        g.box((xi,-.976,.0015),(.375,.008,.002),'bronz')
    for xi in [x-2.16,x-1.075,x-.23,x+.755,x+1.886]:
        for s0 in (-1,1):
            g.box((xi+s0*.269,-.894,.002),(.008,.154,.003),'brass')
    g.end()
    for i,pos,aim,c,pwr,sz in [
        ('key',(x-2.57,-2.41,3.57),(x-.3,0,1.4),(1,.744,.55),268,2.486),
        ('strip',(x,1.333,3.01),(x,-.4,1.33),(.432,.841,1),427,2.34),
        ('red',(x-3.338,1.174,1.496),(x,0,1.105),(1,.126,.043),182,1.56),
        ('flood',(x+3.12,.529,2.697),(x+1.3,0,1.35),(.636,.85,1),189,1.349),
        ('catch',(x+.62,-2.232,1.786),(x+.65,-.09,1.283),(.8,.928,1),64,1.8)]:
        o=light('wardrobe.'+i,pos,aim,pwr,c,sz,groupname=tag)
        if i=='strip':o.data.shape='RECTANGLE';o.data.size=5.833;o.data.size_y=.34;o.visible_glossy=True
def evidence():
    tag='展示 / 物证桌';x=-28
    fill(tag,{
     'H03':(x-1.163,.387,13),'A07':(x-.975,.040,0),'A02':(x-.354,.449,25),
     'A15':(x-.512,-.196,-13),'B06':(x+.25,.113,-8),
     'E03':(x+.803,-.094,-15),'E02':(x+.927,.314,-22),
     'B03':(x+1.374,.06,-23),'B05':(x+1.412,.637,-27),
     'E05':(x+.302,.224,-12),'C03':(x-.138,-.129,14),'E04':(x+.314,-.284,-18),'H11':(x+.086,-.328,12),
     'A05':(x-.751,.568,16)})
    g=platebox('02',tag)
    g.box((x,.223,-.052),(5.31,1.739,.101),'pine',.029)
    for u in (-1,1):g.box((x,.207+u*.854,-.043),(5.272,.031,.09),'iron',.011)
    g.box((x,2.62,.58),(12,.12,3.553),'dark',.02)
    g.box((x,0,-1.2),(12,12,.32),'midnight')
    for i in range(-7,8):
        xi=x+i*.599
        g.box((xi,2.025,.618),(.052,.18,3.51),'darkmt',.013)
        for y in (.82,.85,.88):g.stem((xi,2.024,y),.022,4.19,'iron',8,0)
    g.end()
    for i,pos,aim,c,pwr,sz in [
        ('key',(x-.71,-.624,1.419),(x,0,.111),(1,.793,.611),52,.926),
        ('rim',(x+.066,.972,1.174),(x,0,.134),(.332,.672,.945),114,1.483),
        ('fill',(x+1.774,-.72,.772),(x+.135,.161,.135),(1,.397,.226),51,1.044),
        ('box',(x-1.626,.147,1.351),(x-.866,.268,.166),(.934,.501,.224),31,.752)]:
        o=light('table.'+i,pos,aim,pwr,c,sz,groupname=tag)
        if i=='rim':
            o.data.shape='RECTANGLE';o.data.size=3.86;o.data.size_y=.14;o.visible_glossy=True
def build():
    global s
    s.frame_set(0);b.context.view_layer.update();s.timeline_markers.clear()
    b.context.preferences.filepaths.save_version=0
    for ob in s.objects:
        if ob.animation_data:ob.animation_data_clear()
        if ob.data and hasattr(ob.data,'animation_data')and ob.data.animation_data:ob.data.animation_data_clear()
    ci.dim('B')
    for coll in b.data.collections:
        if coll.name.startswith(('95 ','96 ')):
            for ob in coll.all_objects:
                if ob.type in ('MESH','LIGHT'):ob.hide_render=True;ob.hide_viewport=True
    for m in b.data.materials:
        if m.name.startswith('MAT-'):MATS[m.name[4:]]=m;SZ[m.name[4:]]=1.31
    mat('midnight','223338',.38,.32);mat('opal','eddbb1',em=2)
    gallery();evidence()
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.122,.186,.191,1);bg.inputs[1].default_value=.16
    # precise 24 fps; the turntable is a slow architectural change of angle.
    table=[(0,288,'ARCH / 总装'),(288,216,'CAST / 角色'),(504,192,'DESK / 物证')]
    for start,count,title in table:
        c=cam('展示 '+title,(0,0,7),(1,1,0),43,22 if start==0 else 0)
        c.rotation_mode='QUATERNION'
        mark=s.timeline_markers.new(title,frame=start+1);mark.camera=c
        if start:
            c.data.dof.use_dof=True
            c.data.dof.aperture_fstop=3.86 if start==288 else 3.42
            c.data.dof.aperture_blades=8
        last=None
        for f in list(range(0,count-1,3))+[count-1]:
            t=f/(count-1)
            ease=t*t*(3-2*t)
            u=t*.626+ease*.374
            F=start+f+1
            if start==0:
                aim=(7.50,5,1.50)
                a=rad(-35+76*u);q=rad(49+24*u)
                pos=(7.5+25*cos(q)*sin(a),5-25*cos(q)*cos(a),1.5+25*sin(q))
                key(c.data,F,'ortho_scale',33.68-5.9*sin(pi*t)**2+3.568*u)
            elif start==288:
                x=43.5
                pos=(x-1.962+2.613*u,-5.369+.541*u,1.21+.319*u)
                aim=(x-.194+1.162*u,0,1.28+.321*u)
                key(c.data,F,'lens',32.884+17.146*u)
                key(c.data.dof,F,'focus_distance',(V(pos)-V(aim)).length-.154)
            else:
                x=-28.
                pos=(x-1.073+1.673*u,-1.128+.223*u,.551-.266*u)
                aim=(x-.557+.928*u,.069-.091*u,.182-.031*u)
                key(c.data,F,'lens',37.99+3.945*u)
                key(c.data.dof,F,'focus_distance',(V(pos)-V(aim)).length-.11+.337*(max(0,u-.49)/.51)**1.13)
            q=(V(aim)-V(pos)).to_track_quat('-Z','Y')
            if last and last.dot(q)<0:q.negate()
            last=q;put(c,F,pos);key(c,F,'rotation_quaternion',q)
    s.frame_start=1;s.frame_end=696
    s.name='02 / 造型与总装 · 展示摄影'
    s.frame_set(1);s.render.fps=24
    s.render.filepath='//renders/gallery_'
    tx=b.data.texts.get('00 打开阅读.txt')
    if tx:tx.clear();tx.write('十二号站 02 / 展示摄影\n1–288 总装 / 289–504 五人陈列 / 505–696 桌面物证\n选中摄影机预览画面。使用与总装同一批原件，另置拍摄平台和陈列光。陈列用台面位于平面外，不计入现场。')
    return s
def output():
    f=P/'展示摄影_02.blend'
    b.ops.wm.save_as_mainfile(filepath=str(f),relative_remap=False,compress=True)
def plates(args):
    proof='proof'in args
    d=TEMP/('check' if proof else 'render/gallery');d.mkdir(exist_ok=True,parents=True)
    s.render.resolution_percentage=100;s.render.resolution_x=800 if proof else 1920;s.render.resolution_y=450 if proof else 1080
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.cycles.samples=4 if proof else 9
    s.render.threads_mode='FIXED';s.render.threads=3
    s.cycles.device='CPU';s.render.use_persistent_data=True;s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=2;s.cycles.use_denoising=True
    targets=[1,144,288,289,409,504,505,583,696]if proof else range(1,697)
    if 'sample'in args:targets=[1,241,288,504,696]
    j=t0=time.time();c=0
    for i in targets:
        f=d/('T-%04d.jpg'%i)
        if not proof and f.exists()and f.read_bytes()[-2:]==b'\xff\xd9':continue
        s.frame_set(i);s.render.filepath=str(d/'nextT.jpg')
        b.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(f);t=time.time();c+=1
        print('TOUR',i,'sec',round(t-j,3),'avg',round((t-t0)/c,2),s.camera.name,flush=True);j=t
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if 'prep'in args:build();output()
    if 'proof'in args or 'render'in args:plates(args)
