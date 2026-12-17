"""Test a real 4200-second rebuild using only synthetic identifiers.
The tags and mixed test tracks stay outside the handover directory.
"""
from soundrack import *
import tempfile
def excerpt(path,t,n=.6):
    args=['ffmpeg','-nostdin','-v','error','-ss',str(t-.16),'-i',str(path),'-t',str(n+.4),'-vn','-ac','1','-ar','32000','-f','f32le','pipe:1']
    z=np.frombuffer(sp.check_output(args),dtype='<f4')[5120:5120+round(32000*n)]
    assert len(z)==round(32000*n), (path.name,t,len(z))
    return z
def verify_mix(k,dst):
    f=dst/(k+'_带配音.m4a')
    base=G/('七十分钟_'+k+'.m4a')
    p=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
    assert len(p)==1 and p[0]['channels']==2 and abs(float(p[0]['duration'])-4200)<.04
    count=0;used=[]
    for v in voreg:
        n=v['id']
        if v['track']not in ['ALL',k]:
            assert not (dst/(n+'.wav')).exists();continue
        count+=1
        assert (dst/(n+'.wav')).exists()
        before=v['at']+.07;target=code(v['source'])
        new=excerpt(f,before);old=excerpt(base,before)
        t=time(.6,32000);tag=np.exp(2j*np.pi*t*target)
        gain=abs(np.vdot(tag,new-old))/len(t)
        assert gain>.004 and np.isfinite(gain),(n,target,gain)
        used.append(float(gain))
    assert len(list(dst.glob('*.wav')))==count
    print('CUE VERIFY',k,count,min(used),max(used),round(float(p[0]['duration']),4),flush=True)
def code(n):return 654+int(n[-2:])*71
def run():
    with tempfile.TemporaryDirectory(dir=sc) as folder:
        root=Path(folder)
        for q in voreg:
            if q['id']==q['source']:
                t=time(q['seconds'])
                y=.32*osc(t,code(q['id']))+.06*osc(t,197)
                wwrite(root/(q['id']+'.wav'),rate,pcm(y))
        cuts=root/'cuts.json'
        cuts.write_text(json.dumps({r['id']:[r['cutin'],r['cutout']]for r in voreg}))
        for k in ('A','B'):
            dst=root/k
            sp.run([sys.executable,str(Path(__file__).with_name('soundrack.py')),'import',k,str(root),str(dst),str(cuts)],check=True)
            verify_mix(k,dst)
if __name__=='__main__':
    import sys
    run()
