"""Standalone 1080p copy for partners. Keep the master's AAC track and all chapter points."""
from finish import *
import os
def smaller(rate=1900):
    out=M/'portable.mp4'
    times=sorted({a for a,b in TIMES if 0<a<360}|{a for a,_,_ in CHAPTERS if a>0})
    opts=['-c:v','libx264','-threads','4','-preset','slow','-profile:v','high','-level:v','4.0',
          '-pix_fmt','yuv420p','-g','144','-b:v',str(rate)+'k','-maxrate','11900k','-bufsize','22900k',
          '-x264-params','aq-mode=3:aq-strength=0.84:rc-lookahead=56',
          '-force_key_frames',','.join(map(str,times)),'-passlogfile',M/'dist-pass']
    for step in (1,2):
        print('x264',step,'/ 2',rate,'kbps',flush=True)
        args=['-progress',WORK/'logs'/f'portable-{step}.txt','-stats_period','3','-threads','3','-i',MASTER,'-map','0:v:0',*opts,'-pass',str(step)]
        if step==1:args+=['-map_chapters','-1','-an','-f','null',os.devnull]
        else:args+=['-map','0:a:0','-c:a','copy','-map_metadata','0','-map_chapters','0','-video_track_timescale','12288','-movflags','+faststart',out]
        ff(*args)
    print('size',out.stat().st_size,flush=True)
    if out.stat().st_size>=100000000:
        assert rate>=1800
        return smaller(rate-112)
    out.replace(SEND)
def quality():
    # Independent 24 fps frame-pair comparison of the same player UI and original montage.
    ff('-threads','3','-i',MASTER,'-threads','3','-i',SEND,'-filter_complex',
       '[0:v][1:v]ssim=stats_file=.build/partner/review/ssim.log',
       '-an','-f','null','-')
    s=(WORK/'review/ssim.log').read_text()
    a=np.array([float(v)for v in re.findall(r'All:([.\d]+)',s)])
    assert len(a)==8640
    for k,(t1,t2)in RANGES.items():
        sub=a[t1*24:t2*24]
        print(k,'mean',round(float(sub.mean()),5),'min',round(float(sub.min()),5),'at',t1*24+sub.argmin(),flush=True)
        assert sub.mean()>.938
if __name__=='__main__':
    if 'review'not in sys.argv:smaller()
    os.chdir(ROOT)
    quality()
