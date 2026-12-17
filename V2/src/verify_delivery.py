"""Re-read the actual files, without invoking a renderer or replacing sources.
Default writes a test report in .build/v2. 'export' requires every program.
Use 'decode' to run full ffmpeg decodes, not just frame and stream checks.
A cached pass only reuses results for the same SHA-256 and same test revision.
"""
from plan import *
from preflight import sha
from collections import Counter
from fractions import Fraction
from xml.etree import ElementTree as ET
from PIL import Image
from pypdf import PdfReader
import csv,hashlib,struct,gzip,base64,subprocess,wave,re,zipfile,gc,itertools,statistics
P=D['04']
release='export' in sys.argv
decode='decode' in sys.argv or release
STATS={}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jscode(p):return json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
def rows(p,n=None):
    with p.open('r',encoding='utf-8-sig',newline='')as f:r=list(csv.DictReader(f))
    assert r and (n==None or len(r)==n),(p,len(r),n)
    return r
def emit(k,entry):
    print('VERIFIED',k,str(entry)[:200],flush=True);STATS[k]=entry
def textplot():
    base=read(D['02']/'show.json');ver={}
    sd=D['02']/'走位';names=[]
    assert (base['duration'],base['parts'],len(base['roles']))==(4200,[1170,1890],5)
    for name,story in [('贯通',base),('北侧',read(sd/'北侧_时间轴.json')),('内循环',read(sd/'内循环_时间轴.json'))]:
        basepath='' if name=='贯通' else name+'_'
        path=read(sd/(basepath+'轨迹.json'))
        assert len(path['paths'])==12
        for k,steps in path['paths'].items():
            assert steps[0][0]==0 and steps[-1][0]==4200
            assert all(a[0]<b[0] for a,b in zip(steps,steps[1:])),(name,k)
            if name=='内循环':
                assert all(0<=x<=15 and 0<=y<=10 for _,x,y in steps),(k,name)
        cues=story['cues'];assert len(cues)==len({q['id']for q in cues})==186
        starts=[(q['start'],q['end'],q['track'])for q in cues]
        assert sorted(starts)==sorted((q['start'],q['end'],q['track'])for q in base['cues'])
        tracks={}
        for lane in 'AB':
            track=sorted((q for q in cues if q['track']in (lane,'ALL')),key=lambda q:q['start'])
            assert track[0]['start']==0 and track[-1]['end']==4200 and len(track)==159
            assert all(a['end']==b['start']and a['end']>a['start']for a,b in zip(track,track[1:]))
            assert all(q['duration']==q['end']-q['start']for q in track)
            solo=sum(q['duration']for q in track if not q['near'])
            assert solo==story['stats'][lane]['no_near'] and solo/4200>=.4
            for q in track:
                assert q['track']==(lane if 1170<=q['start']<1890 else 'ALL')
                assert all(q['start']<=v['at']<=q['end'] for v in q['beats']),(q['id'],q['beats'])
            tracks[lane]={'连续秒':4200,'分段':len(track),'身旁无可对话演员秒':solo,'百分比':round(solo/42,2)}
        makeup=rows(D['01']/('换装时间预算'+(''if name=='贯通'else '_'+name)+'.csv'))
        remain=[float(r['余量秒'])for r in makeup]
        assert min(remain)>=0
        assert all(float(r['窗口秒'])==float(r['试排目标秒'])+float(r['余量秒'])for r in makeup)
        lines=[(v['kind'],v['at'],v['text'])for q in cues for v in q['lines']]
        assert not names or sorted(lines)==sorted(names),name
        names=lines
        ver[name]={'演出段':len(cues),'提示点':sum(len(q['beats'])for q in cues),'分路':tracks,'换装及休整窗口':len(makeup),'最小纸面余量秒':min(remain)}
    assert len(rows(D['02']/'分秒提示.csv'))==ver['贯通']['提示点']
    assert len(names)==86 and Counter(q[0]for q in names)=={'现场':68,'录音':18}
    cuts=[q['start']for q in base['cues']if q['cut']]
    assert len(cuts)==8 and cuts.count(1598)==2
    for ext in ('pdf','md'):
        p=D['01']/('十二号站_玩家视角完整剧情.'+ext)
        assert sha(p)==sha(BASE/'output'/p.name)
    assert len(PdfReader(BASE/'output'/'十二号站_玩家视角完整剧情.pdf').pages)==11
    doc=(BASE/'output'/'十二号站_玩家视角完整剧情.md').read_text()
    assert '警察' not in doc and '救护车'not in doc
    with zipfile.ZipFile(D['02']/'联排工作簿.xlsx')as w:
        sheets=[k for k in w.namelist()if re.fullmatch('xl/worksheets/sheet[0-9]+.xml',k)]
        formulas=sum(t.tag.endswith('}f')for k in sheets for t in ET.fromstring(w.read(k)).iter())
        assert len(sheets)==7 and formulas==202
    emit('场记与分路',ver)
    emit('开本与录音',dict(口语及声音提示=dict(Counter(q[0]for q in names)),分路秒=base['parts'],预演起秒=cuts,工作表=len(sheets),公式=formulas))
def geometry():
    reg=rows(P/'原生工程回读.csv',247)
    actors={}
    assert {p.relative_to(OUT).as_posix()for p in OUT.rglob('*.blend')}=={r['交付目录下路径']for r in reg}
    for r in reg:
        p=OUT/r['交付目录下路径']
        assert int(r['字节'])==p.stat().st_size and r['SHA256']==sha(p),p.name
        if r['独立编号'] in tuple('VNMLU'):actors[r['独立编号']]=int(r['骨骼累计'])
    assert len(actors)==5 and set(actors.values())=={37}
    group=next(r for r in reg if r['文件']=='十二号站_制作总工程')
    records=rows(P/'单体总索引.csv',232)
    issued=set()
    for r in records:
        p=P/r['工程相对路径'];pr=P/r['图相对路径']
        assert sha(p)==r['SHA256'] and p.stat().st_size==int(r['字节'])and pr.is_file()
        issued.add(r['号'])
    assert len(issued)==232
    dark=read(P/'场景图/视点.json')
    assert len(dark)==21
    for d in dark.values():
        for k in ('bright','dark'):assert (P/'场景图'/d[k]).is_file()
    emit('Blender 回读',dict(原生文件=len(reg),单体=len(issued),单体原网格三角面=sum(int(r['三角面'])for r in records),逐角色骨骼=actors,场景图明暗对=len(dark),总工程={k:int(group[k])for k in ('场景','相机对象','不同骨架数据','骨架对象','内嵌图像','相对图像')}))
    glbs={}
    for r in rows(P/'通用模型/交换模型索引.csv',5):
        p=P/'通用模型'/r['文件']
        with p.open('rb')as f:
            magic,ver,n,j,tag=struct.unpack('<4sIII4s',f.read(20))
            assert magic==b'glTF' and ver==2 and n==p.stat().st_size==int(r['字节'])and tag==b'JSON'
            v=json.loads(f.read(j))
            assert not any(o.get('uri')for o in v['buffers']+v['images'])
            assert all(0<=q['mesh']<len(v['meshes'])for q in v['nodes']if 'mesh'in q)
            assert all(t.get('mode',4)==4 for m in v['meshes']for t in m['primitives'])
            idx=sum(v['accessors'][t['indices']]['count']for m in v['meshes']for t in m['primitives'])
            geom={'三角面':idx//3,'动作':len(v.get('animations',[])),'骨骼组':len(v.get('skins',[])),'材质':len(v['materials']),'贴图':len(v['images'])}
            assert all(int(r[k])==val for k,val in geom.items()),(p.name,geom)
            length,type0=struct.unpack('<I4s',f.read(8))
            assert type0==b'BIN\0' and f.tell()+length==p.stat().st_size
            glbs[p.name]=geom
    emit('交换模型',glbs)
    proof=rows(P/'交互/空场自动行走.csv',72)
    assert len({(q['起点'],q['终点'])for q in proof if q['起点']!=q['终点']})==72
    data=jscode(P/'交互/踏勘.js')
    assert sha(P/'交互/geometry.js')==data['sha256']
    assert len(gzip.decompress(base64.b64decode(data['shadow'])))==len(data['lamps'])*6*256*256*2
    turns=rows(P/'交互/跟场转向抽检.csv',21)
    assert sum(int(u['大于7.5度步数'])for u in turns)==0
    sight=rows(P/'交互/视野裁剪抽检.csv',140)
    assert all(int(r['变化通道值数'])==int(r['图形错误码'])==0 for r in sight)
    emit('交互页抽检',dict(空场有向路线=72,空场相机步进=sum(int(r['24fps步进帧'])for r in proof),逐人转向相邻帧对=sum(int(r['相邻帧对'])for r in turns),最大单步夹角度=max(float(r['最大单步夹角度'])for r in turns),几何裁剪对照画面=len(sight),画面差异数=0,投影视线抽查行=len(rows(D['03']/'表格/11_投影视域抽查.csv',272)),七人眼位抽查行=len(rows(D['03']/'表格/10_七人眼位复排.csv',840))))
def equipment():
    bank=read(D['05']/'逻辑接口.json')
    chosen={}
    for sheet,n in [('两套详模部件',40),('动作窗口',18),('功能信号表',194),('桌面状态推演',344),('演出触发与回报',59)]:
        chosen[sheet]=len(rows(D['05']/(sheet+'.csv'),n))
    assert len(bank['windows'])==18
    d=rows(D['05']/'十秒刚体取样.csv',482)
    assert all(int(q['所检跨组相交对'])==0 for q in d)
    assert {p.stem for p in (D['05']/'电气功能图').glob('*.svg')}=={f'E{i:02d}'for i in range(14)}
    for k in ('T1','T2'):
        seq=[int(r['帧']) for r in d if r['机型']==k]
        assert seq==list(range(180,421))
    emit('机电文件',dict(**chosen,电气图=14,每机检查姿态=241,取样中所检跨组相交对=0))

CACHE=TEMP/'recheck'
CACHE.mkdir(exist_ok=True)
def memo(p,fn):
    import inspect
    version=hashlib.sha256((inspect.getsource(fn)+inspect.getsource(streams)).encode()).hexdigest()[:18]
    file=CACHE/(version+'-'+sha(p)+'.json')
    if file.exists():return read(file)
    out=fn(p)
    savej(file,out)
    return out
def survey(p):
    import os
    os.environ.setdefault('XDG_CACHE_HOME',str(TEMP/'tmp'))
    import ezdxf
    d=ezdxf.readfile(p);m=d.modelspace();a=d.audit()
    assert d.units==4 and not a.errors and not a.fixes and len(m)>1,p.name
    count={'尺寸':len(m.query('DIMENSION')),'图元':len(m)}
    if p.name.startswith('AX3'):
        import numpy as np
        ref={q['块']:q for q in rows(D['03']/'表格/08_立体图块.csv',321)}
        inv=read(P/'inventory.json')
        assembly=m.query('INSERT')
        assert len(assembly)==len(ref)
        seen=set();total=0;maxdelta=0;maxsize=0
        for b in assembly:
            nm=b.dxf.name;anchor=ref[nm];key=anchor['ID']
            seen.add(nm)
            o=np.array(b.dxf.insert)
            maxdelta=max(maxdelta,float(np.linalg.norm(o-[float(anchor[k])for k in ('Xmm','Ymm','Zmm')])))
            parts=d.blocks.get(nm)
            z=math.radians(b.dxf.rotation)
            trans=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1.]])
            ext=[];n=0
            for e in parts:
                assert e.dxftype()=='MESH'
                points=np.array(e.vertices.values).reshape(-1,3)@trans.T+o
                assert np.isfinite(points).all()
                n+=len(e.faces);ext.extend([points.min(0),points.max(0)])
            assert n==int(anchor['细分前面数'])
            if key in inv:
                db=np.array([np.min(ext,axis=0),np.max(ext,axis=0)])-np.array(inv[key]['bbox'])*1000
                maxsize=max(maxsize,float(np.max(np.abs(db))))
            total+=n
        assert len(seen)==321 and total==928250 and maxsize<.55 and maxdelta<.0015,(maxsize,maxdelta)
        count['立体']={'图块':len(seen),'面数':total,'图块锚点最大偏差毫米':round(maxdelta,6),'独立资产外框最大偏差毫米':round(maxsize,6)}
    return count
def cad():
    data={}
    for k,total in [('03',33),('05',14)]:
        files=sorted(D[k].rglob('*.dxf'))
        assert len(files)==total
        # AX3 additionally compares against two other live tables, so always
        # repeat its geometry comparison even when the DXF is unchanged.
        results=[survey(p)if p.name.startswith('AX3')else memo(p,survey) for p in files]
        data[D[k].name]={'DXF':total,'图元':sum(q['图元']for q in results),'尺寸':sum(q['尺寸']for q in results),'单位':'毫米','错误及修复':0}
        data[k] = next((r['立体']for r in results if '立体'in r),None)
    assert data.pop('05') is None
    data['AX3']=data.pop('03')
    assert data['03_CAD']['尺寸']==242 and data['05_机电']['尺寸']==63
    emit('CAD 回读',data)
def streams(p):
    return json.loads(subprocess.check_output(['ffprobe','-hide_banner','-v','error','-of','json','-show_streams',str(p)]))['streams']
def decode_full(p):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(p),'-threads','1','-map','0:v?','-map','0:a?','-f','null','-'],check=True)
    return {'decoded':True}
def audio(p):
    a=streams(p);assert len(a)==1
    m=a[0];assert m['codec_type']=='audio'and int(m['channels'])==2
    sr=int(m['sample_rate']);duration=float(m['duration'])
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(p),'-c:a','pcm_f32le','-f','f32le','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as proc:
        sha0=hashlib.sha256();n=0
        while chunk:=proc.stdout.read(1048576):
            n+=len(chunk);sha0.update(chunk)
        assert proc.wait()==0 and abs(n/8/sr-duration)<.045,(p.name,duration,n/8/sr)
    return dict(rate=sr,channels=2,seconds=duration,frames=n//8,pcm=sha0.hexdigest())
def sound():
    g=D['06']
    flac=sorted((g/'配乐').glob('*.flac'))
    summary={}
    assert len(flac)==12
    for p in flac:
        restore=p.parent/'分谱'/p.with_suffix('.mid').name
        assert restore.is_file()and restore.read_bytes().startswith(b'MThd')
        s=memo(p,audio);assert s['seconds']>2
        summary[p.stem]=round(s['seconds'],3)
    tests=read(g/'声场/排练声场校验.json')
    sums={}
    for tag,v in tests.items():
        path=g/'声场'/('七十分钟_'+tag+'.m4a')
        obs=memo(path,audio)
        assert obs['rate']==v['rate']==32000 and obs['frames']==v['frames']==134400000 and obs['seconds']==4200
        n=len(rows(g/f'声场/{tag}_拟音落点.csv'))
        assert n==v['events']
        sums[tag]=dict(秒=4200,每声道样本=obs['frames'],拟音落点=n,制作机PCM回读对照=obs['pcm']==v['sha256'],参考峰值dB=v['peak'])
    wav=list(g.rglob('*.wav'));assert len(wav)==160
    for f in wav:
        with wave.open(str(f),'rb')as a:
            assert a.getnframes()>0 and len(a.readframes(a.getnframes()))==a.getnframes()*a.getnchannels()*a.getsampwidth()
    emit('声音',dict(配乐秒数=summary,拟音WAV=len(wav),声场=sums,真人待录=len(rows(g/'声场/人声回填.csv',18))))
def video():
    expected={}
    for p in rows(D['08']/'镜头表.csv',8):
        for label in ('检视','压光'):
            expected[D['08']/p[label]]=(24,10,1920,1080)
    reels=D['06']/'放映'
    for q in read(reels/'放映表.json'):
        expected[reels/q['file']]=(12,q['duration'],1280 if q['id']=='Q4a'else 960,720)
    for nm,dt in [('展示摄影_29秒',29),('空场摄影_60秒',60)]:
        expected[P/(nm+'.mp4')]=(24,dt,1920,1080)
    for tag in ['T1','T2']:expected[D['05']/f'机电演示_{tag}.mp4']=(24,20,1920,1080)
    expected[D['07']/'十二号站_先导片.mp4']=(24,30,1080,1920)
    expected[D['09']/'十二号站_完整介绍.mp4']=(24,180,1920,1080)
    files=set(OUT.rglob('*.mp4'))
    assert len(expected)==38 and files.issubset(expected),files-set(expected)
    if release:assert set(expected)==files,sorted(p.name for p in set(expected)-files)
    totals=Counter();counts=Counter()
    for p in sorted(files):
        fps,dt,w,h=expected[p];meta=streams(p)
        v,=[k for k in meta if k['codec_type']=='video']
        a=[k for k in meta if k['codec_type']=='audio']
        assert (v['codec_name'],v['width'],v['height'],Fraction(v['avg_frame_rate']),int(v['nb_frames']))==('h264',w,h,fps,dt*fps),p.name
        assert abs(float(v['duration'])-dt)<.002 and len(a)==int(fps==24),p.name
        if a:
            s=a[0];assert s['codec_name']=='aac'and int(s['sample_rate'])==48000 and s['channels']==2 and abs(float(s['duration'])-dt)<.04,p.name
        if decode:assert memo(p,decode_full)['decoded']
        totals[p.relative_to(OUT).parts[0]]+=dt*fps;counts[p.relative_to(OUT).parts[0]]+=1
    for poster in ('A_铝罐.png','B_镜头里的人.png'):
        with Image.open(D['07']/poster)as im:assert im.size==(1024,1536)
    cert={}
    if release:
        pair=rows(P/'全景同帧复核.csv',16)
        frames=rows(D['08']/'逐帧复核.csv',16)
        tables=rows(D['08']/'镜头表.csv',8)
        views=rows(P/'全景相机.csv',8)
        keys={x+str(i)for i in range(1,9)for x in 'BD'}
        assert {row['场景']for row in pair}==keys
        assert {row['版本']+row['编号']for row in frames}==keys
        for f in frames:
            idx=int(f['编号'])-1
            film=D['08']/tables[idx]['检视'if f['版本']=='B'else'压光']
            assert int(f['帧数'])==240 and int(f['字节'])==film.stat().st_size
        for f in pair:
            idx=int(f['场景'][1:])-1
            assert f['源帧 1']==views[idx]['源帧 1']
            assert (int(f['宽']),int(f['高']))==(4096,2048)
            assert int(f['局部检查窗数'])>0 and int(f['比值低于 0.75 的窗数'])==0
        vertical=rows(D['09']/'竖屏取景复核.csv',480)
        shots=rows(D['07']/'先导片摄影表.csv',7)
        assert len({int(f['先导片帧 0'])for f in vertical})==480
        for shot in shots:
            take=[f for f in vertical if f['机位']==shot['机位']]
            assert len(take)==int(shot['帧数'])
            for i,f in enumerate(take):
                assert int(f['原工程帧 1'])==int(shot['镜头首帧 1'])+i
                assert int(f['先导片帧 0'])==int(shot['成片入帧 0'])+i
                assert int(f['共视采样点'])>50000 and float(f['平均灰度差'])<5
        assert len(PdfReader(P/'十二号站_模型摄影集.pdf').pages)==28
        cert=dict(玩家影片帧数=sum(int(x['帧数'])for x in frames),
                  全景与原片对照=len(pair),全景局部检查窗数=sum(int(x['局部检查窗数'])for x in pair),
                  竖屏机位=len(shots),竖屏与原片对照帧数=len(vertical))
    emit('影片',dict(片数=len(files),整片解码=decode,逐区片数=dict(counts),逐区总帧=dict(totals),已制海报=2,**cert))
def check():
    todo=[k for k in ('textplot','geometry','cad','equipment','sound','video')if k in sys.argv]
    STATS['范围']='校对交付文件与数字模型。桌面试走、图形和信号检查不能替代真人试排、工程审查或场地验收。'
    for f in (textplot,geometry,cad,equipment,sound,video):
        if not todo or release or f.__name__ in todo:f()
    if release:assert len(STATS)==10
    savej((OUT if release else TEMP)/'校验结果.json',STATS)
if __name__=='__main__':check()
