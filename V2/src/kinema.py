"""Build an independent, chaptered six-minute screening room from the EDL."""
from partner import *
HERE=Path(__file__).resolve().parent
url='02_时间轴/全场联排.html#'
refs=[
 ('回风窗 · 原场','02_时间轴/全场联排.html#t=34:22&view=player&p=P1&lane=A'),
 ('完整介绍','09_介绍片/十二号站_完整介绍.mp4'),
 ('制作档案','index.html'),('全场联排',url+'t=34:22&view=plan'),
 ('联排时间轴',url+'t=26:35&view=plan&lane=A'),('P1 · 眼位',url+'t=26:40&view=player&p=P1&lane=A'),
 ('教授 · 分本',url+'t=34:30&tab=sides&actor=V'),
 ('玩家视角全文','01_剧本/十二号站_玩家视角完整剧情.pdf'),('场景明暗','index.html#rooms'),
 ('三维图鉴','04_Blender/三维图鉴.html'),('走位检查','03_CAD/走位检查.html'),('机电推演','05_机电/机电推演.html'),
 ('听排与录制','06_素材/听排与录制.html'),
 ('导演手册 · p14','01_剧本/导演手册.pdf#page=14'),('回风窗 · E09','05_机电/电气功能图/E09.svg'),
 ('录制本 · p06','01_剧本/画外音录制本.pdf#page=6'),('换装 · p02','01_剧本/换装时间预算.pdf#page=2'),
 ('触点 · p13','01_剧本/取放与触点.pdf#page=13'),('完整目录','index.html#files')]
def write_page():
    arr=[]
    assert len(PICKS)==len(refs)==19
    for i,((t,title,z),(lab,path))in enumerate(zip(PICKS,refs)):
        e=PICKS[i+1][0]if i+1<len(PICKS)else 360
        arr.append(dict(start=t,end=e,label=lab,path='../deliverables/'+path,title=title,info=z))
    page=(HERE/'watch.html').read_text().replace('%%%PLAYLIST%%%',json.dumps(arr,separators=(',',':'),ensure_ascii=False)).replace('%%%FILM%%%',HD.name).replace('%%%SEND%%%',SEND.name)
    assert '%%%'not in page
    (TEAM/'index.html').write_text(page)
    cover=openpiece(2.29,screen=True)
    cv.imwrite(str(TEAM/'放映封面.jpg'),cover,[cv.IMWRITE_JPEG_QUALITY,94])
    print('Preview',TEAM.name+' / index.html')
if __name__=='__main__':write_page()
