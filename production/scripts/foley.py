"""Shared four-column foley score. Does not depend on the renderer or the generated CSV."""
from plan import BASE
sonic={}
for line in (BASE/'production/design/sonic.txt').read_text().splitlines():
    if not line or line.startswith('#'):continue
    n,*spec=line.split();k='Q'+n
    assert k not in sonic;sonic[k]=[]
    for event in spec:
        ts,e,pan,*gain=event.split(':')
        sonic[k].append((float(ts),e,float(pan)*.01,float((gain or [100])[0])*.01))
titles=dict(storm='风暴',sand='沙粒',horn='车喇叭',seal='压门',whistle='门缝哨音',static='通话起落',key='钥匙碰响',foot='步列',rattle='松动挡片',cloth='棉布',bang='远撞',gust='短风',switch='接触器',electric='合电',hiss='线路底噪',knock='隔墙敲击',tap='袖扣',scrape='金属摩擦',step='单步',arm='长臂摩擦',breath='伏影呼吸',tear='套袖撕扯',tin='铝筒',motor='电机',ratchet='棘轮',bell='报站铃',buzz='表针',grind='咬轮',wheel='卷扬',rub='干擦',valve='排风',brake='长刹',thunder='闷雷',cart='推车轮',ward='病床呼叫',blind='百叶',reel='卷盘',warble='磁带抖动',can='铝盔换气',rain='指雨',childrain='旧盆回忆',rewind='回带',guard='挡回低影',shut='合闸')
for i in range(1,9):titles['pov'+str(i)]='预演 '+str(i)+' 同步拟音'
chapters=[('R1',0,540,'ALL'),('R2',540,1140,'ALL'),('R3',1140,1380,'ALL'),('A',1380,2130,'A'),('B',1380,2130,'B'),('R5',2130,3120,'ALL'),('R6',3120,4200,'ALL')]
