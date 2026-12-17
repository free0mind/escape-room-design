"""Compare the central view rectified from 360° to the master flat-camera frame.
No frames in the show itself are transformed. This writes test sheets only.
"""
from sphere import *
import numpy as np,cv2 as cv,csv,json
cv.setNumThreads(1)
def planar(meta,src,w=672,h=378):
    x=(np.arange(w,dtype='f')-w/2+.5)/w*meta['sensor']/meta['lens']
    y=-(np.arange(h,dtype='f')-h/2+.5)/w*meta['sensor']/meta['lens']
    X,Y=np.meshgrid(x,y)
    assert max(map(abs,meta['shift']))<1e-5
    ray=np.stack([X,Y,-np.ones_like(X)],axis=2)@np.asarray(meta['rotation'],np.float32).T
    a=np.arctan2(ray[:,:,0],-ray[:,:,2])
    z=np.arctan2(ray[:,:,1],np.hypot(ray[:,:,0],ray[:,:,2]))
    px=(.5+a/(2*np.pi))*src.shape[1]-.5
    py=(.5-z/np.pi)*src.shape[0]-.5
    return cv.remap(src,px,py,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def compare(root,k,final=False):
    meta=json.loads((root/(k+'.json')).read_text())
    im=cv.imread(str(root/(k+'.jpg')))
    assert list(im.shape[:2][::-1])==meta['px']
    assert im.shape[0]*2==im.shape[1]
    n=FRAME[int(k[1])-1];assert meta['photono']==n
    ref=TEMP/'render'/k/('%04d.jpg'%n)
    if not ref.is_file()and not final:return
    view=planar(meta,im)
    origin=cv.resize(cv.imread(str(ref)),(672,378),interpolation=cv.INTER_AREA)
    def blur(a):return cv.resize(cv.GaussianBlur(cv.cvtColor(a,cv.COLOR_BGR2GRAY),(41,41),5.1),(84,48))
    x,y=blur(view).astype('f'),blur(origin).astype('f')
    err=np.mean(np.abs(x-y));corr=float(np.corrcoef(x.flat,y.flat)[0,1])
    point=cv.phaseCorrelate(x,y)[0]
    triple=np.hstack((origin,view))
    cv.imwrite(str(TEMP/'check'/('sph-'+k+'.jpg')),triple,[cv.IMWRITE_JPEG_QUALITY,94])
    print(k,round(corr,5),round(err,4),np.round(point,3).tolist(),flush=True)
    if final:assert corr>.94 and err<8.
    return [k,meta['frame'],im.shape[1],im.shape[0],round(corr,6),round(float(err),5)]
if __name__=='__main__':
    final='final'in sys.argv
    root=TEMP/('sphere'if final else'spinproof')
    inds=[m+str(i)for m in 'BD'for i in range(1,9)]
    stats=[]
    for name in inds:
        if (root/(name+'.json')).is_file():stats.append(compare(root,name,final))
    if final:
        assert len(stats)==16
        with (P/'全景同帧复核.csv').open('w',newline='',encoding='utf-8-sig')as f:
            step=csv.writer(f);step.writerow(['场景','源帧 1','宽','高','下采样亮度相关系数','平均亮度绝对差 / 255']);step.writerows(stats)
