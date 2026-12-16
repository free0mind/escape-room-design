"""The partner cut at 24 fps. Ranges are half-open on a common master clock."""
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import json,csv,re
ROOT=Path(__file__).resolve().parents[2]
SITE=ROOT/'deliverables'
WORK=ROOT/'.build/partner'
DEST=ROOT/'合作演示'
for d in ('media','review','graphics','sound','logs'): (WORK/d).mkdir(parents=True,exist_ok=True)
FPS=24
FILM=SITE/'09_介绍片/十二号站_主题介绍.mp4'
NAME='十二号站_合作伙伴介绍'
MASTER=DEST/(NAME+'.mp4')
SEND=DEST/(NAME+'_分享版.mp4')
# Start frame by name. Demos from home to audio are a single uninterrupted UI sequence.
TIMES=[
(0,'cover'), (6,'make'), (14,'many'), (21.5,'feature'),
(24,'original'), (204,'follow'), (208,'tour'), (216,'desk'), (235,'rail'), (240,'eye'),
(252,'fine'), (254,'script'), (256,'actor'), (258,'story'), (264,'swipe'),
(274,'showset'), (277,'orbit'), (280,'cast'), (283.5,'slices'),
(291,'tools'), (294,'chair'), (301,'gate'), (307,'sound'),
(320,'paper'),(322,'director'),(324,'signal'),(326,'voice'),(328,'changes'),(330,'touch'),
(332,'index'),(334,'inventory'), (355,'outro'), (360,'end')]
F={k:round(t*FPS) for t,k in TIMES}
N={k:F[j]-F[k] for (_,k),(_,j) in zip(TIMES,TIMES[1:])}
CAPTURES='tour desk rail eye fine script story swipe showset orbit cast slices tools chair gate sound index'.split()
def where(i):
    assert 0<=i<F['end']
    k=TIMES[bisect_right(list(F.values()),i)-1][1]
    return k,i-F[k]
@lru_cache(None)
def take(k):
    f=WORK/'shots'/f'{k}.json'
    r=json.loads(f.read_text())
    assert len(r)==N[k],(k,N[k],len(r))
    return r
@lru_cache(None)
def site():
    return json.loads((WORK/'site.json').read_text())
@lru_cache(None)
def data(key):
    f=next(SITE.rglob(key+'.csv'))
    with f.open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
# Public chapter names. The bumpers give chapters 3 and 14 a lead-in.
CHAPTERS=[
(0,'主题与交付概览','工作台总装、astra6.3 制作流程、九组交付内容'),
(24,'三分钟主题介绍','完整播放原片，含场景、主视觉与八段玩家视角预演'),
(204,'打开离线总览','03:28 进入首页，查看海报后回到首页'),
(216,'全场联排','仅看上区。原速 5 秒，60 倍速 10 秒并三次跳转，原速听 A 路 4 秒'),
(235,'联排时间轴','承接 26:15，按原速追踪各轨 5 秒'),
(240,'切到玩家眼位','承接 26:20，A1 跟场 5 秒，之后四次拖动'),
(252,'同一场戏的三份资料','34:30 的走位、同段台本、警察分本各 2 秒'),
(258,'六室路线','回首页进入 01，切换罐笼和病房'),
(264,'明暗对照','在 02 拖动《被拖走》和《背对我们》的明暗分界'),
(274,'三维总装','进入 03，04:37 起旋转完整基地 3 秒'),
(280,'全程俯视调度','从 05 CAST 进入，查看入口、会合、北闸三段走位'),
(291,'两套机关演示','进入 04，依次旋转和播放 T1 侧摆座架与 G6 北闸'),
(307,'试听站内声音','进入 05，依次播放 M03《接线》与 M06《北闸》'),
(320,'导演手册','05:22 翻到第 11 页，查看百叶后的演出调度'),
(324,'北闸电气信号','装置请求、回执与静态替代'),
(326,'画外音录制本','核对录音号、开口时点和表演提示'),
(328,'换装时间预算','卸装、步行、穿装、核验、休息和机动'),
(330,'取放与触点','用时点和坐标复排道具动作'),
(332,'完整文件目录','从总览目录展开全部收录项，05:55 回到模型工作台')]
# Per-shot editorial captions. The text band is outside the entire browser image.
# (seconds, label, spoken-reading line, right marginalia)
CUES=[
(208,'离线总览','打开首页，先看玩家会走进一个怎样的故事。','INDEX.HTML'),
(210.5,'两张主视觉','一张给铝罐，一张给姐妹。','07   /   POSTERS'),
(213.25,'回到首页','点进「全场联排」，从任意一分钟开始排戏。','70:00'),
(216,'全场联排','看着平面图，就能跟上两队各自的剧情。','1×   /   原速'),
(221,'快速通排','把速度调到 60 倍，一秒走完剧中的一分钟。','60×'),
(226,'跳到关键时刻','点选时间，位置、台词和动作提示一起更新。','60×   /   跳转'),
(231,'单听 A 路','恢复原速，听 A 队调度室里的线路杂音。','1×   /   A 路'),
(235,'联排时间轴','沿同一条时间轴，看灯、声和机关何时接上。','26:15   /   A 路'),
(240,'玩家眼位','百叶打开。现在站在 A 队第一排看铝罐。','26:20   /   A1'),
(245,'拖动时间轴','回看教授失踪，再跳到北闸，检查每处视线。','A1   /   跟场'),
(249.5,'回到会合前','停在 34:30，对照两支队伍的动作。','34:30   /   A1'),
(252,'精看走位','警察先清点人数。','34:30   /   走位'),
(254,'同段台本','两队的动作并排看。','34:30   /   并轨'),
(256,'演员分本','只看警察的动作和台词。','34:30   /   马拉特'),
(258,'六间场景','回到首页，沿路线逐间看空间和剧情。','01   /   路线'),
(264,'明暗对照','拖动分界线，对照明场布景和演出用光。','02   /   眼位'),
(267.5,'被拖走','灯光压下去，风口伸出一只手。','06:00   /   R1'),
(270.75,'背对我们','她背对玩家，伸手挡住铝罐。','43:10   /   R5'),
(274,'空间与模型','从场景清单进入三维总装。','03   /   总装'),
(277,'旋转整站','换个角度，看看六间屋怎样共用检修廊。','150 m²'),
(280,'人员调度','在 05 CAST 打开全程俯视走位。','05 CAST'),
(283.5,'从入口撤离','看队尾跟上警察。','08:01   /   10×'),
(286,'两队会合','看两路人怎样错开进舱。','34:15   /   10×'),
(288.5,'北闸站','看姐姐靠到盆边，教授接手。','63:31   /   10×'),
(291,'机关原理','转动剖视模型，把传动和玩家画面对起来。','04   /   机电'),
(294,'侧摆座架','拖动模型，找出座架的支点。','T1   /   旋转'),
(296,'侧摆座架','播放动作，偏心轮推起座架的一侧。','T1   /   播放'),
(299,'传动细节','对照下方曲线看倾角。','T1   /   局部'),
(301,'北闸','换到北闸，从侧面看两层景片。','G6   /   旋转'),
(303,'北闸','齿轮带动两层景片，前片走两倍行程。','G6   /   播放'),
(307,'站内放映与声音','从六段配乐里试听两段。','05   /   声音'),
(309.5,'接线','听一段调度室的配乐。','M03   /   试听'),
(314.75,'北闸','换到故事的最后一站。','M06   /   试听'),
(322,'导演手册','翻到铝罐现身的那一场。','11   /   24'),
(324,'电气信号','北闸没接收请求，演出如何继续？','G6   /   北闸'),
(326,'画外音录制本','开口时间和说法都写进录本。','VO15   /   B 路'),
(328,'换装时间预算','给演员留出卸盔和休息的时间。','M   /   异变者'),
(330,'取放与触点','连抽出腕带的位置也可以复排。','P18   /   病床'),
(332,'文件目录','所有收录项都能从首页检索、打开。','397   /   全部')]
def caption(i):
    return CUES[bisect_right([round(t[0]*FPS) for t in CUES],i)-1]
def mm(t,ms=False):
    x=round(t*1000)
    if ms:return f'{x//3600000:02}:{x//60000%60:02}:{x//1000%60:02},{x%1000:03}'
    return f'{x//60000:02}:{x//1000%60:02}'


def text_assets():
    DEST.mkdir(exist_ok=True,parents=True)
    spans=[(0,5.7,'《十二号站》｜150 平方米，70 分钟，4–7 位玩家，5 位演员。'),
           (6,8.45,'astra6.3 制作流程｜台本写下百叶展开的时间。'),
           (8.45,10.91,'CAD 与走位｜看两队在同一刻站在哪里。'),
           (10.91,13.85,'Blender 预演｜从窗前看铝罐怎样现身。'),
           (14,17.54,'9 个目录，397 项文件。'),
           (17.54,21.31,'文档共 200 页，另有图纸、模型、视频与音轨。'),
           (21.5,23.94,'70 分钟里，玩家会经历什么？')]
    for row in (ROOT/'production/design/film.txt').read_text().splitlines():
        if not row or row.startswith('#'):continue
        a,b,c=row.split('|')
        spans.append((float(a)+24,float(b)+24,c))
    spans.append((204,207.91,'联排与预演｜跟着 A 队，从导演台看到玩家眼前。'))
    for j,(t,label,content,right)in enumerate(CUES):
        if t==322:spans.append((320,321.95,'排练资料｜从导演手册到道具触点。'))
        end=CUES[j+1][0]if j+1<len(CUES)else 334
        if end==322:end=320
        spans.append((t,end,label+'｜'+content))
    spans.extend([(334,339,'完整文件目录｜本片依次列出首页收录的 397 项文件。'),
                  (355,357.68,'下一步，一起试排。场地复尺、演员走位、机电评审。'),
                  (357.68,359.85,'施工和载人设备须结合场地另做专业设计与验证。')])
    lines=[];end=-1
    for i,(s,t,c) in enumerate(spans,1):
        assert end<=s<t<=360
        end=t
        lines.append(f'{i}\n{mm(s,True)} --> {mm(t,True)}\n{c}\n\n')
    (DEST/'字幕').mkdir(exist_ok=True)
    (DEST/'字幕'/(NAME+'.srt')).write_text(''.join(lines).rstrip()+'\n',encoding='utf-8')
    meta=[';FFMETADATA1','title=十二号站 · 合作伙伴介绍','artist=十二号站','comment=含剧情揭示。概念设计及数字预演。']
    with (DEST/'演示索引.csv').open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out,lineterminator="\n")
        w.writerow(['段落','开始','结束','时长秒','内容','观看重点'])
        for i,(a,title,detail) in enumerate(CHAPTERS):
            b=CHAPTERS[i+1][0] if i+1<len(CHAPTERS) else 360
            meta+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(a*1000),'END='+str(b*1000),f'title={i+1:02}  '+title]
            w.writerow([i+1,mm(a),mm(b),b-a,title,detail])
    (WORK/'media/partner.ffmeta').write_text('\n'.join(meta)+'\n')
    print('Timed text',len(spans),'cues |',len(CHAPTERS),'chapters')
if __name__=='__main__':text_assets()
