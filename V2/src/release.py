"""Create the three local distribution archives from the signed-off tree.
This does not create a commit, publish anything or change any licence.
"""
from preflight import BASE,D,OUT,TEAM,HD,TEMP,NAME,files,checksums,sha
from pathlib import Path,PurePosixPath
import os,sys,shutil,hashlib,unicodedata,zipfile,json,subprocess,re
root=BASE.parent
prefix='十二号站'
names={'public':'无剧透物料','screen':'合作放映','all':'完整交付'}
tops={'public':'无剧透物料_第二版','screen':'合作放映_第二版','all':'第二版'}
fixed=('WORK-ADOPTION.md','WORK-ADOPTION-A1.md')
def zipname(k):return BASE/(prefix+'_'+names[k]+'.zip')
def notices():
    docs=files(root/'licenses/ai-context')
    assert len(docs)==9
    assert 'ST12-A2'in (root/fixed[0]).read_text()
    assert 'ST12-A1'in (root/fixed[1]).read_text()
    return {f.relative_to(root).as_posix():f for f in [*(root/j for j in fixed),*docs]}
def sha256(src):return hashlib.sha256(src).hexdigest()if isinstance(src,bytes)else sha(src)
def listed_paths(key):
    pool=notices()
    if key=='public':
        p=D['07'];v=p/'十二号站_先导片.mp4'
        for f in (p/'A_铝罐.png',p/'B_镜头里的人.png',v,v.with_suffix('.srt'),v.with_suffix('.vtt')):pool[f.name]=f
        pool['打开前.txt']='十二号站　第二版\n\nA、B 两张海报和三十秒竖屏先导片可供选片。片中已有画面文字，字幕文件供剪接参考。\n\n随附的作品协议和采用配置请一并保留。授权状态见 WORK-ADOPTION.md。\n'.encode('utf-8-sig')
    if key=='screen':
        checklist=['index.html','放映封面.jpg','十二号站_随身看景.html','十二号站_合作伙伴介绍_分享版.mp4','十二号站_合作伙伴介绍.srt','十二号站_合作伙伴介绍.vtt','演示索引.csv']
        pool.update({x:TEAM/x for x in checklist})
        # This viewer travels without the 3D archive or the HD movie.
        html=(TEAM/'index.html').read_text()
        html=html.replace('<source src="'+HD+'" type="video/mp4">','')
        html=re.sub(r'const roots=new Image\(\);[^\n]+?roots\.src=.*?;', '',html)
        html=re.sub(r'<a class="filelink with"[^>]*>.*?</a>', '',html)
        assert html.count('<source ')==1 and HD not in html and 'roots.src'not in html
        pool['index.html']=html.encode()
        pool['打开前.txt']='十二号站　第二版　／　合作放映　／　含结局\n\n请先解压，打开 index.html，或点开分享版 MP4。片长六分钟，可按十九节跳看或循环。\n《十二号站_随身看景.html》约 12 MB，可单独打开，支持在九个位置看景和查看 232 件模型。请用支持 WebGL 2 的浏览器打开。\n需要联排和原工程时请使用完整交付包。\n\n随附的作品协议和采用配置请一并保留。授权状态见 WORK-ADOPTION.md。\n'.encode('utf-8-sig')
    if key=='all':
        for folder in (OUT,TEAM):checksums(folder)
        assert all(x.is_file() for x in (BASE/'README.md',BASE/'src/README.md',OUT/'index.html',TEAM/'index.html'))
        for f in files(BASE):pool[f.relative_to(root).as_posix()]=f
        for path in ('.gitattributes','.gitignore'):pool[path]=root/path
        pool['打开前.txt']=('十二号站　第二版　／　含结局\n\n请先完整解压，再打开 V2/deliverables/index.html。\n'
         '看合作影片，打开 V2/合作演示/index.html。\n读纯剧情，打开 V2/deliverables/01_剧本/玩家故事.html。\n'
         '制作与试排，先看 V2/README.md，再按本店后台条件选对应版本。\n\n'
         '本包保留相对文件路径。两套 SHA256SUMS.txt 覆盖交付目录和可分享的合作材料。根目录逐件校验表还覆盖本地放映母版（如附带）及其余文件。\n'
         '设备和空间资料用于创作、数字复排与专业深化讨论，禁止直接用于施工、接线或载人。\n\n'
         '随附的作品协议和采用配置请一并保留。授权状态见 WORK-ADOPTION.md。\n').encode('utf-8-sig')
    for n,x in pool.items():
        assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts
        if not isinstance(x,bytes):assert x.is_file()and not x.is_symlink() and x.stat().st_size,n
    return dict(sorted(pool.items()))
def unique(s):return unicodedata.normalize('NFC',s.casefold())
def archive(k):
    pool=listed_paths(k)
    stamp=prefix+'_'+tops[k]+'/'
    sums={name:sha256(src)for name,src in pool.items()}
    proof='SHA256_逐件.txt'
    pool[proof]=''.join(code+'  '+name+'\n'for name,code in sums.items()).encode()
    sums[proof]=sha256(pool[proof])
    assert len({unique(q)for q in pool})==len(pool)
    dest=zipname(k)
    work=TEMP/(dest.name+'.partial')
    # Fixed timestamps and no local metadata entries or symlinks.
    with zipfile.ZipFile(work,'w',allowZip64=True)as z:
        for j,(name,src)in enumerate(pool.items()):
            info=zipfile.ZipInfo(stamp+name,(2026,12,17,0,0,0))
            info.external_attr=0o100644<<16;info.create_system=3
            if PurePosixPath(name).suffix.lower()not in {'.mp4','.glb','.blend','.flac','.m4a','.png','.jpg','.xlsx'}:
                info.compress_type=zipfile.ZIP_DEFLATED
                info.compress_level=5
            with z.open(info,'w')as out:
                if isinstance(src,bytes):out.write(src)
                else:
                    with src.open('rb')as inp:shutil.copyfileobj(inp,out,1<<20)
            if j%300==0:print('WROTE',k,j+1,len(pool),flush=True)
    with zipfile.ZipFile(work)as z:
        assert len(z.infolist())==len(sums)
        for f in z.infolist():
            assert f.filename.startswith(stamp)
            n=f.filename[len(stamp):]
            with z.open(f)as src:assert hashlib.file_digest(src,'sha256').hexdigest()==sums[n],n
            assert not(f.flag_bits&1)
    # Atomically replace only after every member is re-read and hashed.
    os.replace(work,dest)
    summary=[dest.name,len(pool),dest.stat().st_size,sha(dest)]
    print('VERIFIED',*summary,flush=True)
    return summary
if __name__=='__main__':
    groups=sys.argv[1:]or list(names)
    assert all(s in names for s in groups),list(names)
    summary=[archive(k)for k in groups]
    (TEMP/'archives.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
