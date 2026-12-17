
"""Distribution settings and recovery of a show from raw acting takes.
Optional WAV exports use source ranges; never invent a second performance to
replace an identity cue. All work is done locally on copies in the private build.
"""
from mix import *
import shutil
from scipy import signal
voreg=[]
for q in rows:
    for f in q['lines']:
        if f['kind']=='录音':
            n=f['id'];base={'R04':'R03','R16':'R11','R17':'R07','R18':'R03'}.get(n,n)
            lo,hi={'R17':(3.84,7.),'R16':(0.,4.24),'R18':(0.,.814)}.get(n,(0.,float(f['seconds'])))
            voreg.append(dict(**f,source=base,cutin=lo,cutout=hi,speaker=speaker(q,f['at'],n),track=q['track'],cue=q['id']))
voreg.sort(key=lambda r:r['at'])
vokey={v['id']:v for v in voreg}
def tables():
    # Musical sources remain lossless. Same take index as the command list.
    alts=FX/'替声';alts.mkdir(exist_ok=True)
    fxs=[];fx_calls=[f for q in rows for f in q['sounds']]
    for n in range(1,41):
        code=f'F{n:02}';name=SFX[code[1:]];nom=code+'_'+name+'.wav'
        choices=[FX/nom]
        for j in range(2,5):
            f=alts/(code+'_'+name+f'_{j}.wav')
            shutil.copyfile(sc/('F%02d-%d.wav'%(n,j)),f);choices.append(f)
        fxs.append(dict(id=code,name=name,info=materials[n],file='拟音/'+nom,seconds=durations[n],calls=sum(f['id']==code for f in fx_calls),
                        takes=[str(v.relative_to(D['06']))for v in choices]))
    mus=[]
    for code,n,seconds,bars,desc in mov[1:]:
        mus.append(dict(id=code,name=n,seconds=seconds,bars=bars,bpm=round(240*bars/seconds,4),info=desc,file=f'配乐/{code}_{n}.flac',midi=f'配乐/分谱/{code}_{n}.mid'))
    manifest=dict(voices=voreg,fx=fxs,music=mus,
        format='秒数为现场绝对时刻。cutin、cutout 是按约定节奏演读时，取同源录音的首秒与止秒。实际配音导入后可微调。',sampleRate=48000)
    savej(G/'录音与声库.json',manifest)
    csvfile(G/'人声回填.csv',['录音号','声点','段','路','绝对秒','时点','角色','录制内容','表演','预留秒','原条','原入秒','原止秒'],
        [[d[k]for k in('id','speaker','cue','track','at')]+[sl(d['at'])]+[d[k]for k in('voice','text','how','seconds','source','cutin','cutout')]for d in voreg])
    assert len(voreg)==18 and len(set(t['source']for t in voreg))==14
    print('TAKES',len(fx_calls),len(fxs)*4,len(mus),len(voreg))
def restore(inpath,outpath,cuts=None,k='A',printmix=True):
    assert k in('A','B')
    outpath.mkdir(parents=True,exist_ok=True)
    overrides=json.loads(cuts.read_text())if cuts else{}
    # Decode all before writing anything. Spoken takes at varying sample rates.
    inputs={};selection=[]
    for v in voreg:
        name=v['source'];n=v['id']
        if v['track']not in ('ALL',k):continue
        if name not in inputs:
            m=[p for p in inpath.glob(name+'*') if p.suffix.lower()in('.wav','.flac','.m4a','.mp3')and p.is_file()]
            if not m:continue
            if len(m)>1:raise ValueError(name+' 的原条重复')
            raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(m[0]),'-vn','-ac','1','-ar',str(rate),'-f','f32le','pipe:1'])
            a=np.frombuffer(raw,dtype='f').copy()
            assert 0<len(a)<=rate*vokey[name]['seconds']+.025*rate,('超窗',name,len(a)/rate)
            assert peak(a)>.0003 and np.isfinite(a).all(),('静音或无效',name)
            a=band(a,78,10500);inputs[name]=a*min(db(-17.)/rms(a),db(-3.36)/peak(a))
        start,stop=overrides.get(n,(v['cutin'],v['cutout']))
        assert 0<=start<stop<=vokey[name]['seconds']and stop-start<=v['seconds']
        raw=inputs[name][epoch(start):epoch(stop)]
        assert len(raw)>rate*.048,n
        dry=shape(raw,.008,.012)
        wet=band(dry,241,3791,2)if n in ('R02','R03','R04','R11','R16')else band(dry,165,6550,2)if n not in ('R18',)else dry
        if n!='R18':wet=setr(wet,rms(dry))
        wet=shape(np.tanh(1.114*wet),.004,.012)
        file=outpath/(n+'.wav')
        selection.append((file,v,wet))
    if not selection:raise FileNotFoundError('没有对应本路的原条')
    if printmix:
        masterfile=outpath/(k+'_带配音.m4a')
        if masterfile.exists():raise FileExistsError(masterfile)
    if any(f.exists()for f,_,_ in selection):raise FileExistsError(str(outpath))
    for f,v,w in selection:wwrite(f,rate,pcm(w))
    if printmix:
        d=buf(k+'voice')
        player='P1'if k=='A'else'P4'
        for f,v,y in selection:
            dn,fr,hz=listen(player,v['at'],v['speaker'])
            lay(d,cast(y),v['at'],.79,hz*.460,SR)
        # Entire rehearsal may be rebuilt from the bundled music; no external mixer.
        cmd=['ffmpeg','-nostdin','-v','error','-n','-i',str(G/f'七十分钟_{k}.m4a'),*rawpipe(sc/(k+'voice.pcm')),'-filter_complex','[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.879:level=0:latency=1[a]','-map','[a]','-t','4200','-c:a','aac','-b:a','144k',str(masterfile)]
        d.flush();sp.run(cmd,check=True);del d
    return selection
rawpipe=raw
def verify():
    import tempfile,hashlib
    with tempfile.TemporaryDirectory(dir=sc)as workspace:
        base=Path(workspace)
        for v in voreg:
            if v['source']!=v['id']:continue
            t=time(v['seconds']);sig=.3*osc(t,179+54*freq(t,.56))
            wwrite(base/(v['id']+'.wav'),rate,pcm(sig))
        for k in 'AB':
            pts=restore(base,base/k,None,k,False)
            byn={v['id']:y for f,v,y in pts}
            assert np.array_equal(byn['R03'],byn['R04'])
            assert len(byn['R18'])==round(.814*rate)
            print('EXACT TAKE',k,len(pts))
    bank=json.loads((G/'录音与声库.json').read_text())
    for fx in bank['fx']:
        for p in fx['takes']:
            sr,data=wread(D['06']/p)
            assert sr==rate and len(data)==epoch(fx['seconds'])and abs(data).max()>2048
    for row in bank['music']:
        m=(D['06']/row['midi']).read_bytes();assert m[:4]==b'MThd'
        assert m.count(b'MTrk')==int.from_bytes(m[10:12],'big')
        j=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(D['06']/row['file'])]))
        assert j['streams'][0]['duration_ts']==row['seconds']*rate
    results={}
    for k in 'AB':
        f=G/f'七十分钟_{k}.m4a'
        streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(f)]))['streams']
        assert len(streams)==1 and int(streams[0]['sample_rate'])==32000 and streams[0]['channels']==2 and abs(float(streams[0]['duration'])-4200)<.04
        c=sp.Popen(['ffmpeg','-v','error','-nostdin','-i',str(f),'-f','f32le','pipe:1'],stdout=sp.PIPE)
        peakvalue=0;power=0;count=0;wavform=[];test=hashlib.sha256()
        while True:
            raw=c.stdout.read(SR*8)
            if not raw:break
            a=np.frombuffer(raw,dtype='f');count+=len(a)
            peakvalue=max(peakvalue,peak(a));power+=float(np.sum(a*a,dtype='d'))
            wavform.extend(round(todb(rms(v)),2)for v in np.array_split(a,4))
            assert np.isfinite(a).all()
            test.update(raw)
        assert not c.wait()
        assert peakvalue<=1.001 and abs(count/2/SR-4200)<.045
        ev=list(csv.DictReader((G/(k+'_拟音落点.csv')).open(encoding='utf-8-sig')))
        expected=[(q['id'],d['at'],d['id'],speaker(q,d['at'],d['id']))for q in qs(k)for d in q['sounds']]
        assert [(e['段'],int(e['秒']),e['音效'],e['主点'])for e in ev]==expected
        print('MIX QA',k,todb(peakvalue),todb(np.sqrt(power/count)),len(ev))
        results[k]=dict(peak=todb(peakvalue),rms=todb(np.sqrt(power/count)),rate=SR,channels=2,frames=count//2,events=len(ev),sha256=test.hexdigest(),wave=wavform[:16800])
    savej(G/'排练声场校验.json',results)
if __name__=='__main__':
    import sys
    if len(sys.argv)==1 or sys.argv[1]=='tables':tables()
    if len(sys.argv)==1 or sys.argv[1]=='check':verify()
    if len(sys.argv)>1 and sys.argv[1]=='import':
        restore(Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5])if len(sys.argv)>5 else None,sys.argv[2])
