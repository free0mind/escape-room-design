
"""Camera negatives -> unletterboxed presentation copies. Time 0 at
the cue marker, audio taken sample-for-sample from the correct performance."""
from book import *
import numpy as np,cv2 as cv,sys,os,subprocess as sp
from pathlib import Path
V=D['08'];proof=TEMP/'check';R=TEMP/'render'
gallery=D['04']/'展示摄影_29秒.mp4'
vname=lambda n,mode:V/('压光版'if mode=='D'else'')/(cutname(n)+('_压光'if mode=='D'else'')+'.mp4')
frames=lambda k,n:R/(k+str(n))
route=lambda n:'B'if n==4 else'A'
def data(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def test(path,total,w=1920,h=1080,fps=24,audio=True,decode=True):
    bulk=data(path);F=bulk['format'];S=bulk['streams']
    v=next(q for q in S if q['codec_type']=='video')
    assert v['width']==w and v['height']==h and v['codec_name']=='h264'and v['pix_fmt']=='yuv420p'
    assert float(v['duration'])==round(total/fps,6)or abs(float(v['duration'])-total/fps)<.001
    assert v['avg_frame_rate']==str(fps)+'/1',v['avg_frame_rate']
    assert int(v['nb_frames'])==total,(v['nb_frames'],total)
    if audio:
        a=next(q for q in S if q['codec_type']=='audio')
        assert a['channels']==2 and abs(float(a['duration'])-float(v['duration']))<.031,(a['duration'],v['duration'])
    if decode:
        sp.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-threads','2','-xerror','-i',str(path),'-f','null','-'],check=True)
    print('PASS',path.name,total,'%.2fs'%(total/fps),int(F['size'])//1000,'kB',flush=True)
    return int(F['size'])
def source(k):
    if k=='G':return str(R/'gallery/T-%04d.jpg'),1,696
    return str(R/k/'%04d.jpg'),0,240
def prepare(k):
    pattern,num,count=source(k)
    for i in range(num,num+count):
        p=Path(pattern%i)
        assert p.is_file()and p.stat().st_size>3000,p
        with p.open('rb')as f:
            f.seek(-2,2);assert f.read()==b'\xff\xd9'
    return ['-thread_queue_size','16','-framerate','24','-start_number',str(num),'-i',pattern]
def encode(k):
    # ffmpeg's scale does full-range native stills to limited Rec.709.
    inputs=prepare(k);s=TEMP/'sound'
    if k=='G':
        t=29.;dst=gallery;title='十二号站 · 展示摄影';md='总装 0 s  /  全体演员 12 s  /  证物桌 21 s'
        inputs+=['-i',str(D['06']/'配乐/S03_工作灯.flac')]
        audio='volume=.82,afade=t=in:st=0:d=0.21,afade=t=out:st=27:d=2'
    else:
        n=int(k[1:]);mode=k[0];t=10.;dst=vname(n,mode)
        p=route(n)
        name,zone,at,prop,caption=CUTS[n-1]
        title='十二号站 · '+cutname(n)+' / '+('压光'if mode=='D'else'检视')
        md=at+'   '+zone+'   '+prop+'   '+caption
        pcm=s/(p+'master.pcm')
        if pcm.is_file():
            inputs+=['-ss',str(sec(at)),'-f','f32le','-ar','32000','-ac','2','-i',str(pcm)]
        else:inputs+=['-ss',str(sec(at)),'-i',str(D['06']/f'声场/七十分钟_{p}.m4a')]
        audio='volume=1.16,afade=t=in:st=0:d=.008,afade=t=out:st=9.77:d=.23'.replace('d=.','d=0.')
    dst.parent.mkdir(parents=True,exist_ok=True)
    tmp=TEMP/'render'/('print'+k+'.mp4')
    vf='scale=1920:1080:out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2',*inputs,'-t',str(t),'-map','0:v:0','-map','1:a:0',
        '-vf',vf,'-af',audio,'-filter_threads','1',
        '-c:v','libx264','-threads:v','3','-preset','medium','-crf',('14'if k[0]=='D'else '16.4'),'-g','24','-maxrate:v','22M','-bufsize:v','28M',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','faststart',
        '-c:a','aac','-b:a','166k','-ar','48000','-metadata','title='+title,'-metadata','comment='+md,str(tmp)]
    sp.run(cmd,check=True)
    assert test(tmp,round(t*24))<95400000
    tmp.replace(dst)
def descriptors():
    entries=[]
    for n,(name,z,t,tech,desc)in enumerate(CUTS,1):
        p=route(n)
        q=next(q for q in get()['cues']if q['cut']==n)
        assert q['start']==sec(t) and q['end']==sec(t)+10 and q['zone']==z,(n,q['clock'])
        title='%02d'%n+'  '+name
        x=(n-1)*240+1
        entries.append([n,t,q['id'],p,route(n)if n in (3,4)else'合',z,name,tech,x,x+239,*[str(vname(n,i).relative_to(V))for i in 'BD'],desc])
    csvfile(V/'镜头表.csv',['镜头','场时','段','声带','路','区','题','器件或景窗','首帧','末帧','检视','压光','注意动作'],entries)
    return entries
def motion(p):
    cap=cv.VideoCapture(str(p));gs=[];prev=None
    while True:
        ok,m=cap.read()
        if not ok:break
        grey=cv.cvtColor(cv.resize(m,(256,144),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        change=0 if prev is None else np.mean(cv.absdiff(grey,prev))
        gs.append([float(np.mean(grey)),float(np.percentile(grey,99.5)),int(np.max(grey)),float(change)])
        prev=grey
    cap.release()
    return np.asarray(gs)
def audit():
    out=[]
    for n in range(1,9):
        f,g=[vname(n,m)for m in 'BD']
        arr=[]
        for m,p in zip('BD',[f,g]):
            size=test(p,240)
            v=motion(p)
            assert v.shape==(240,4)
            arr.append(v)
            score=np.mean(v[:,3]);valid=sum(v[:,2]>4)
            out.append([n,m,240,size,round(np.mean(v[:,0]),4),round(np.mean(v[:,1]),4),np.max(v[:,2]),int(valid),round(score,5)])
        print('SCENE',n,out[-2:],flush=True)
        assert np.mean(arr[0][:,0])>np.mean(arr[1][:,0]) and np.mean(arr[0][:,3])>.06
    csvfile(V/'逐帧复核.csv',['编号','版本','帧数','字节','灰阶均值','亮部99.5%平均','灰阶峰','峰值大于4帧数','相邻帧平均差'],out)
if __name__=='__main__':
    descriptors()
    for k in sys.argv[1:]:
        if k=='audit':audit()
        elif k=='G':encode(k)
        elif k[0]in 'BD':
            for n in k[1:]:encode(k[0]+n)
