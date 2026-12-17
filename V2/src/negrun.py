
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from filmindex import *
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='check':
    import negative as neg
    neg.mockup()

if args[0]=='test':
    import negative as neg
    neg.mockup();neg.renderfast(args[1:])

if args[0]=='props':
    import negative as ng
    ng.mockup()
    before={i:i.filepath for i in ng.b.data.images if i.filepath and i.source=='FILE'}
    ng.library.mapfiles('props')
    meta={k:v for k,v in ng.ASSETS.items()if k.startswith('Z')}
    for k,z in meta.items():
        ns=ng.library.one(k,z);children=list(ns.objects)
        ng.b.data.scenes.remove(ns)
        for ob in children:ng.b.data.objects.remove(ob,do_unlink=True)
    savej(D['04']/'片场道具.json',meta)
if args[0]=='build':
    import negative as ng
    ng.mockup();ng.animate()
    ng.library.mapfiles('embed')
    ng.library.viewport((0,0,1.2),11,True)
    tx=ng.b.data.texts.new('00 打开阅读.txt');tx.use_fake_user=True
    tx.write('场内影片 · 制片部\\n特写道具与摄影布景，不占演出场地。\\nF12 渲染选中机位。首末帧为 24 帧制，另行抽取每两帧中的前一帧冲印。\\n'.replace('\\n','\n')+'\n'.join('%04d–%04d   %s   %s   %s'%(r['start'],r['end'],k,r['name'],r['chan'])for k,r in shots.items()))
    ng.b.ops.wm.save_as_mainfile(filepath=str(BASEFILM),relative_remap=False,compress=True)
    savej(FROOT/'摄影分镜.json',shots)
if args[0]=='verify':
    import native as n
    doc=json.loads((D['04']/'片场道具.json').read_text())
    report=[]
    for k in args[1:] or doc:
        if k=='force':continue
        v=doc[k];report.append(n.check(D['04']/v['file'],v))
        n.poster(k,740);print(k,'OK',flush=True)
    if len(report)==24:savej(TEMP/'filmaudit.json',report)

if args[0] in ['render','sample','walk','rethumb']:
    import bpy as b, time
    s=b.context.scene
    assert len(s.timeline_markers)==19
    assert len([o for o in s.objects if o.type=='ARMATURE'])==5
    assert all(im.packed_file and im.filepath.startswith('//')for im in b.data.images if im.filepath and im.source=='FILE')
    s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.use_persistent_data=True;s.cycles.device='CPU';s.cycles.samples=6
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=True
    s.render.threads_mode='FIXED';s.render.threads=3
    demo=args[0] in ['sample','rethumb']
    s.render.resolution_x=1280 if demo else 960
    s.render.resolution_y=s.render.resolution_x*3//4
    r0=t0=time.time();number=0
    for k in args[1:]or shots:
        info=shots[k]
        if args[0]=='walk':
            for i in [info['start'],info['end']]:
                s.frame_set(i)
                assert k in s.camera.name,(i,k,s.camera.name)
            print('Reopen',k,info['name'],flush=True)
            continue
        seq=range(0,info['duration']*24,2)if not demo else[round((info['duration']*24-1)*dict(BUS=.312,OUT=.63,BED=.223,MAT=.643,LET=.237,TAG=.834,EAR=.889,HLD=.466,WET=.622,RIM=.569,END=.756,VNT=.469,PAL=.599).get(k,.39))]
        for v in seq:
            path=(stills/('%02d_%s_%s.jpg'%(info['num'],k,info['name'])))if demo else OUTPUT/k/('%04d.jpg'%(v//2))
            path.parent.mkdir(exist_ok=True,parents=True)
            if path.is_file()and path.read_bytes()[-2:]==b'\xff\xd9'and args[0]!='rethumb':continue
            s.frame_set(info['start']+v)
            s.render.filepath=str(path.parent/'partial.jpg')
            assert k in s.camera.name,(s.camera.name,k)
            b.ops.render.render(write_still=True)
            Path(s.render.filepath).replace(path);t=time.time();number+=1
            print('OLD',k,v//2,s.frame_current,'delta',round(t-t0,3),'avg',round((t-r0)/number,3),flush=True);t0=t
    print('FINISH',number,'in',round(time.time()-r0,2))

if args[0]=='audit_kit':
    import native as n
    for tag,qnum in [('手持与替件',28),('片场道具',24)]:
        report=[];doc=json.loads((D['04']/(tag+'.json')).read_text())
        for k,v in doc.items():
            p=D['04']/v['file'];report.append(n.check(p,v))
            assert p.stat().st_size==v['bytes'] and n.b.context.scene['origin_id']==k
        assert len(report)==qnum;savej(TEMP/('audit_'+str(qnum)+'.json'),report)
        print('DESKTOP OK',tag,qnum,flush=True)
