"""Publishing and validation of the hand props. Can build early contact sheets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
args=sys.argv[sys.argv.index('--')+1:]
P=D['04']
catalog=P/'手持与替件.json'
table=P/'演出换件台_02.blend'
def verify(testkeys,force=False):
    # reuse the very same audit function; native.py is a Blender entry point
    import native as n
    meta=json.loads(catalog.read_text());report=[]
    for k in testkeys or meta:
        z=meta[k]
        report.append(n.check(P/z['file'],z));n.poster(k,800)
        print('HAND',k,z['verts'],flush=True)
    if not testkeys:
        b=n.b;b.ops.wm.open_mainfile(filepath=str(table),load_ui=False,use_scripts=False)
        assert len(b.data.scenes)==1 and set(o.get('asset')for o in b.context.scene.objects if o.get('asset'))==set(meta)
        assert all(im.packed_file and im.filepath.startswith('//') for im in b.data.images if im.filepath and im.source=='FILE')
        scene=b.context.scene
        scene.render.filepath=str(P/'场景图/演出换件台.jpg')
        scene.render.resolution_x=2200;scene.render.resolution_y=1400
        scene.cycles.samples=10;scene.cycles.device='CPU';scene.cycles.use_denoising=True
        b.ops.render.render(write_still=True)
        savej(TEMP/'hand-report.json',report)
        print('READ OK',len(report),flush=True)
def model(keys):
    import handkit as hk
    contact=json.loads((D['01']/'取放与触点.json').read_text())
    meta=contact['case']
    for k in keys or meta:
        n,z,note=meta[k];g=hk.geo(k,n,(0,0,0),0,z,'演出换件',note)
        hk.design(k,g);g.end()
        hk.ASSETS[k].update(file='手持与替件/'+k+'_'+n+'.blend',calls=[q['id']for q in contact['editions']['贯通'] if k in q['prop']])
    hk.measure.survey()
    before={i:i.filepath for i in hk.b.data.images if i.filepath and i.source=='FILE'}
    hk.library.mapfiles('props')
    for k,z in hk.ASSETS.items():
        ns=hk.library.one(k,z);children=list(ns.objects)
        hk.b.data.scenes.remove(ns)
        for ob in children:hk.b.data.objects.remove(ob,do_unlink=True)
    savej(catalog,hk.ASSETS)
    if not keys:
        for im,src in before.items():im.filepath_raw=src
        hk.finalise()
if args[0]=='model':model(args[1:])
elif args[0]=='test':verify([k for k in args[1:]if k!='force'])
