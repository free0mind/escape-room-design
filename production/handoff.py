#!/usr/bin/env python3
"""Build two local handoffs, then compare every archived file to its input."""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED,ZipInfo
import hashlib,os,time,unicodedata
from verify import audit,digest

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'deliverables'
PR=OUT/'07_海报'
PUBLIC=('A_铝罐.png','B_换天气.png','十二号站_无剧透预告.mp4','十二号站_无剧透预告.srt')
TEAM='十二号站_完整交付.zip'
PROMO='十二号站_无剧透物料.zip'
SOURCES={'.py','.html','.js','.cjs','.txt','.cpp','.md','.mjs'}
STORED={'.jpg','.png','.mp4','.m4a','.blend','.pdf'}
def stream_hash(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(2**20),b''):h.update(block)
    return h.hexdigest()
def team():
    _,_,issues,_=audit(OUT,strict=True)
    if issues:raise ValueError(issues)
    yield from [BASE/'README.md',BASE/'.gitignore',BASE/'.gitattributes',BASE/'.agents/skills/live-escape-direction/SKILL.md']
    for root in (BASE/'production',OUT):
        for f in sorted(root.rglob('*')):
            if not f.is_file() or any(i.startswith('.') or i=='__pycache__' for i in f.relative_to(root).parts):continue
            if root==OUT or f.suffix in SOURCES:yield f
def produce(archive,top,entries):
    expected={}
    with ZipFile(archive,'x',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for src,rel in entries:
            name=unicodedata.normalize('NFC',(PurePosixPath(top)/rel).as_posix())
            if src.is_symlink() or not src.is_file() or src.resolve()!=src or name in expected or '..' in PurePosixPath(name).parts:raise ValueError(src)
            zi=ZipInfo(name,time.localtime(src.stat().st_mtime)[:6])
            zi.compress_type=ZIP_STORED if src.suffix in STORED else ZIP_DEFLATED
            zi.create_system=3;zi.external_attr=0o100644<<16
            h=hashlib.sha256()
            with src.open('rb') as f,z.open(zi,'w') as out:
                for block in iter(lambda:f.read(2**20),b''):h.update(block);out.write(block)
            expected[name]=h.hexdigest()
    with ZipFile(archive,'r') as z:
        if z.namelist()!=list(expected):raise ValueError(archive)
        for name,value in expected.items():
            with z.open(name,'r') as stream:
                if stream_hash(stream)!=value:raise ValueError(name)
    print(archive.name,len(expected),'files',archive.stat().st_size,'bytes',digest(archive),flush=True)
def main():
    # Output stays out of Git. Keep the player release on an explicit allowlist.
    with TemporaryDirectory(dir=BASE) as folder:
        temp=Path(folder)
        produce(temp/TEAM,'十二号站',((src,src.relative_to(BASE)) for src in team()))
        produce(temp/PROMO,'十二号站_无剧透物料',((PR/name,name) for name in PUBLIC))
        for name in (TEAM,PROMO):os.replace(temp/name,BASE/name)
if __name__=='__main__':main()
