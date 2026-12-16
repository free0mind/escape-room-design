"""Per-station sight targets. The camera is free to turn, the feet are fixed."""
from plan import *
from shots import items
tests=[
('01','一个人忽然不见了','R1',105,'长手与前臂','教授的头','先让老人回头，留白发，再让手掠过。看漏了也能听见他没应声、警察冲着空处叫教授。'),
('02','脚下的井升起来','R2',357,'斜向层标','红袖','右边的袖口只是指向井壁。让层标连续经过两次，灯位和声音的方向一起上移。'),
('03','抬头看见铝筒','R3',626,'半米铝筒','左前臂与袖口','警察先用灯指脚，再沿异常长的手臂找到头。百叶保留遮挡，慢扫后转肩，不要求看见字。'),
('04','这一下是她敲的','R4',865,'莉达的掌心','姐姐的侧脸','姐姐先把脸凑近，掌心才落。手心挪动一掌宽，尾排看不到指尖也有雷声和姐姐的吸气。'),
('05','北井朝上，墙往下','R5',1102,'反向箭头','两侧标灯','眼睛跟着中央的箭头，层标下行，脚下稍后才有动静。东端固定座同样跟得到井道声。'),
('06','她把背转了过来','R5',1330,'莉达的肩背和长臂','铝筒','让肩背保持两拍，高装先转正，再往东收。两道呼吸一近一远，阿妮娅的「她背对着我们」落在转身以后。'),
('07','一句话只留下一半','R5bis',1549,'警察的头','伏行体的头肩','演员不靠身体碰撞表现袭击。警察转头时让帽檐多留一拍，另一道轮廓留给侧边观众。'),
('07H','通话中止，警帽落下','R5bis',1639,'留下的帽子','指示柄下的垂手','帽子是低位旁证。保持止声，换到近侧举起的手持台，再由能越过窗沿的维克托报告死讯。'),
('08','姐姐把耳朵凑过去','R6',1777,'补雷的手','接雨盆','先在 62:57–63:01 让暖光擦过移动中的盆沿。补雷时只看肩膀轻跳，父亲先别举手。'),
('08H','这一次在玻璃内侧','R6',1855,'托袖的手掌','姐姐的脸','先亮指尖再亮姐姐的侧脸，最后让两声近呼吸叠在一起。音像从窗外过到窗内，腕带上的字不承载信息。')]
import json
from functools import lru_cache
out=BUILD/'optics'
@lru_cache(maxsize=1)
def casts():
    return json.loads((DEPT['03']/'走位点列.json').read_text())['runs']
def selected(zone,team):
    mapping=casts()[str(team)]['mapping']
    tag='T' if zone in ('R2','R5') else zone
    return sorted(m[tag] for k,m in mapping.items() if m[tag] and (zone!='R3' or k.startswith('A')))
def marks_at(zone,n):
    from north import players
    from verify_space import marks,marks5
    pts=(players if zone=='R6' else [(x,y) for i,x,y,r in (marks5 if zone=='R5bis' else marks[zone]) if i[0]=='U'])
    return {i:pts[i-1] for i in selected(zone,n)}

