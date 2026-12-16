"""Check an unmodified handoff against its included SHA-256 file. Standard library only."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,re,sys,unicodedata
def normal(s):return unicodedata.normalize('NFC',s)
def digest(f):
    x=hashlib.sha256()
    with f.open('rb') as h:
        for z in iter(lambda:h.read(1<<20),b''):x.update(z)
    return x.hexdigest()
def audit(root,strict=False):
    manifest=root/'SHA256SUMS.txt'
    if not manifest.is_file() or manifest.is_symlink():raise ValueError('未找到清单，请确认指向整个交付目录。')
    entries={}
    for i,line in enumerate(manifest.read_text(encoding='utf-8').splitlines(),1):
        key,sep,path=line.partition('  ');rel=PurePosixPath(path);label=normal(path)
        if not sep or not re.fullmatch('[0-9a-f]{64}',key) or not path or path!=rel.as_posix() or rel.is_absolute() or '..' in rel.parts or label in entries:raise ValueError('清单第 %d 行无效'%i)
        entries[label]=key
    if not entries:raise ValueError('没有可供校验的条目。')
    seen=set();size=0;bad=[];extra=[]
    for f in root.rglob('*'):
        rel=f.relative_to(root)
        if any(z.startswith('.')for z in rel.parts) or f==manifest:continue
        if f.is_symlink():bad.append('跳过符号链接  '+rel.as_posix());continue
        if not f.is_file():continue
        name=normal(rel.as_posix())
        if name in seen:bad.append('同名  '+name);continue
        seen.add(name)
        if name not in entries:extra.append(name);continue
        if digest(f)!=entries[name]:bad.append('内容已变  '+name)
        size+=f.stat().st_size
    bad.extend('缺失  '+x for x in sorted(entries.keys()-seen))
    if strict:bad.extend('额外文件  '+x for x in sorted(extra))
    return len(entries),size,bad,extra
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]/'deliverables')
    p.add_argument('--strict',action='store_true',help='将未列入清单的普通文件也报告为错误。')
    a=p.parse_args()
    try:n,size,bad,extra=audit(a.root,a.strict)
    except (ValueError,OSError)as err:print(err,file=sys.stderr);return 2
    if bad:
        print(*bad,sep='\n',file=sys.stderr);return 1
    print('已核对 %d 项，%.1f MB。另有 %d 项未列入清单。'%(n,size/1e6,len(extra)))
    return 0
if __name__=='__main__':raise SystemExit(main())
