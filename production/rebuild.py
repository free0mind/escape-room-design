#!/usr/bin/env python3
"""Recreate this project's own generated files in a named, isolated build directory."""
import argparse,json,sys,os,shutil,subprocess as sp,re
from pathlib import Path
base=Path(__file__).resolve().parents[1]
stages=['source','model','parts','planning','check3d','sound','plates','stills','film','edit','release']
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('stage',nargs='+',choices=stages+['all'])
p.add_argument('--name',default='edition',help='Destination under .build, without slashes')
p.add_argument('--continue-frames',action='store_true',help='Resume existing numbered frame ranges in this edition only')
options=p.parse_args()
assert re.fullmatch('[a-zA-Z0-9_-]{1,38}',options.name)
root=base/'.build'/('st12-'+options.name)
cache=root/'.build'
out=root/'deliverables'
dep={q.name[:2]:out/q.name for q in (base/'deliverables').iterdir() if q.is_dir() and re.match(r'0[1-9]_',q.name)}
assert sorted(dep)==['%02d'%i for i in range(1,10)]
assert root.resolve()==root and not root.is_symlink()
token=root/'.st12-edition'
if root.exists():
    assert token.is_file() and token.read_text()=='ST12', 'Select a new edition name'
else:
    root.mkdir(parents=True);token.write_text('ST12')
cache.mkdir(exist_ok=True)
for d in dep.values():d.mkdir(exist_ok=True,parents=True)
logs=cache/'logs';logs.mkdir(exist_ok=True)
# Never use the authored deliverable directory as the output for a re-render.
for q in (base/'production').rglob('*'):
    if q.is_file() and '__pycache__' not in q.parts and not q.name.startswith('.'):
        dest=root/q.relative_to(base);dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(q,dest)
for q in (base/'deliverables').rglob('*'):
    if q.is_file() and (q.name in ('说明.md','排演说明.md','模型使用.md','素材使用.md','ST12_排演工作簿.xlsx') or q.parent.name.startswith('07_海报') and q.suffix=='.png'):
        shutil.copyfile(q,root/q.relative_to(base))
scripts=Path('production/scripts')
blender=os.getenv('BLENDER','/Applications/Blender.app/Contents/MacOS/Blender' if sys.platform=='darwin' else 'blender')
env=os.environ.copy()
for key in ['FAST','AUDITION','REWRITE','RESUME','DEST','SAMPLES','W','H','ENGINE','CARD_W','PYTHONPATH']:env.pop(key,None)
env['XDG_CACHE_HOME']=str(cache)
master=dep['04']/'ST12.blend'
dark=dep['04']/'ST12_低照度预演.blend'
archive=dep['04']/'ST12_旧带源镜头.blend'
intro=dep['04']/'ST12_片头与片尾.blend'
portrait=dep['04']/'ST12_竖版预告.blend'
desk=dep['04']/'ST12_走位排演.blend'
resume={'RESUME':'1'} if options.continue_frames else {}
def run(tag,args,**custom):
    log=logs/(tag+'.log')
    print('→',tag,flush=True)
    with log.open('wb') as f:
        v=sp.run(list(map(str,args)),stdout=f,stderr=sp.STDOUT,cwd=root,env={**env,**custom})
    if v.returncode:
        print(log.read_text(errors='replace')[-2000:],flush=True);raise SystemExit(v.returncode)
def py(s,*args,tag=None):
    run(tag or s,[sys.executable,scripts/(s+'.py'),*args])
def blender_run(s,*args,model=None,tag=None,**kw):
    run(tag or s,[blender,'-b','--factory-startup','--python-exit-code','1',*([model] if model else []),'-P',scripts/(s+'.py'),'--',*args],**kw)
def portable(s='base'):
    py('portable',s,tag='prepare-'+s)
    blender_run('nativecheck','portable',tag='verify-'+s)
    py('portable','install',tag='install-'+s)
def source():
    py('printroom')
    run('print-to-texture',['pdftoppm','-f','1','-l','4','-scale-to','1400','-png',dep['06']/'平面置景'/'ST12_平面置景.pdf',cache/'stock'])
    py('score')
def model():
    blender_run('blend')
    blender_run('kinematics')
    blender_run('inserts')
    blender_run('archive','write',model=master)
    portable()
def parts():
    blender_run('artfiles')
    portable('studio')
    blender_run('studio','check',tag='check-parts')
    blender_run('meshpack',model=master)
    py('viewer')
    py('machine')
def planning():
    for j in ['score','dispatch','lane','motion','mechanics','verify_space','field']:py(j)
    py('circulation','publish')
    py('conduct')
    py('cad')
    blender_run('sightpack',model=master)
    py('sight','full')
    py('sight','publish',tag='publish-sight')
    py('basinview')
def check3d():
    py('labels')
    blender_run('blocking','save')
    blender_run('backflow','save')
    blender_run('inserts','portrait',tag='portrait')
    blender_run('lowlight','save',model=master)
    portable('extra')
    blender_run('nativecheck')
    blender_run('overlaps','strict',model=master)
    blender_run('windowcheck',model=master)
    blender_run('walkpack',model=master)
def sound():
    py('sound')
    py('ambience')
    py('hearing')
def plates():
    blender_run('shaft_art',model=master,**resume)
    py('shaft')
    blender_run('archive','render',model=master,tag='raw-archive',SAMPLES='6',**resume)
    blender_run('shadow',model=archive)
    py('tape','masks','P22','P14','G6')
    blender_run('backflow','render',tag='shadow-relief',**resume)
    py('relief')
    py('walk')
    run('walk-numerical',['node',scripts/'walkmath.cjs'])
def stills():
    blender_run('studio','all',tag='studio',**resume)
    shutil.copyfile(cache/'studio/cast.jpg',dep['04']/'角色对照.jpg')
    blender_run('views','stills','matched',model=master,W='2560',SAMPLES='24',**resume)
    blender_run('views','sphere',model=master,tag='sphere',W='4096',SAMPLES='16',**resume)
    blender_run('render','105','357','626','865','1102','1330','1549','1777',model=dark,tag='matchDark',W='2560',SAMPLES='24',DEST='matchDark',**resume)
    blender_run('tabletop',model=desk)
    for j in ('metadata','shots','level','showbook','director','sides'):py(j)
def film():
    for scene,end,dest,quality in ((master,2736,'film',16),(intro,552,'inserts',16),(dark,1920,'dark',16)):
        blender_run('render','1-'+str(end),model=scene,tag=dest,W='1920',SAMPLES=str(quality),DEST=dest,**resume)
        assert all((cache/dest/('%04d.jpg'%i)).exists() for i in range(1,end+1)),dest
    blender_run('render','1-624',model=portrait,tag='vertical',W='1080',H='1920',SAMPLES='16',DEST='vertical',**resume)
    assert all((cache/'vertical'/('%04d.jpg'%i)).exists() for i in range(1,625))
def edit():
    py('metadata');py('video','all')
    py('video','dim','all',tag='dim')
    py('level','release','meter')
    py('trailer','cut')
    py('tease','cut')
def release():
    py('home','release')
    py('check','--seal','--decode')
if __name__=='__main__':
    print('Edition:',root,flush=True)
    for step in (stages if 'all' in options.stage else options.stage):
        globals()[step]()
    print('Done:',out)
