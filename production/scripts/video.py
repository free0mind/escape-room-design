"""Local original footage only. Shared encoder, exact frame count + archive SRT."""
from plan import *
import subprocess as sp,json,math
def stamp(sec):
    m,millis=divmod(round(sec*1000),1000);m,ss=divmod(m,60);hr,mm=divmod(m,60)
    return f'{hr:02d}:{mm:02d}:{ss:02d},{millis:03d}'
def subs(file,items):
    last=0;out=[]
    for i,(a,z,txt) in enumerate(items):
        assert z>a>=last,(last,a,z,txt)
        out.append(f'{i+1}\n{stamp(a)} --> {stamp(z)}\n{txt}\n\n')
        last=z
    Path(file).write_text(''.join(out),encoding='utf-8')
def probe(file):
    return json.loads(sp.check_output(['ffprobe','-hide_banner','-v','error','-show_entries','stream=width,height,codec_type,codec_name,sample_rate,duration,nb_frames,avg_frame_rate,channels:format=duration,size','-of','json',str(file)]))
def check(file,dur,fps=24,w=1920,h=1080,sound=True):
    q=probe(file);v=[i for i in q['streams'] if i['codec_type']=='video'];a=[i for i in q['streams'] if i['codec_type']=='audio']
    assert len(v)==1 and len(a)==int(sound),(file,q)
    v=v[0]
    assert v['width']==w and v['height']==h and int(v['nb_frames'])==int(fps*dur) and abs(float(v['duration'])-dur)<.002,(file,v)
    assert not sound or (int(a[0]['sample_rate'])==48000 and abs(float(a[0]['duration'])-dur)<.027),(file,q)
    size=int(q['format']['size'])
    print(file.name,v['width'],v['height'],v['nb_frames'],'frames',round(size/1e6,2),'MB',flush=True)
    return size
def encode(file,dur,sources,fx,hz=24,size=(1920,1080),crf=16,maxrate='9600k',extra=[],title='',input_pipe=False):
    w,h=size
    args=['ffmpeg','-loglevel','error','-y']
    if input_pipe:args+=['-f','rawvideo','-vcodec','rawvideo','-pix_fmt','bgr24','-video_size',f'{w}x{h}','-framerate',str(hz),'-i','pipe:0']
    args+=list(map(str,sources))
    if fx:args+=['-vf',fx]
    args+=['-metadata','title='+title,'-metadata','artist=ST12','-t',str(dur),'-c:v','libx264','-preset','medium','-threads','4','-crf',str(crf),'-maxrate',maxrate,'-bufsize',str(int(maxrate[:-1])*2)+'k','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart']+extra+[str(file)]
    if input_pipe:return sp.Popen(args,stdin=sp.PIPE)
    sp.run(args,check=True)
def main(ids):
    from shots import items
    dim='dim' in ids
    dest=DEPT['08']/('压光版' if dim else '')
    dest.mkdir(parents=True,exist_ok=True)
    source=BUILD/('dark' if dim else 'film')
    for x in items():
        if str(x['id']) not in ids and 'all' not in ids:continue
        target=dest/x['video'];last=source/f"{x['stop']:04d}.jpg"
        assert last.exists(),last
        assert all((source/f'{k:04d}.jpg').is_file() for k in range(x['start'],x['stop']+1))
        encode(target,10,['-f','image2','-framerate','24','-start_number',x['start'],'-i',source/'%04d.jpg','-i',BUILD/'audio'/('pov'+x['tag']+'.wav')],'',crf=15 if dim else 16,title='十二号站  /  '+('压光版  /  ' if dim else '')+x['tag']+'  '+x['title']+'  ·  '+x['cue'])
        check(target,10)
    if not dim and ('9' in ids or 'all' in ids):
        target=DEPT['04']/'总装与六室明场.mp4'
        assert (BUILD/'film/2736.jpg').exists()
        encode(target,34,['-f','image2','-framerate','24','-start_number','1921','-i',BUILD/'film/%04d.jpg','-ss','23','-i',BUILD/'audio/soundtrack.wav'],'',title='十二号站  /  总装与六室明场')
        check(target,34)
if __name__=='__main__':
    import sys
    main(sys.argv[1:] or ['all'])

