"""Two lighting setups, same original pose and soundtrack. No gamma-only substitutes."""
from plan import OUT,DEPT,BASE,BUILD
from shots import items
import csv,json,sys,shutil
from pathlib import Path
import numpy as np
from meter import frames,values,cv2
def paths(row):
    ident=row['tag']
    return (DEPT['08']/row['video'],DEPT['08']/'压光版'/row['video'],DEPT['04']/'场景图'/('POV%s_压光.jpg'%ident),DEPT['04']/'场景图'/('POV%s_暗场.jpg'%ident),DEPT['04']/'场景图'/('POV%s_明场.jpg'%ident))
anchors=[
('长手搭上教授的肩','先认出教授的白发，再让手比袖口晚半拍出现。手退了，格栅再响。','风口侧翼、教授的退步、软袖末端','教授自己退步。最后可见的一段由空袖接替。'),
('铜色标带往上走','看井壁的速度和身体侧偏的先后，固定席也能跟上落差。','墙角、窗片边缘、等候换装的人','T1 围绕纵向轴轻摆。影片按其中一排的坐高取景。'),
('从低垂的袖口抬到盔顶','先看见袖口低过膝，最后才给铝制圆筒一条竖光。','演员视孔、另一扇窗、百叶驱动','实演展叶在 26:20，26:50 收叶。十秒只交代一次显露与遮断。'),
('两只手之间空了一拍','看左边停下，再到右边找补雷的手。窗后掌心跟声音一起落。','姐姐身后的病床、玻璃上的观众倒影','没有口令。姐姐一只手的停顿给莉达起拍。'),
('井壁逆向，座位轻落','只让一小段箭头和刹车后的余振露出来，不照亮整面井壁。','屏幕黑边、动座裙板、左右两端检修通道','T2 先升后回落，与 T1 的运动方向不同。'),
('谁的背朝着我们','长手横拦，莉达的背越过最亮的一块，铝筒退进黑里。','两人之间的实际间距、窗两端遮片','两人脚下各守一区，手在视线上相遇。'),
('帽子留在原地','先给帽檐与对讲机，再让制服上的光消失。帽檐落定，袖口再垂下。','警察自行退出的侧翼、矮装与演员的距离','全员离座后才演。帽子由夹层接住，假袖从柄下垂落。短装在远侧停住。'),
('在玻璃两侧换手','先看盆沿、掌心，再看肩上的棉袖。回声在掌心出现时收掉。','侧门、替袖支点、纱幕边和退路','63:20 起靠近，63:34 补雷。65:20 起合闸，65:22 才请求动作。暗切省去退场和换手。')]
def floatclean(v):
    if isinstance(v,float):return round(v,5)
    if isinstance(v,list):return [floatclean(u) for u in v]
    if isinstance(v,dict):return {key:floatclean(z) for key,z in v.items()}
    return v
def build(release=False):
    eyes=json.loads((BUILD/'pano/eyes.json').read_text())
    lamps=json.loads((BUILD/'lxplot.json').read_text())
    info=[];meta=[]
    for i,x in enumerate(items()):
        frame=eyes[str(i+1)]['frame']
        src=BUILD/'matchDark'/('%04d.jpg'%frame)
        a,b,dark,rev,white=paths(x)
        assert src.is_file() and x['start']<=frame<=x['stop']
        shutil.copyfile(src,dark)
        pack=[]
        for p in [dark,rev,white]:
            im=cv2.imread(str(p))
            assert im.shape==(1440,2560,3),(p,im.shape)
            v=values(im)
            pack.append(dict(file=p.name,mean=round(v[0],2),portion_0_8_pct=round(float(v[1]),1),p99=int(v[4])))
        def ref(p):return '../'+str(p.relative_to(OUT))
        def available(p):return p.exists() and p.stat().st_size>32_000
        both=available(a) and available(b)
        if release:assert both
        obj=dict(**x,key=frame,aside=frame-x['start'],credits=anchors[i],main=ref(a) if available(a) else '',dim=ref(b) if both else '',posters=list(map(ref,[dark,rev,white])),meter=pack)
        info.append(obj)
        meta.append(dict(id='POV'+x['tag'],title=x['title'],cue=x['cue'],key=frame,start=x['start'],stop=x['stop'],see=anchors[i][0],hide=anchors[i][2],still=pack,sources=[r for r in lamps if r['shot']==i+1]))
    design=dict(model='ST12_低照度预演.blend',fps=24,units='position_m 与 look_m 为总装米。curve 为镜头内零基帧号与 Blender 虚拟灯能量键。虚拟光源包含反射近似，数量、能量和坐标均不得直接移用到现场。',meter='静帧参考。8 位解码后 RGB 通道加权，0–8 比例只用于复查数码黑位和明暗方向。显示器不同会改变观感，不能推算现场照度。',shots=meta)
    (DEPT['02']/'压光预演.json').write_text(json.dumps(floatclean(design),ensure_ascii=False,indent=2)+'\n')
    doc=BASE/'production/design/levels.html'
    if doc.exists():(DEPT['08']/'两版对照.html').write_text(doc.read_text().replace('__BOOK__',json.dumps(info,ensure_ascii=False,separators=(',',':'))))
    print('pairs',sum(bool(row['dim'])for row in info),'stills',len(info),'lights',len(lamps),'near black', [row['meter'][0]['portion_0_8_pct']for row in info])
def audit():
    lines=[['片段','版本','帧数','画面亮度码值均值','暗部占比平均值 0–8 [%]','暗部占比最小值 [%]','暗部占比最大值 [%]','各帧第99百分位中位数','逐帧均值最大突变','最大突变后帧号 1–240']]
    for x in items():
        movies=[]
        for label,pth in zip(['核动作','压光'],paths(x)[:2]):
            if pth.is_file() and pth.stat().st_size>32_000:
                a=frames(pth)
                assert len(a)==240 and a[:,0].std()>.03,pth
                y=a[:,0]
                if x['tag']=='08' and label=='压光':
                    # F1806–1821 crosses narrative time in darkness. Check the dip
                    # and recovery, and reject any missing frame or unplanned blackout.
                    assert y.min()>0 and 129<=np.argmin(y)<=134,pth
                    assert max(y[130:134])<.02 and min(y[125],y[140])>1,pth
                    assert min(y[:129].min(),y[135:].min())>.01,pth
                else:
                    assert y.min()>.01,pth
                movies.append(a);diff=np.abs(np.diff(a[:,0]))
                lines.append([x['video'],label,len(a),*[round(float(v),2) for v in [a[:,0].mean(),a[:,1].mean(),a[:,1].min(),a[:,1].max(),np.median(a[:,4]),diff.max()]],int(np.argmax(diff)+2)])
        if len(movies)==2:assert movies[1][:,0].mean()<movies[0][:,0].mean()
    with (DEPT['08']/'数码黑位抽查.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(lines)
    for line in lines:print(*line)
if __name__=='__main__':
    build('release' in sys.argv)
    if 'meter' in sys.argv:audit()
