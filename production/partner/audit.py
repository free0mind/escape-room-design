"""Acceptance checks for clocks, picture identity, chapter index, recorded cues and audio."""
from finish import *
from mix import segment,n,lufs
import hashlib
def manifest():
    inventory_check()
    files={f for f,s in site()['files']}
    parts=collections.Counter(x.split('.')[-1]for x in files)
    assert (parts['pdf'],parts['dxf'],parts['blend'],parts['mp4'],parts['m4a'])==(7,22,91,28,14)
    from pypdf import PdfReader
    assert sum(len(PdfReader(SITE/f).pages)for f in files if f.endswith('.pdf'))==200
    assert sum(len(take(k))for k in CAPTURES)==2688
    for k in CAPTURES:
        assert all(extract(k,i).is_file() for i in range(N[k]))
        assert all(0<=x<=1440 and 0<=y<=732 for x,y in [v['cursor']for v in take(k)]),k
    home=take('tour')
    assert [home[i]['state']for i in (0,60,126,191)]==['entry','posters','entry','entry']
    deck=take('desk')
    assert [sum(t['speed']==m for t in s)for s,m in [(deck[:120],1),(deck[120:360],60),(deck[360:],1)]]==[120,240,96]
    assert all(v['shown']==0 and v['live'] and v['near']>=0 for v in deck)
    assert np.allclose(np.diff([m['clock']for m in deck[:121]]),1/24)
    jump=np.flatnonzero(np.abs(np.diff([m['clock']for m in deck[120:361]])-2.5)>1e-5)+121
    assert list(jump)==[180,240,288],jump
    rail,eye=take('rail'),take('eye')
    assert all(v['speed']==1 and v['shown']>280 for v in rail)
    cut=deck[360:]+rail+eye[:120]
    assert len(cut)==14*FPS and all(m['source'].endswith('A.m4a')and m['level']=='A'for m in cut)
    assert np.max(np.abs(np.asarray([m['clock']for m in cut])-1571-np.arange(14*FPS)/24))<1e-9
    assert all(not m['error'] and m['role']=='A1' and m['ready']=='1' for m in eye)
    assert [m['clock']for i,m in enumerate(eye[:-1]) if m.get('down')and not eye[i+1].get('down')]==[365,2595,3814,2070]
    assert eye[-1]['clock']==take('fine')[0]['clock']==take('script')[0]['clock']==2070
    assert all(N[k]==48 for k in 'fine script actor director signal voice changes touch'.split())
    assert all(v['link']=='Q3430A' for v in take('fine'))
    assert all(v['count']==2 for v in take('script'))
    for j in ('01','06'):
        vals=[m['value']for m in take('swipe')if m['state']==j]
        assert min(vals)<10 and max(vals)>90
    rot=take('orbit')
    assert len(rot)==72 and rot[-1]['yaw']-rot[0]['yaw']>2.8
    assert all(m['status']=='all' and m['objects']>60 for m in rot)
    assert [v['clock']for v in take('slices')[::60]]==[481,2055,3811]
    for k,unit,j in [('chair','T1',48),('gate','G6',42)]:
        a=take(k)
        assert all(m['unit']==unit and m['ok']=='all' for m in a)
        assert sum(m.get('down',False)for m in a)>20 and len({m['yaw']for m in a[:j]})>=20
        assert all(m['face']=='暂停' for m in a[j:])
        assert all(m['tick']==a[j]['tick']+i for i,m in enumerate(a[j:]))
        assert len(set(m['value']for m in a))>56 and any(m['part']for m in a)
    for j,name,sec in [(60,'M03',7.5),(186,'M06',22.5)]:
        a=take('sound')[j:j+126]
        assert len(a)==126 and all(v['state']==name and abs(v['elapsed']-sec-i/FPS)<.001 for i,v in enumerate(a))
    print('Browser clocks, inputs, scene switching and recordings match the shot list.',flush=True)
def fingerprint(p):
    sha=hashlib.sha256()
    with p.open('rb')as f:
        for q in iter(lambda:f.read(1048576),b''):sha.update(q)
    return sha.hexdigest()
def hashes(path):
    p=WORK/'review'/(fingerprint(path)+'.framemd5')
    if not p.exists():
        ff('-xerror','-threads','4','-i',path,'-map','0:v:0','-an','-fps_mode','passthrough','-f','framemd5',p)
    r=[v.split(',')for v in p.read_text().splitlines()if v and not v.startswith('#')]
    assert all(int(v[2])==i and int(v[3])==1 for i,v in enumerate(r))
    return [v[-1].strip() for v in r]
def sampleprobe():
    for k,p in [('pre',M/'pre.mp4'),('body',FILM),('post',M/'post.mp4')]:
        h=hashes(p)
        assert len(h)==(RANGES[k][1]-RANGES[k][0])*FPS
        print(k,len(h),len(set(h)),flush=True)
def corr(a,b):
    dot=np.sum(a*b,dtype=np.float64)
    return float(dot/np.sqrt(np.sum(a*a,dtype=np.float64)*np.sum(b*b,dtype=np.float64)))
def correlate(p):
    z=segment(p,0,360)
    values={}
    for k,start,d,sec,source in [
      ('body',24,180,0,FILM),('A',231,14,191,SITE/'06_素材/排演声场/A.m4a'),
      ('M03',309.5,5.25,7.5,SITE/'06_素材/声音/M03_接线.m4a'),('M06',314.75,5.25,22.5,SITE/'06_素材/声音/M06_北闸.m4a')]:
        src=segment(source,sec,d)
        xx=z[n(start):n(start+d)]
        q=[]
        for i in range(int(d)):
            a,b=n(i+.1),n(i+.9)
            if np.max(np.abs(src[a:b]))>.0008:q.append(corr(src[a:b],xx[a:b]))
        print(k,'correlation at zero offset, min / median',round(min(q),6),round(np.median(q),6),flush=True)
        assert min(q)>.91 and np.median(q)>.989
        values[k]=round(float(np.median(q)),6)
    L,P,R=lufs(z)
    assert -23<L<-17 and P<-1
    print('loudness',L,'LUFS peak',P,'dBTP',flush=True)
    return dict(correlation=values,LUFS=L,peak_dBTP=P,LRA=R)
def video(p,reference=True):
    mv=streams(p);v,a=mv['streams'][:2]
    assert float(mv['format']['duration'])==360
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['nb_frames'])==(1920,1080,'h264','yuv420p','8640')
    assert v['avg_frame_rate']==v['r_frame_rate']=='24/1' and v['start_time']=='0.000000'
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
    assert abs(float(a['duration'])-360)<.001
    assert [float(c['start_time'])for c in mv['chapters']]==[c[0]for c in CHAPTERS]
    assert float(mv['chapters'][-1]['end_time'])==360
    assert all(c['tags']['title'].endswith(q[1])for c,q in zip(mv['chapters'],CHAPTERS))
    with p.open('rb')as h:
        head=h.read(450000)
        assert 0<head.find(b'moov')<8192 and (head.find(b'mdat')<0 or head.find(b'mdat')>head.find(b'moov'))
    if reference:
        checks=hashes(p)
        assert len(checks)==8640
        for k,(a0,b0)in RANGES.items():
            seq=hashes(FILM if k=='body' else M/(k+'.mp4'))
            assert checks[a0*24:b0*24]==seq,k
            print('Exact decoded frames',k,len(seq),flush=True)
    else:
        assert p.stat().st_size<100000000
        ff('-xerror','-threads','4','-i',p,'-f','null','-')
    sound=correlate(p)
    doc=dict(file=p.name,sha256=fingerprint(p),bytes=p.stat().st_size,frames=8640,duration_s=360,chapters=19,md5_comparison=reference,sound=sound)
    (WORK/'review'/(p.stem+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=2))
    print('Passed',p.name,doc['sha256'][:16],flush=True)
if __name__=='__main__':
    for op in sys.argv[1:]or ['manifest','master']:
        if op=='manifest':manifest()
        elif op=='samples':sampleprobe()
        elif op=='master':video(MASTER)
        elif op=='send':video(SEND,False)
        else:raise ValueError(op)
