"""Read back the delivered files, independent of the generators.
python production/scripts/check.py            check a checkout
python production/scripts/check.py --preview  partial capture, no manifest
python production/scripts/check.py --decode   additionally decode every video and audio stream
python production/scripts/check.py --seal     write a new report & manifest after all checks
"""
from pathlib import Path
import argparse,hashlib,csv,collections,io,json,os,re,subprocess as sp,sys,unicodedata
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from PIL import Image
import ezdxf
from pypdf import PdfReader
from plan import BASE,BUILD,OUT,DEPT as D
def log(*a):print(*a,flush=True)
def read(p):return json.loads(p.read_text())
def records(p):
    with p.open(encoding='utf-8-sig',newline='') as s:rows=list(csv.reader(s))
    assert len(rows)>=2 and all(len(row)==len(rows[0]) for row in rows),p
    return rows[1:]
def digest(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def path(p):return unicodedata.normalize('NFC',p.relative_to(OUT).as_posix())
def walk():
    return sorted([p for p in OUT.rglob('*') if p.is_file() and not p.name.startswith('.') and p!=manifest and not re.search(r'\.blend\d+$',p.name)],key=path)
def norm(s):return re.sub(r'\s+','',s)
def verify_clock():
    score=read(D['02']/'show.json')
    cues=score['cues'];ids={r['id'] for r in cues}
    assert len(ids)==len(cues)==119 and len(set(r['from_s'] for r in cues))==101
    assert score['duration_s']==4200 and set(score['roles'])==set('PFVLM')
    for side in 'AB':
        for label in ['cues','rehearsal']:
            base=0
            selected=[r for r in score[label] if r['track'] in ('ALL',side)]
            for r in selected:
                assert base==r['from_s'] and r['to_s']>base,(side,r.get('id'))
                base=r['to_s']
            assert base==4200
            assert len(selected)==(101 if label=='cues' else 6)
    def parallel(side):return [(r['from_s'],r['to_s']) for r in cues if r['track']==side]
    split=parallel('A')
    assert split==parallel('B') and len(split)==18 and split[0][0]==1380 and split[-1][1]==2130
    cnt=collections.Counter();lines=[];vo=[];times=set()
    for r in cues:
        assert r['duration_s']==r['to_s']-r['from_s']
        assert all(r[q] for q in ('beat','zone','actors','player','gate','music','sfx','light','beats'))
        assert r['music'] in score['music']
        assert r['beats'][0]['offset_s']==0
        for token in ('beats','trigger','foley','buses','doubles','lx','manual_portals'):
            for b in r[token]:
                t=b['target_s' if token=='trigger' else 'at_s']
                assert r['from_s']<=t<r['to_s'],(r['id'],token,t)
                cnt[token]+=1
                if token=='beats':
                    assert b['next_s']>t and b['next_s']<=r['to_s']
                    if b['speaker']:
                        assert b['speaker'] in r['actors']
                        lines.append((b['clock'],score['roles'][b['speaker']],r['track'],r['id'],b['line']))
                    if b['voice_over']:vo.append(b['recording'])
                if token=='trigger':
                    assert b['xy_m'] and b['command'] and b['go'] in ('MASTER','FOLLOW_A')
                    if b['go']=='MASTER':
                        assert (t,b['id']) not in times
                        times.add((t,b['id']))
                    else:assert (t,b['id']) in times
                if token=='lx':assert b['group'] in score['lighting']['groups']
    assert cnt==dict(beats=700,trigger=36,foley=734,buses=82,doubles=9,lx=171,manual_portals=48),cnt
    assert len(lines)==135 and len(vo)==39 and len(times)==34
    assert len({v['take'] for v in vo})==39
    assert set(row[0] for row in records(D['02']/'全轨表.csv'))==ids
    assert collections.Counter(lines)==collections.Counter(tuple(row[:5]) for row in records(D['01']/'说话时点.csv'))
    assert len(records(D['01']/'近身与递物.csv'))==15 and len(records(D['01']/'取放与触点.csv'))==56
    assert len(records(D['02']/'内门门侧交接.csv'))==12
    chart=ET.parse(D['02']/'70分钟流程图.svg')
    assert {g.attrib.get('id') for g in chart.iter() if g.attrib.get('id','').startswith('Q')}==ids
    result['时间轴']=dict(duration_s=4200,cues=119,windows=101,paired=18,live=135,studio=39,requests_after_pairing=len(times),**cnt)
    log('Score:', result['时间轴'])
    return score,lines
def print_checks(score,lines):
    spec={'全程台本':(62,420,297),'导演手册':(24,240,320),'演员分本':(74,210,297),'试排记录':(8,210,297),'空间图册':(17,594,420),'机关与电控原理':(9,594,420),'平面置景':(6,297,420)}
    counts={}
    for p in OUT.rglob('*.pdf'):
        tag=p.stem.removeprefix('ST12_')
        n,w,h=spec[tag]
        pdf=PdfReader(p)
        assert len(pdf.pages)==n,(p,len(pdf.pages))
        alltext=[]
        for j,pg in enumerate(pdf.pages):
            assert [round(float(x)*25.4/72) for x in pg.mediabox[2:]]==[w,h]
            assert len(pg.get_contents().get_data())>1000,(tag,j+1)
            fonts=pg.get('/Resources',{}).get_object()
            for obj in fonts.get('/XObject',{}).values():
                allchecks(p,obj.get_object().get_data())
            text=norm(pg.extract_text())
            assert len(text)>10 and '\ufffd' not in text,(tag,j,text[:20])
            alltext.append(text)
        counts[tag]=n
        if tag=='全程台本':
            s=''.join(alltext)
            for r in score['cues']:assert r['id'] in s,(tag,r['id'])
            for e in lines:assert norm(e[-1]) in s,(tag,e)
        if tag=='试排记录':
            for row in records(D['02']/'内门门侧交接.csv'):
                assert row[0]+'.'+row[1] in alltext[1] and all(tm in alltext[1] for tm in row[2:6])
            for row in records(D['01']/'换装时间预算.csv'):
                assert row[1] in alltext[2] and row[2] in alltext[2]
            assert all(t in alltext[5] for t in ['25:21','29:39','29:40','29:44','29:51','32:23'])
            assert all(t in alltext[6] for t in ['第一次出现','为什么马拉特','谁先下的雨'])
            assert '替她打雷' not in alltext[6] and '替她打雷' in alltext[7]
        if tag=='演员分本':
            ranges=dict(P=(3,20),F=(21,42),V=(43,62),L=(63,68),M=(69,74))
            for k,(a,b) in ranges.items():
                s=''.join(alltext[a-1:b]);person=score['roles'][k]
                assert person in alltext[a-1]
                for r in score['cues']:
                    if k in r['actors']:assert r['id'] in s,(k,r['id'])
                for t,actor,track,cue,line in lines:
                    if actor==person:assert norm(line) in s and t in s,(k,cue,line)
    assert set(spec)==set(counts),counts
    result['纸本页数']=dict(sorted(counts.items()));log('PDF:',sum(counts.values()),'pages')
def cad_checks():
    files={}
    for n,ab,count in [('03','A',17),('05','M',5)]:
        dxf=sorted(D[n].glob('*.dxf'))
        assert [p.name[:3] for p in dxf]==[ab+'%02d'%i for i in range(1,count+1)]
        for p in dxf:
            doc=ezdxf.readfile(p);a=doc.audit()
            assert not a.has_errors and not a.has_fixes and doc.units==4,(p,a.errors,a.fixes,doc.units)
            ms=doc.modelspace();assert len(ms)>=12,(p,len(ms))
            files[p.name]=len(ms)
    r=read(D['03']/'走位点列.json');c=collections.Counter()
    assert set(r['runs'])==set('4567') and len(r['leaves'])==10 and sum(len(v['wings']) for v in r['leaves'].values())==14
    for n,run in r['runs'].items():
        for name,d in run['tracks'].items():
            data=d['p'];c[n]+=len(data)
            assert all(i[0]<=j[0] for i,j in zip(data,data[1:])),(n,name)
        a=sum(k.startswith('A') for k in run['tracks'])
        b=sum(k.startswith('B') for k in run['tracks'])
        assert a==int(n)//2 and a+b==int(n)
    assert sum(c.values())==3394
    assert len(records(D['03']/'内门扇逐段抽查.csv'))==184
    assert len(records(D['03']/'视线抽查.csv'))==396
    basin=records(D['03']/'北闸端盆.csv')
    assert len(basin)==len(r['basin']) and len(basin)>=40
    assert [p[:4]for p in basin]==[[f'{t//60:02d}:{t%60:02d}',*[str(round(v*1000))for v in (x,y,z)]]for t,x,y,z in r['basin']]
    sight=records(D['03']/'盆沿视线.csv')
    assert len(sight)==126 and len({(x[0],x[1],x[2]) for x in sight})==126
    assert all(0<=int(x[4])<=100 and x[6]=='是' for x in sight)
    assert [max(int(x[4])for x in sight if x[1]==u and x[2]=='1400') for u in ['U5','U6','U7']]==[59,73,92]
    assert min(int(x[2]) for x in records(D['03']/'端盆抽查.csv'))>0
    sleeves=records(D['03']/'端盆袖幅.csv')
    assert len(sleeves)==8 and [min(int(x[i]) for x in sleeves) for i in (2,3)]==[56,57]
    assert len(records(D['05']/'离线推演.csv'))==36
    if args.seal:
        sp.run(['node',str(BASE/'production/scripts/walkmath.cjs')],check=True)
        walk=read(BUILD/'walk-check.json')
        assert walk['touching']==56 and walk['kidsTotal']==22 and walk['steps']==92422
        result['跟场核对']=dict(routes=22,positions_with_endpoints=92422,focus_tests=396,hand_positions=56,grip_samples=walk['grip'],max_digital_yaw_dps=round(walk['yawRate'],2))
    result['DXF实体数']=dict(sorted(files.items()));result['走位点数']=dict(sorted(c.items()))
    log('CAD:',len(files),'DXF in mm;',sum(c.values()),'trajectory samples')
def allchecks(p,content):
    for word in private:
        assert word not in content,(p,'identity or workstation path')
def libraries():
    inv=read(D['04']/'inventory.json')
    assert len(inv)==83
    cast={k for k,v in inv.items() if v['room']=='CAST'}
    assert cast=={'M1','M2','P','F','L','V','L0'}
    assert abs(inv['M1']['size_m'][2]-2.5)<.002
    src={D['04']/v['file']:k for k,v in inv.items()}
    assert len(src)==83
    for p,k in src.items():
        assert p.is_file() and (D['04']/'预览'/(k+'.jpg')).is_file(),p
    allt=set(OUT.rglob('*.blend'))
    assert len(allt)==91
    raw_count=0
    for f in sorted(allt):
        raw=sp.check_output(['zstd','-qdc',str(f)])
        assert raw.startswith(b'BLENDER') and b'ENDB' in raw[-128:]
        raw_count+=1
        if f in src:
            name=src[f]
            assert name.encode() in raw and ('ITEM-'+name).encode() in raw if name not in cast else name.encode() in raw
        allchecks(f,raw)
    if args.seal:
        detail=read(BUILD/'verified-scenes.json')
        cache=read(BUILD/'studio'/'checked.json')
        assert len(cache)==83 and set(cache)==set(inv)
        assert all(cache[k]['count']==inv[k]['objects'] for k in inv)
        assert all(cache[k]['bones']==(16 if k in cast else 0) for k in inv)
        assert set(detail)=={path(f) for f in allt if f not in src}
        assert detail['04_Blender/ST12.blend']['objects']==5054
        assert detail['04_Blender/ST12_低照度预演.blend']['objects']==5137
        assert detail['04_Blender/ST12_竖版预告.blend']['frames']==624
        assert detail['04_Blender/ST12_回风替影.blend']['frames']==384
        assert len(read(BUILD/'window7-check.json'))==104
        result['Blender原生回读']=dict(standalone=83,rigs=7,bones_per_rig=16,check_frames_at_window=104,scenes=detail)
    result['Blender文件']=dict(total=raw_count,independent=83,props=70,wall_sets=6,characters=7)
    log('Blender:',raw_count,'archives')
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.urls=[]
    def handle_starttag(self,tag,attributes):
        for key,val in attributes:
            if key in ('href','src','poster','data-video','data-image') and val:self.urls.append(val)
def documents():
    pending=[];broken=[];count=0;images=0
    for f in walk():
        p=f.suffix
        if p in ('.jpg','.png'):
            with Image.open(f) as im:
                size=im.size;im.verify()
                if f.parent==D['07']:assert size==(1024,1536),(f,size)
            images+=1
        if p=='.csv':records(f)
        if p=='.json':read(f)
        if p=='.svg':ET.parse(f)
        if p not in ('.html','.md'):continue
        s=f.read_text()
        if p=='.html':
            h=Links();h.feed(s);h.close()
            refs=h.urls
            assert not re.search(r'__[A-Z]{3,}__',s),f
        else:refs=re.findall(r'\]\(([^)]*)\)',s)
        for ref in refs:
            link=urlsplit(ref)
            if not link.path or link.scheme in ('data','blob','https'):continue
            if link.scheme:broken.append((f.name,ref));continue
            dest=(f.parent/unquote(link.path)).resolve()
            if not dest.is_relative_to(OUT.resolve()):broken.append((f.name,ref));continue
            if not dest.exists():
                if args.preview and dest.suffix in ('.mp4','.csv'):pending.append(ref);continue
                broken.append((f.name,ref))
            if link.fragment.startswith('page=') and dest.suffix=='.pdf':
                assert 1<=int(link.fragment[5:])<=len(PdfReader(dest).pages)
            count+=1
    assert not broken,broken[:12]
    assert len(list(D['07'].glob('*.png')))==2
    assert len(list((D['04']/'场景图').glob('POV*.jpg')))==24
    result['本地引用']=dict(links=count,images=images,html=len(list(OUT.rglob('*.html'))))
    log('Static links:',count,'images:',images,'pending:',len(pending))
def lift_direction(score):
    """Check the apparent motion in the encoded films, separate from coordinates in Blender."""
    import cv2,numpy as np
    sources={w['key']:OUT/w['file'] for w in score['media']}
    observations={}
    for view,plate,offset,dy in [('POV02','G2D',80,-1),('POV05','G5U',0,1)]:
        pov=sources[view]
        for label,path,begin in [(view,pov,0),(view+' 压光',pov.parent/'压光版'/pov.name,0),(plate,sources[plate],offset)]:
            reader=cv2.VideoCapture(str(path))
            reader.set(cv2.CAP_PROP_POS_FRAMES,begin*24+40)
            observations_px=[]
            try:
                for frame in range(162):
                    ok,image=reader.read()
                    assert ok,path
                    grey=cv2.cvtColor(cv2.resize(image,(768,432)),cv2.COLOR_BGR2GRAY)
                    if frame:
                        patch=last[170:249,340:408]
                        area=grey[148:271,332:416]
                        _,confidence,_,(_,y)=cv2.minMaxLoc(cv2.matchTemplate(area,patch,cv2.TM_CCOEFF_NORMED))
                        if confidence>.70:observations_px.append(y-22)
                    last=grey
            finally:reader.release()
            matched=sum(delta*dy>0 for delta in observations_px)
            assert len(observations_px)>=145 and matched>=.95*len(observations_px),(label,matched)
            observations[label]=dict(sampled=161,usable=len(observations_px),matched=matched,
                                     direction='上移' if dy<0 else '下移',median_dy_432p=float(np.median(observations_px)))
    return observations
def media(score):
    from video import check,probe
    expected={}
    windows={w['key']:w for w in score['review_windows']}
    sync=records(D['02']/'并轨画面同步.csv')
    assert len(windows)==len(sync)==18
    assert list(windows)==[r[0] for r in sync]
    for w,r in zip(windows.values(),sync):
        assert [int(q) for q in r[9:12]]==[w[x] for x in ('source_frame0','end_frame0','anchor_frame0')]
        assert w['fps']==24 and w['from_s']*24==w['from_frame0'] and w['to_s']*24==w['to_frame0']
        assert w['anchor_s']*24-w['from_frame0']==w['anchor_frame0']-w['source_frame0']
        assert w['to_frame0']-w['from_frame0']==w['end_frame0']-w['source_frame0']
    for name,when,frame,effect in [('POV04',1775,140,'thunder'),('POV08',3814,99,'thunder'),('POV08G',3922,142,'shut')]:
        w=windows[name]
        assert w['anchor_s']==when and w['anchor_frame0']==frame
        evt=next(q for q in score['cues'] if q['id']==w['cue'])
        assert any(f['at_s']==when and f['kind']==effect for f in evt['foley'])
    assert windows['POV08']['to_s']<3816<3922==windows['POV08G']['from_s']
    result['并轨预览段']=len(windows)
    for item in score['media']:
        key=item['key'];p=OUT/item['file']
        cursor=0
        for w in windows.values():
            if w['media_key']!=key:continue
            assert w['file']==item['file'] and w['source_frame0']==cursor<w['end_frame0']
            cursor=w['end_frame0']
        assert cursor==24*(item['to_s']-item['from_s'])
        if item['kind']=='玩家预演':
            for src in [p,p.parent/'压光版'/p.name]:expected[src]=(10,1920,1080,True)
        else:
            stereo=key in ('P14','P22','G6V')
            w,h=(720,540) if stereo else (1024,768)
            expected[p]=(item['to_s']-item['from_s'],w,h,stereo)
    tour=D['04']/'总装与六室明场.mp4'
    intro=D['09']/'十二号站_主题介绍.mp4'
    expected[tour]=(34,1920,1080,True)
    expected[intro]=(180,1920,1080,True)
    teaser=D['07']/'十二号站_无剧透预告.mp4'
    expected[teaser]=(30,1080,1920,True)
    assert len(expected)==28
    available=set(OUT.rglob('*.mp4'))
    missing=set(expected)-available
    assert not (available-set(expected))
    assert not missing or args.preview,missing
    tracks={OUT/row['clip']:row['to_s']-row['from_s'] for row in score['rehearsal']}
    tracks.update({q:180 if q.stem.startswith('ST12_') else 30 for q in (D['06']/'声音').glob('*.m4a')})
    assert score['alternates'][0]['id']=='G6F'
    assert [q['id'] for q in score['cues'] if 'G6F' in q['media']]==['Q5320','Q5400']
    assert len(records(D['01']/'M_回风替影.csv'))==9
    takes=records(D['02']/'分线听排.csv')
    assert len(takes)==175 and len(records(D['02']/'两侧人声切换.csv'))==8
    for side,idx,goal in [('A',8,154),('B',9,159)]:
        aud=[v for v in takes if v[idx]!='—']
        vtt=(D['02']/(side+'_听排.vtt')).read_text()
        assert len(aud)==vtt.count(' --> ')==goal
        assert all(float(v[0])<float(v[1])<=4200 for v in aud)
        assert all(float(u[1])<=float(v[0]) for u,v in zip(aud,aud[1:]))
        assert all(v[10]in vtt for v in aud)
        assert ('她每次都等我凑近' in vtt)==(side=='B')
        assert ('病区齐。' in vtt)==(side=='B')
    result['人声听排']=dict(local_and_recorded=174,extra_laugh=1,route_A=154,route_B=159)
    assert len(tracks)==14 and set(OUT.rglob('*.m4a'))==set(tracks)
    total=0
    for f in sorted(available|set(tracks)):
        if f in tracks:
            q=probe(f);streams=q['streams'];a=streams[0];duration=tracks[f]
            assert len(streams)==1 and a['codec_name']=='aac' and a['channels']==2
            assert abs(float(a['duration'])-duration)<.035 and int(a['sample_rate'])==48000,(f,a)
        else:
            duration,w,h,sound=expected[f]
            size=check(f,duration,24,w,h,sound)
            assert size<100*1000**2
            if f==intro:
                chapters=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters',str(f)]))['chapters']
                assert len(chapters)==19 and int(float(chapters[-1]['end_time']))==180
                result['介绍片']=dict(frames=4320,sec=180,chapters=len(chapters),subtitles=42)
            if f==teaser:result['无剧透预告']=dict(frames=720,sec=30,subtitles=5)
            total+=duration*24
        if args.decode:sp.run(['ffmpeg','-nostdin','-xerror','-v','error','-threads','3','-i',str(f),'-map','0:v?','-map','0:a?','-f','null','-'],check=True)
    subtitles={p.stem:p for p in OUT.rglob('*.srt')};assert len(subtitles)==4
    for srt in subtitles.values():
        def t(s):
            a,b,c,d=map(int,re.split(r'[:,]',s))
            return ((a*60+b)*60+c)*1000+d
        prev=0;pieces=re.split(r'\n\s*\n',srt.read_text().strip())
        if srt.stem==intro.stem:assert len(pieces)==42
        if srt.stem==teaser.stem:assert len(pieces)==5
        for i,part in enumerate(pieces):
            num,tc,body=part.split('\n',2);start,end=map(t,tc.split(' --> '))
            assert body and int(num)==i+1 and prev<=start<end<=expected[srt.with_suffix('.mp4')][0]*1000
            prev=end
    if args.decode and not missing:
        def aac(path):
            return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','hash','-'])
        for row in score['media']:
            if row['kind']=='玩家预演':
                path=OUT/row['file']
                assert aac(path)==aac(path.parent/'压光版'/path.name),path
        result['井壁运动抽查']=lift_direction(score)
        result['明暗预演声轨同源']=8
    result['音视频']=dict(mp4=len(available),frames=total,tracks=len(tracks),decoded_all=args.decode)
    log('Media:',len(available),'movies and',len(tracks),'audio tracks')
def fingerprint():
    p=walk()
    return ''.join(digest(f)+'  '+path(f)+'\n' for f in p)
def paths():
    files=[p for s in ['production','.agents/skills/live-escape-direction'] for p in (BASE/s).rglob('*') if p.is_file() and not p.name.startswith('.') and '__pycache__' not in p.parts]+walk()
    files.extend(p for p in [BASE/'README.md',BASE/'.gitignore'] if p.exists())
    for p in files:
        assert not p.is_symlink() and 0<p.stat().st_size<100_000_000,p
        allchecks(p,p.read_bytes())
    log('Files:',len(files),'source + deliverables')
def verify():
    global private
    needles=[os.fsencode(Path.home())+b'/',os.fsencode(BASE)+b'/']
    hidden=os.getenv('ST12_EXCLUDE','').strip()
    if hidden:
        for variant in {hidden,hidden.lower(),hidden.upper()}:
            needles.extend(variant.encode(codec) for codec in ['utf-8','utf-16le','utf-16be'])
    private=tuple(needles)
    from bookcheck import check as test_book
    result['排演工作簿']=test_book(private=allchecks)
    s,l=verify_clock();cad_checks();print_checks(s,l);documents();libraries();media(s);paths()
    if args.seal:
        assert not args.preview and args.decode
        result['范围']='数字文件、读回、结构、媒体及排演数据。没有实测场地、载荷、照度或试运营。'
        result['文件数_不含报告与清单']=len([f for f in walk() if f!=report])
        report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        manifest.write_text(fingerprint())
    if not args.preview:
        assert manifest.is_file() and fingerprint()==manifest.read_text(),'SHA256 mismatch'
    log('PASS','preview' if args.preview else 'complete')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('preview','seal','decode'):parser.add_argument('--'+key,action='store_true')
    args=parser.parse_args()
    assert __debug__, 'Run without -O'
    manifest=OUT/'SHA256SUMS.txt';report=OUT/'校验结果.json';result={}
    verify()
