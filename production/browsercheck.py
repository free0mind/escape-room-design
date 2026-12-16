"""Exercise the offline deliverables in headless Chrome. The scripts only open local files."""
import argparse,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SUITE={'webtest':'all','walkmath':'','walkcheck':'','meshcheck':'all','machinecheck':'final','circulationcheck':'','conductcheck':'','hearingcheck':'','lanecheck':'','eyescheck':'','basincheck':'','homecheck':'release','levelcheck':'release'}
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--preview',action='store_true',help='Allow pending cuts or dim-light passes.')
    p.add_argument('checks',nargs='*',help=' '.join(SUITE))
    arg=p.parse_args()
    for k in arg.checks:
        if k not in SUITE:p.error(k)
    folder=HERE.parent/'.build'/'webchecks'
    folder.mkdir(exist_ok=True,parents=True)
    errs=[]
    for name in arg.checks or SUITE:
        flag=SUITE[name]
        if arg.preview and flag=='release':flag=''
        log=folder/(name+'.log')
        with log.open('wb')as out:
            v=subprocess.run(['node',str(HERE/'scripts'/(name+'.cjs')),*([flag]if flag else [])],cwd=HERE.parent,stdout=out,stderr=subprocess.STDOUT)
        if v.returncode:
            print('FAIL',name,log.read_text(errors='replace')[-1100:],flush=True)
            errs.append(name)
        else:print('PASS',name,flush=True)
    if errs:print('Required checks:',*errs);return 1
    return 0
if __name__=='__main__':sys.exit(run())
