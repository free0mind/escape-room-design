"""Create local texture-video proxies. Embedded MP4 bytes keep WebGL origin-clean
when the package is opened over file:// with the browser's normal settings."""
from plan import *
import base64
import subprocess as sp
def adapt():
    shelf=D['06']/'放映'
    folder=D['04']/'交互/放映';folder.mkdir(exist_ok=True)
    for m in json.loads((shelf/'放映表.json').read_text()):
        key=m['id']
        if key in ['Q4a','Q5e']:continue
        f=shelf/m['file'];out=folder/(key+'.js')
        if not f.is_file()or(out.is_file()and f.stat().st_mtime<out.stat().st_mtime):continue
        temp=TEMP/(key+'.preview.mp4')
        sp.run(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-y','-i',str(f),'-an','-vf','scale=480:360:flags=area,setsar=1','-vcodec','libx264','-threads','2','-preset','veryfast','-g','12','-crf','24','-pix_fmt','yuv420p','-movflags','faststart',str(temp)],check=True)
        enc=base64.b64encode(temp.read_bytes()).decode('ascii')
        out.write_text('window.ST12.receive("'+key+'","'+enc+'");\n',encoding='ascii')
        print('PROXY',m['id'],out.stat().st_size,flush=True)
if __name__=='__main__':adapt()
