"""Conform 8,640 frames, leaving the 4,320-frame theme film unmodified."""
from titles import *
from time import monotonic
M=WORK/'media'
def frame(k,j,n,review=False):
    if k in CAPTURES:return browser(k,j,n)
    if k in ('actor','director','signal','voice','changes','touch'):return sheet(k,j,n)
    if k=='inventory':return roll(j)
    assert k!='original'
    return title(k,j,review)
def ff(*args):
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',*map(str,args)],check=True)
def streams(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p)]))
RANGES={'pre':(0,24),'body':(24,204),'post':(204,355),'tail':(355,360)}
def part(name):
    t0,t1=RANGES[name];start,stop=t0*FPS,t1*FPS
    path=M/(name+'.mp4');mid=M/(name+'-temp.mp4')
    print(name,start,stop,flush=True)
    if name=='body':
        ff('-i',FILM,'-map','0:v:0','-map_metadata','-1','-map_chapters','-1','-c:v','copy','-an','-video_track_timescale','12288',mid)
    else:
        if name=='pre':extract_movie()
        if name=='post':inventory_check()
        args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-video_size','1920x1080','-framerate','24','-i','pipe:0',
              '-an','-c:v','libx264','-preset','medium','-threads','4','-crf','14','-maxrate','16000k','-bufsize','32000k',
              '-pix_fmt','yuv420p','-profile:v','high','-level:v','4.0','-video_track_timescale','12288']
        jump=[t-t0 for t,k in TIMES if t0<t<t1]
        if jump:args+=['-force_key_frames',','.join(map(str,jump))]
        starttime=monotonic()
        with sp.Popen(args+[str(mid)],stdin=sp.PIPE) as stream:
            for n in range(start,stop):
                k,j=where(n)
                im=frame(k,j,n)
                if j==0 or j%240==239:print(f'  {n:05}  {k}  {j+1}/{N[k]}   {monotonic()-starttime:.1f}s',flush=True)
                assert im.shape==(1080,1920,3)and im.dtype==np.uint8
                stream.stdin.write(im.data)
            stream.stdin.close();code=stream.wait()
            assert code==0,code
    s=streams(mid)['streams'][0]
    assert int(s['nb_frames'])==stop-start
    assert s['r_frame_rate']=='24/1' and s['time_base']=='1/12288'
    assert s['pix_fmt']=='yuv420p' and s['profile']=='High' and s['level']==40
    mid.replace(path)
    print(name,round(path.stat().st_size/1000000,2),'MB',flush=True)
def conform():
    text_assets()
    p=M/'assembly.txt'
    p.write_text(''.join(f"file '{k}.mp4'\nduration {b-a}\n"for k,(a,b) in RANGES.items()))
    mid=M/'complete.mp4'
    ff('-f','concat','-safe','0','-i',p,'-i',WORK/'sound/partner.wav','-f','ffmetadata','-i',M/'partner.ffmeta',
       '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','256k',
       '-ar','48000','-ac','2','-metadata:s:a:0','language=zho','-video_track_timescale','12288','-movflags','+faststart',mid)
    f=streams(mid)
    assert len(f['chapters'])==19 and float(f['format']['duration'])==360 and f['streams'][0]['nb_frames']=='8640'
    mid.replace(MASTER)
    print(MASTER.name,round(MASTER.stat().st_size/1000000,2),'MB',flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or [*RANGES,'join']:
        if name=='join':conform()
        else:part(name)
