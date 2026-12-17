"""Remove Blender's default local home folder string in copies of our two exports.
Use only after publish.py. Never touches source projects or user-authored files.
Follow with native.py, which fully re-opens each generated file.
"""
from plan import *
import subprocess as sub,os,hashlib,shutil
def pack(src):
    uid=os.fsencode(Path.home())
    raw=sub.check_output(['zstd','-qdc',str(src)])
    assert raw.startswith(b'BLENDER') and b'ENDB'in raw[-90:]
    if uid+b'\x00' not in raw:return
    assert raw.count(uid+b'\0')<4 and b'.build/' not in raw
    dst=raw.replace(uid+b'\0',b'//'.ljust(len(uid)+1,b'\0'))
    assert len(raw)==len(dst) and uid not in dst
    hold=TEMP/'native'/('unscrubbed-'+src.name);hold.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(src,hold)
    tmp=TEMP/'native'/'scrub.blend'
    tmp.write_bytes(sub.check_output(['zstd','-qc','-5'],input=dst))
    assert sub.check_output(['zstd','-qdc',str(tmp)])==dst
    os.replace(tmp,src);print(src.name,hashlib.sha256(dst).hexdigest()[:16])
if __name__=='__main__':
    for f in list(D['04'].glob('*.blend'))+list(D['05'].glob('机电演示_*.blend')):pack(f)
