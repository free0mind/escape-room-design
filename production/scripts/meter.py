"""Digital brightness audit, values are display-encoded luma, never physical lux."""
from plan import BUILD,DEPT
import cv2,math,numpy as np
from pathlib import Path
cv2.setNumThreads(1)
def values(frame):
    # Use code values. Deliverable is Rec.709-like sRGB preview.
    b,g,r=cv2.split(frame)
    y=cv2.addWeighted(cv2.addWeighted(r,.2126,g,.7152,0),1.,b,.0722,0)
    c=cv2.calcHist([y],[0],None,[256],[0,256]).ravel().cumsum()
    p=c/c[-1]
    return [float(y.mean()),100*p[8],100*p[20],*list(np.searchsorted(p,[.95,.99,.999,.99995]))]
def measure(folder):
    files=list(sorted((BUILD/folder).glob('[0-9]*.jpg')))
    print('Frame  mean  <9   <21  p95 p99  p99.9 p99.995')
    for p in files:
        v=values(cv2.imread(str(p)))
        print(p.stem,'  '.join(str(round(float(x),1))for x in v))
def frames(movie):
    stream=cv2.VideoCapture(str(movie))
    out=[]
    while True:
        ok,f=stream.read()
        if not ok:break
        out.append(values(f))
    stream.release()
    return np.array(out)
if __name__=='__main__':
    import sys
    measure(sys.argv[1])

