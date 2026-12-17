"""Select exact film frames and extract 112 bucket peak traces from each sound."""
from plan import *
import subprocess as sp
import numpy as np
def proof():
    shelf=D['06']/'放映';folder=shelf/'选帧';folder.mkdir(exist_ok=True)
    offsets=[32,8,24,121,70,38,52,33,5,31,128,24,26,31,12,0]
    for m,offset in zip(json.loads((shelf/'放映表.json').read_text()),offsets):
        f=shelf/m['file']
        if not f.is_file():continue
        out=folder/(m['id']+'.jpg')
        if out.is_file()and f.stat().st_mtime<out.stat().st_mtime:continue
        sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss',str(offset),'-threads','1','-i',str(f),'-frames:v','1','-q:v','2',str(out)],check=True)
        assert out.is_file(),out
        print('STILL',m['id'],offset,out.stat().st_size,flush=True)
def audio():
    path=D['06']/'声场';items=json.loads((path/'录音与声库.json').read_text());res={}
    for x in items['fx']+items['music']:
        b=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(D['06']/x['file']),'-ar','16000','-ac','2','-f','f32le','-'])
        d=np.frombuffer(b,'<f4')
        env=np.array([np.abs(s).max()for s in np.array_split(d,112)])
        res[x['id']]=np.clip(np.round(100*(env/env.max())**.6),0,100).astype(int).tolist()
    savej(path/'试听包络.json',res)
    print('WAVE',len(res))
if __name__=='__main__':
    proof()
    if 'audio'in sys.argv:audio()
