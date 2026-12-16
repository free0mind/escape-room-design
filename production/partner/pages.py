"""Rasterise only the selected source pages. Run before rendering the model desk."""
from pathlib import Path
import subprocess as sp
import sys
ROOT=Path(__file__).resolve().parents[2]
CACHE=ROOT/'.build/partner/doc'
CACHE.mkdir(exist_ok=True,parents=True)
docs={'director':'导演手册','actor':'演员分本','cad':'空间图册','mecha':'机关与电控原理','stage':'全程台本','journal':'试排记录','art':'平面置景'}
def path(kind):return next((ROOT/'deliverables').rglob('ST12_'+docs[kind]+'.pdf'))
def get(kind,n,px=2592):
    filename=CACHE/f'{kind}{n:02}'
    f=filename.with_suffix('.png')
    if not f.is_file():
        sp.run(['pdftoppm','-png','-singlefile','-scale-to',str(px),'-f',str(n),'-l',str(n),str(path(kind)),str(filename)],check=True)
    return f
if __name__=='__main__':
    for k,nums in {'director':[1,3,8,11,17,18,19,21,22],'actor':[1,14,30,50],'cad':[1,2,3,4,7,8,11,15,17],'mecha':[1,2,4,8],'stage':[1,24,35,36],'art':[1,3],'journal':[2,4]}.items():
        for n in nums:print(get(k,n,3200 if k in ('cad','actor','director','mecha') else 2380).name,flush=True)
