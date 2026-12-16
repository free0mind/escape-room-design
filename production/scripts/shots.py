"""The same cut names are used on every review surface."""
from plan import *
import json,base64
scenes=[
('被拖走','R1','06:00','Q0600','回风口','长手从格栅右侧伸进光里。教授往东退，软袖的影子补完最后一截。','留意教授身后的手，随后再看左侧警察的反应。'),
('下行','R2','13:10','Q1310','下行罐笼','井壁先上行，三联座组随后绕纵轴慢摆。固定席保留同一段声画。','从坐姿看层位与井壁。铜色刻度由下往上经过，演员站在固定区。'),
('铝罐','R3','26:20','Q2620A','调度室 · A 线','百叶张开，袖口低过膝盖。高处一线冷光勾出没有面孔的铝筒。','盔顶高 2.50 米。镜头压缩了展叶和收叶，实演到 26:50 才收。转身可见开盘机。'),
('病房的雷','R4','29:30','Q2930B','隔离病房 · B 线','姐姐留空最后一拍。窗后的长手等她凑近才补雷。','身后是病床和录像机。前面这只手和接风站风口里的手属于同一个人。'),
('回升','R5','40:30','Q4030','回升舱','箭头朝上，井壁向下。座架先升，再沿导向回落。','座面升程示意 54 毫米。大幅位移由井壁运动和刹声完成。'),
('背对我们','R5','43:10','Q4310','回升舱','长手转过身去，替玩家挡住铝罐。两个演员分区错位。','窗左是高装，右为莉达。先看背向，再看谁退回了暗处。'),
('失联','R5','49:10','Q4910','换线窗','窗外两道人影重合。警察的声音断在半句，帽子落上窗沿，手套垂下来。','这一次全部观众已离席。玩家看到短装的背影，不会被追赶。'),
('换天气','R6','63:20','Q6320','北闸站','姐姐故意把耳朵凑了过去。莉达补雷，绕到姐姐这边。','此眼位对应补雷。影片将让路与 65:20 隔窗收闸压进同一段，实演分开。')]
def items():
    return [dict(id=i,tag=f'{i:02d}',title=t,room=zone,time=tc,cue=cue,place=place,intro=intro,hint=hint,video=f'{i:02d}_{t}.mp4',start=1+(i-1)*240,stop=i*240) for i,(t,zone,tc,cue,place,intro,hint) in enumerate(scenes,1)]
def panos():
    pwd=BUILD/'pano';cf=json.loads((pwd/'eyes.json').read_text())
    shots=items()
    for shot in shots:
        i=str(shot['id'])
        shot.update(cf[i]);shot['maps']={k:base64.b64encode((pwd/(i+'_'+k+'.jpg')).read_bytes()).decode('ascii') for k in ['show','review']}
    html=(BASE/'production/design/pano.html').read_text().replace('__SPHERES__',json.dumps(shots,ensure_ascii=False,separators=(',',':')))
    (DEPT['04']/'玩家眼位全景.html').write_text(html)
if __name__=='__main__':panos()
