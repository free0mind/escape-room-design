"""Graphic system for the partner film. All output is native 1920 by 1080 BGR."""
from reelplan import *
import sys,math
sys.path.insert(0,str(ROOT/'production/scripts'))
import cv2 as cv,numpy as np
from trailer import (INK,CHAR,DIM,RED,TEA,ASK,SALT,FOG,GRAY,point,patch,rgb,bar,inkline,dot,
                     rect,poly,word,tag,lettering,logo,logotype,soft,pulse,lerp,ramp,load,crop,pic,font)
W,H=1920,1080
COAL=rgb('081313')
NOIR=rgb('051011')
LIGHT=rgb('f6f1df')
AMBER=rgb('ff7144')
MINT=rgb('87e1cd')
LIME=rgb('b6d9c9')
FAINT=rgb('455859')
MUTED=rgb('96aba7')
HUSH=rgb('718784')
PAPER=rgb('f8f5e9')
DARK=rgb('102f31')
SCENES=SITE/'04_Blender/场景图'
PREV=SITE/'04_Blender/预览'
def scene(stem):
    return next(SCENES.glob(stem+'*.jpg'))
def proof(stem):
    return WORK/'doc'/(stem+'.png')
def empty(w=W,h=H,c=COAL):
    a=np.empty((h,w,3),np.uint8);a[:]=c
    return a
@lru_cache(9)
def still(p):
    return load(p)
def size(text,px,style='cn',trk=0):return lettering(str(text),px,LIGHT,style,trk).shape[1]
def fit(text,width,top,style='cn',trk=0):
    v=top
    while size(text,v,style,trk)>width:v-=1
    return v
def scaled(frame,w,h,inside=True):
    hh,ww=frame.shape[:2];scale=(min if inside else max)(w/ww,h/hh)
    return cv.resize(frame,(round(ww*scale),round(hh*scale)),interpolation=cv.INTER_AREA if scale<=1 else cv.INTER_CUBIC)
def cross(im,x,y,c=MINT,r=9,w=2):
    inkline(im,x-r,y,x+r,y,c,w);inkline(im,x,y-r,x,y+r,c,w)
def chrome(im,x,y,head,line,w=1723,t=1,accent=AMBER):
    # Corner of the fabricator's drawing. Always aligned on the same baseline.
    ax=x+4
    a=soft(t/.33)
    if a>0:
        bar(im,ax-3,y-12,6,round(a*25),accent)
        word(im,ax+24,y,head,26,LIGHT,'cn',k=a,trk=2)
        word(im,x+w,y,line,21,TEA,'bold','r',a,2)
    bar(im,x,y+38,round(w*soft(t/.54)),1,FAINT)
@lru_cache(7)
def field(w=W,h=H,mode=0):
    rng=np.random.default_rng(231+mode)
    yy,xx=np.ogrid[:h,:w]
    z=(np.exp(-((xx-.7*w)/(.58*w))**2-((yy-.4*h)/(.64*h))**2)*.64+.38*(1-yy/h)).astype('f')
    a=np.array(NOIR,np.float32)+(np.array(rgb('163335') if mode==0 else rgb('152827'),np.float32)-NOIR)*z[:,:,None]
    a+=rng.normal(0,1.31,(h,w,1)).astype('f')
    a=np.clip(a,0,255).astype(np.uint8)
    a[:,:]=cv.addWeighted(a,.976,np.zeros_like(a),.024,0)
    if mode==0:
        for y in range(20,h,40):
            for x in range(20,w,40):a[y:y+2,x:x+2]=cv.add(a[y:y+2,x:x+2],(13,11,10,0))
    return a
def blendc(c,d,k):return tuple(round(a+(b-a)*k) for a,b in zip(c,d))
@lru_cache(4)
def shadevec(w,x,z,gain):
    t=np.clip((np.arange(w)-x)/(z-x),0,1).astype('f')
    return (gain*(1-t*t*(3-2*t))).astype('f')
def shade(im,l,r,power=.9,c=NOIR):
    w=im.shape[1]
    end=min(r,w)
    z=shadevec(w,l,r,power)[:end]
    mix=np.rint(z*256).astype(np.uint16)
    # 1-D color table, inexpensive gradient applied before text is added.
    a=im[:,:end]
    for j,value in enumerate(c):a[:,:,j]=((a[:,:,j].astype(np.uint16)*(256-mix)+value*mix)>>8).astype('uint8')
def legend(im,x,y,s,c=MINT,w=20):
    word(im,x,y,s,w,c,'bold',trk=2)
def wipe(im,j,out=False,d=11,mat=NOIR):
    # Twelve louvres. Confined to the chapter boundaries, never within the site demo.
    t=soft(j/d)
    if t>=1:return im
    if t<=0:im[:]=mat;return im
    a=H//12
    for y in range(0,H,a):
        h=round(a*(1-t))
        if h<1:continue
        top=y+a-h if out else y
        im[top:top+h]=mat
        if h>2 and t>.06:
            l=top if out else top+h-2
            im[l:l+2]=blendc(mat,TEA,min(.26,1.2*t*(1-t)))
    return im
def darkjoin(im,j,frames=9):
    if j<frames:
        im[:]=cv.convertScaleAbs(im,alpha=soft(j/frames))
    return im
def extract(key,i):
    f=take(key)[i]
    return WORK/'frames'/key/f['pix']
@lru_cache(2)
def arrow(pressed):
    u=5
    b=np.zeros((58*u,55*u,4),np.uint8)
    v=np.array([(5,4),(7.4,40),(16.3,31.5),(23,46.4),(31.2,42.5),(24.1,28),(36.3,27.2)])*u
    for xy,c,sz in [(v+np.array([1,2])*u,(1,5,5,147),4.2),(v,(9,13,13,255),2)]:
        p=xy.round().astype(np.int32)
        cv.fillPoly(b,[p],c);cv.polylines(b,[p],True,c,int(round(2*sz*u)),cv.LINE_AA)
    cv.fillPoly(b,[v.round().astype('i')],(*(AMBER if pressed else LIGHT),255))
    return cv.resize(b,(41,43) if not pressed else (37,39),interpolation=cv.INTER_AREA)
def pointer(im,entry):
    if not entry.get('cursor'):return
    x,y=[round(p*4/3)for p in entry['cursor']]
    press=entry.get('down',False)
    tick=entry.get('pulse',-1)
    if isinstance(tick,(int,float)) and tick>=0:
        p=(tick/11)**.75
        x0=max(0,x-48);y0=max(0,y-48)
        region=im[y0:y+48,x0:x+48]
        if region.size>0:
            z=region.copy()
            dot(z,x-x0,y-y0,13+28*p,NOIR,6)
            dot(z,x-x0,y-y0,13+28*p,AMBER,3)
            cv.addWeighted(region,p,z,1-p,0,dst=region)
        if tick<=2:press=True
    if press:dot(im,x,y,6.6,NOIR);dot(im,x,y,5,AMBER)
    patch(im,arrow(press),x-4,y-3)
def speaker(im,x,y,t):
    for k in range(7):
        h=round(5+(17+13*math.sin(t*9+k*1.7))*math.sin(math.pi*(k+1)/8))
        bar(im,x+k*6,y-h//2,3,h,MINT)
@lru_cache(60)
def bandtext(key):
    t,head,body,tail=key
    a=empty(1920,104,rgb('060f10'))
    bar(a,0,0,1920,2,FAINT)
    bar(a,68,37,6,33,AMBER)
    hx=96
    w=word(a,hx,53,head,35,LIGHT,'cn',trk=1)
    left=max(333,hx+w+39)
    bar(a,left,35,1,36,FAINT)
    audible=(231<=t<245 or 309.5<=t<320)
    fontname='bold' if tail.isascii() else 'cn'
    sw=word(a,1846,54,tail,26,MINT if audible else LIME,fontname,'r',1,1)
    r=1846-sw
    sz=fit(body,r-111-left,32)
    word(a,left+37,53,body,sz,rgb('e4e8dc'),'cn')
    if '60×' in tail:bar(a,1846-sw,78,sw,3,AMBER)
    return a,r
def band(im,n):
    key=caption(n)
    b,r=bandtext(key);im[976:]=b
    if 231<=n/FPS<245 or 309.5<=n/FPS<320:speaker(im,r-61,1029,n/FPS)
def browser(k,j,n):
    im=np.empty((1080,1920,3),dtype=np.uint8)
    im[:976]=still(extract(k,j))
    pointer(im[:976],take(k)[j])
    band(im,n)
    return im
def view(im,name):
    cv.imwrite(str(WORK/'review'/(str(name)+'.jpg')),im,[cv.IMWRITE_JPEG_QUALITY,97])
if __name__=='__main__':
    for k,j in [('tour',0),('desk',120),('rail',110),('eye',20),('swipe',209),('gate',93),('sound',125)]:
        view(browser(k,j,F[k]+j),'test-'+k)
