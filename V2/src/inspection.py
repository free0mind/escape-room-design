"""Decode all 16 in-room files; validate clocks, captions and blackouts.
The frame selected for the contact sheet belongs to the actual encoded print.
"""
from paper import *
from book import csvfile,sl
import csv,subprocess as sp,numpy as np,cv2 as cv
from itertools import groupby
cv.setNumThreads(1)
location=D['06']/'放映'
DIR=TEMP/'contact'
DIR.mkdir(exist_ok=True)
masters=json.loads((location/'放映表.json').read_text())
def sheet(k):
    return next(m for m in masters if m['id']==k)
def shots(m):
    for i,(t,id,caption)in enumerate(m['edits']):
        stop=(m['edits'][i+1][0]if i+1<len(m['edits'])else m['end'])
        assert t<stop and m['start']<=t<m['end']
        yield t,stop,id,caption
def clock(x):
    a,b,c,d=map(int,re.split('[:.]',x));return 3600*a+60*b+c+d*.001
def read(m):
    key=m['id'];media=location/m['file']
    meta=json.loads(sp.check_output(['ffprobe','-hide_banner','-loglevel','error','-show_streams','-of','json',str(media)]))
    stream,=meta['streams'];w=1280 if key=='Q4a' else 960
    assert stream['codec_type']=='video' and stream['codec_name']=='h264'
    assert (stream['width'],stream['height'])==(w,720)
    assert stream['avg_frame_rate']=='12/1' and int(stream['nb_frames'])==m['frames']==12*m['duration']
    assert abs(float(stream['duration'])-m['duration'])<.002
    txt=(location/m['subtitle']).read_text()
    for a,b in re.findall(r'^([\d:.]+) --> ([\d:.]+)',txt,re.M):
        assert 0<=clock(a)<clock(b)<=m['duration']+.001,(key,a,b)
    pics=[]
    cmd=['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','2','-i',str(media),'-an','-filter_threads','1','-vf','scale=iw/2:ih/2:in_color_matrix=bt709:flags=area','-pix_fmt','bgr24','-f','rawvideo','-']
    cols=w//2;h=360
    with sp.Popen(cmd,stdout=sp.PIPE)as task:
        f=0
        for a,b,stock,name in shots(m):
            assert (a-m['start'])*12==f
            levels=[];top=[];delta=[];previous=None
            zero=f
            center=zero+int((b-a)*.483*12)
            image=DIR/f'{key}-{a}.jpg'
            for idx in range((b-a)*12):
                buf=task.stdout.read(cols*h*3)
                if len(buf)!=cols*h*3:raise RuntimeError((key,'truncated',f))
                arr=np.frombuffer(buf,np.uint8).reshape(h,cols,3)
                if f==center:cv.imwrite(str(image),arr,[cv.IMWRITE_JPEG_QUALITY,97])
                gray=cv.cvtColor(arr,cv.COLOR_BGR2GRAY)
                levels.append(float(gray.mean()))
                top.append(int(gray.max()))
                if previous is not None:delta.append(float(cv.absdiff(gray,previous).mean()))
                previous=gray;f+=1
            stat=[round(float(op(levels)),3)for op in (min,np.mean,max)]
            peak=max(top)
            if stock=='off'and peak>16:print('CHECK',key,a,peak,stat,flush=True)
            if stock!='off'and peak<10:print('DIM',key,a,stock,peak,flush=True)
            pics.append(dict(k=key,media=m['file'],a=a,b=b,code=stock,note=name,start=zero,end=f-1,pick=center,image=image.name,peak=peak,levels=stat,change=round(float(np.max(delta)),3)if delta else 0))
        assert f==m['frames']
        assert not task.stdout.read(1) and task.wait()==0
    print(key,f,'frames',len(pics),'edits',flush=True)
    (DIR/(key+'.json')).write_text(json.dumps(pics,ensure_ascii=False))
    return pics
def audit(doc):
    seq=[s for group in doc for s in group]
    assert len(doc)==16 and len(seq)==127
    def rows(name):
        with (location/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
    cuts=rows('剪接表.csv');times=rows('画面时码.csv')
    assert len(cuts)==len(seq) and len(times)==75
    cuts={(c['卷号'],int(c['首秒'])):c for c in cuts}
    for s in seq:
        m=cuts[s['k'],s['a']]
        assert m['素材']==s['code']and m['说明']==s['note']
        assert int(m['首帧 0'])==s['start'] and int(m['末帧 0'])==s['end']
        assert s['start']<=s['pick']<=s['end']
    for t in times:
        k=t['卷号'];m=sheet(k);v=int(t['秒'])-m['start']
        assert int(t['起帧 0'])==v*12 and 0<=v<m['duration']
    assert sum(s['end']-s['start']+1 for s in seq)==21792
    blacks=[v for v in seq if v['code']=='off']
    assert len(blacks)==25 and sum(s['end']-s['start']+1 for s in blacks)==2640
    assert max(v['peak']for v in blacks)==0
    assert all(v['peak']>0 for v in seq if v['code']!='off')
    csvfile(location/'放映复核.csv',
      ['卷号','全场起','全场止','说明','片内首帧0','片内末帧0','片内选帧0','帧数','画面最暗帧均灰','段均灰','最亮帧均灰','像素峰值','相邻帧平均灰差峰值','底片','文件'],
      [[s['k'],sl(s['a']),sl(s['b']),s['note'],s['start'],s['end'],s['pick'],s['end']-s['start']+1,*s['levels'],s['peak'],s['change'],s['code'],s['media']]for s in seq])
    print(len(seq),'cuts',len(times),'cues',sum(1 for s in seq if s['code']=='off'),'blackouts')
if __name__=='__main__':
    if 'read'in sys.argv:
        ids=set(sys.argv[2:])
        for m in masters:
            if not ids or m['id']in ids:read(m)
    if 'book'in sys.argv:
        doc=[json.loads((DIR/(m['id']+'.json')).read_text()) for m in masters]
        audit(doc)
        from contactbook import plot
        plot(doc)
