"""Register independent portrait renders against the same moment in wide shots.

Only the test samples rays from the other film. Portrait negatives and the
finished trailer always come from the seven cameras in 先导摄影_02.blend.
"""
import csv
import sys

import cv2 as cv
import numpy as np

from moviola import D, R, TEMP, sourcefile
from vertical import FRAMING, calc

cv.setNumThreads(1)
COLS = ['机位','先导片帧 0','竖屏素材帧 0','原工程帧 1','焦距倍率','偏轴 X','偏轴 Y',
        '共视采样点','亮度相关系数','平均灰度差','局部亮度比较点','比值低于 0.68 的点']
X,Y = np.meshgrid(np.arange(270,dtype='f'),np.arange(480,dtype='f'))


def compare(key, index, plate, show=False):
    scene_frame, zoom, sx, sy = calc(key,index)
    source = sourcefile(key,FRAMING[key][0]+index)
    wide = cv.imread(str(source),cv.IMREAD_GRAYSCALE)
    tall = cv.imread(str(plate),cv.IMREAD_GRAYSCALE)
    assert wide.shape == (1080,1920) and tall.shape == (1920,1080),plate
    # Both cameras have a 1920-pixel long edge, and use Blender's AUTO fit.
    # The portrait camera's physical offsets are fractions of that edge.
    u = 959.5 + ((X+.5)*4-540+1920*sx)/zoom
    v = 539.5 + ((Y+.5)*4-960-1920*sy)/zoom
    inside = (u>28)&(u<1892)&(v>28)&(v<1051)
    assert inside.sum()>50000,(key,index)
    first = cv.remap(cv.GaussianBlur(wide,(5,5),1.2),u,v,cv.INTER_LINEAR)
    second = cv.resize(tall,(270,480),interpolation=cv.INTER_AREA)
    a,b = (cv.GaussianBlur(im.astype('f'),(15,15),2.2)for im in (first,second))
    delta = float(np.abs(a-b)[inside].mean())
    corr = float(np.corrcoef(a[inside],b[inside])[0,1]) if min(
        a[inside].std(),b[inside].std())>.05 else None
    f,g = (cv.boxFilter(x,-1,(10,10))for x in (a,b))
    points = inside & (np.maximum(f,g)>9.)
    ratio = (np.minimum(f,g)[points]+4)/(np.maximum(f,g)[points]+4)
    weak = int(np.sum(ratio<.68))
    if show:
        cv.imwrite(str(TEMP/'check'/f'portrait-{key}-{index:03d}.jpg'),
                   np.hstack((first,second)),[cv.IMWRITE_JPEG_QUALITY,95])
    # Near-black leader frames are tested on the absolute difference.
    assert delta<5. and (delta<.075 or corr is not None and corr>.93),(key,index,corr,delta)
    return [scene_frame,round(zoom,6),round(sx,6),round(sy,6),int(inside.sum()),
            '' if corr is None else round(corr,6),round(delta,6),int(points.sum()),weak]


def run(argv):
    exporting='export' in argv
    with (D['07']/'先导片摄影表.csv').open(encoding='utf-8-sig')as f:
        sheet=list(csv.reader(f))[1:]
    assert len(sheet)==7 and {r[1]for r in sheet}==set(FRAMING)
    out=[]
    for record in sheet:
        key=record[1]
        first,last,lead,end,ct=map(int,record[3:8])
        assert last-first+1==end-lead+1==ct==FRAMING[key][1]
        rows=[]
        for i in range(ct):
            plate=R/'tall'/f'{key}-{i:03d}.jpg'
            if not exporting and not plate.is_file():continue
            q=compare(key,i,plate,i in [0,ct//2,ct-1])
            assert q[0]==first+i
            rows.append([key,lead+i,i,*q])
        if not rows:continue
        print(key,len(rows),'peak mean delta',max(r[-3]for r in rows),
              'local flags',sum(r[-1]for r in rows),flush=True)
        out.extend(rows)
    if exporting:
        assert len(out)==480 and len({r[1]for r in out})==480
        dest=D['09']/'竖屏取景复核.csv'
    else:dest=TEMP/'check'/'portrait.csv'
    with dest.open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f)
        w.writerow(COLS)
        w.writerows(out)


if __name__=='__main__':
    run(sys.argv[1:])
