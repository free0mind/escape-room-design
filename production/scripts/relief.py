"""Mutually exclusive M2 alternate in R6. Independent of any machine command."""
from plan import DEPT,BUILD
from pathlib import Path
change=dict(who='M',a=3020,b=3630,uses=[65,0,115,40,300],extra=90,
            desc='E0 卸短装，原地休整。机动时间在穿戴前。取消两趟绕场，复核无误再报下一次高装。')
steps=[
    (3020,3085,'东端卸短装','确认 M、服装、助理全部离开 E0。W0 助理无需接 M。'),
    (3085,3385,'东端休息','休整补水。M 没有 53:30 的入廊提示。K 仍保留原时段，禁借道。'),
    (3385,3475,'预留机动','在东端消化延误，余量留给休息。不得以缩短核验换上场。'),
    (3475,3590,'东端穿高装','在助理协同下穿戴，继续留在廊外。'),
    (3590,3630,'装具复核','复核视野、散热、快拆和撤出路径。未确认就不进。')]
assert sum(change['uses'])+change['extra']==610 and all(a[1]==b[0]for a,b in zip(steps,steps[1:]))
option=dict(id='G6F',default='真人',selection='开演前排定，复核演员和实场转场。迟到、体力或装具不适则取消该次真人。禁止在播放中换版。',role='M',bay='V6',
    disabled_slot=[3210,3280],stay='E0 外',change=change,steps=steps,projection='G6V',start=3236,end=3252,
    detail='备用影版。仅用原隔景纱。53:56 黑起，54:00 肩部上冲，54:05 另一手出现，54:09 西退，54:12 黑场。与真人互斥，沿用 R6 声场。G6 景门保持静止。', 
    if_unavailable='只有影像缺失时留 R6 两次撞声、F 挡身和 V 吞字。人员状态不明或异常按停演程序。')
def publish():
    from score import mm,table
    table(DEPT['01']/'M_回风替影.csv',[['轨','起','止','秒','动作','限制']]+
        [['M / 选择替影后',mm(a),mm(b),b-a,k,n]for a,b,k,n in steps]+[
        ['舞监 / 互斥选择','50:20','53:30',190,'按事前方案复核','核对 M 所在地，禁真人和影像同出。人或设备状态不明则停演接应。'],
        ['K / 限制保留','53:30','54:40',70,'原时段不改作他用','M 留在 E0 外。G6 不动，W0、E0 如常复核。'],
        ['纱幕 / G6V','53:56','54:12',16,'G6F 回风替影','确认安全静止、隔景可用且无人入光。只有影像不可用就留原声。'],
        ['F / V','54:00','54:40',40,'同一套反应','54:00 肩影上冲，54:05 V 咬断字，54:09 F 转身挡住。54:14 第二响仍在远处。']])
def encode_plate():
    from video import check,encode
    import cv2,numpy as np
    dest=DEPT['06']/'放映带';dest.mkdir(exist_ok=True)
    p=dest/'G6_回风替影.mp4'
    # Softly taper to black around the image so no rectangular border appears on the scrim.
    y,x=np.mgrid[-1:1:768j,-1:1:1024j]
    def s(v):
        t=np.clip(v,0,1);return t*t*(3-2*t)
    mask=(s((1-abs(x))/.15)*s((1-abs(y))/.19)).astype('float32')[:,:,None]
    enc=encode(p,16,[],'setsar=1',size=(1024,768),crf=14,extra=['-an'],title='ST12 · G6F · standby only',input_pipe=True)
    for f in range(1,385):
        z=cv2.imread(str(BUILD/'backflow'/('%04d.png'%f)))
        assert z is not None and z.shape==(768,1024,3),f
        # The unlit Cycles pass still has a faint floor on its metal. Suppress that
        # floor before the mask. Hold real black across both playback boundaries.
        floor=np.arange(256,dtype='float32')
        tone=np.rint(floor*s((floor-6)/14)).astype(np.uint8)
        t=s((f-12)/22)*s((377-f)/19)
        z=np.rint(cv2.LUT(z,tone)*mask*t).astype(np.uint8)
        if f<=12 or f>=377:assert z.max()==0
        if f==97:cv2.imwrite(str(dest/'07_回风替影.jpg'),z,[cv2.IMWRITE_JPEG_QUALITY,96])
        enc.stdin.write(z.tobytes())
    enc.stdin.close();assert enc.wait()==0
    check(p,16,24,1024,768,False)
if __name__=='__main__':encode_plate()
