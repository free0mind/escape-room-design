from folios import *
from shapely.geometry import LineString,box,Point
def db():
    v=vo_notes();p=Page(S1/'画外音录制本.pdf','画外音录制本')
    lines=[]
    for jj,ch in enumerate(rowchunks(v,3)):
        mini(p,'画外音录制本    /    %s – %s'%(ch[0][0],ch[-1][0]),'R %02d'%(jj+1),'Studio   /   14 source takes + 4 reuses','时间为名义入点。保留干声，混响、电流、底噪后做。')
        y=253
        for q in ch:
            at,k,r,z,t,word,note,span,orig,ref,title=q
            p.box(14,y-7,21,11,CLAY if k in ('R03','R04','R11','R16','R17','R18') else INK)
            p.label(24.5,y-3.77,k,5.13,PAPER,'n','c')
            p.label(39,y-3.11,t,4.4,INK,'b')
            p.label(195,y-3.1,at+'    /    '+r+'    '+z+'    '+ref,3.42,STEEL,'n','r')
            p.label(14,y-15,title+'      '+span+' 内      '+orig,3.83,STEEL,'c',maxw=180)
            p.para(14,y-28,word,181,5.42,7.54,INK,'t')
            lines.append(word)
            p.para(14,y-46.5,note,182,3.88,6.24,MUTED,'c')
            p.label(14,y-59,'优选条',3.35,MUTED)
            for t0 in range(3):
                xx=34+t0*14
                p.box(xx,y-60,3.86,3.86,None,STEEL,.24)
                p.label(xx+5,y-59.67,str(t0+1),3.24,STEEL,'m')
            p.label(82,y-59,'尾点',3.35,MUTED);p.line(95,y-60,124,y-60,ASH)
            p.label(132,y-59,'签收',3.35,MUTED);p.line(146,y-60,195,y-60,ASH)
            p.line(14,y-67,196,y-67,ASH,.24)
            y-=76.4
        p.label(14,25,'R18 只有呼吸。52:02 的“姐”由莉达现场说，不能在录音里抢答。',3.37,RUST,'c')
        p.next()
    p.done();prooffile(p,lines)
def standby():
    p=Page(S1/'换装时间预算.pdf','换装与卸件   /   三套整体路线',297,210)
    rec=[]
    for mode in TYPES:
        sheet=dressing(mode)
        for k in ['VN','L','MU']:
            sub=[v for v in sheet if v[0]in k]
            mini(p,mode+'    /    '+'、'.join(ROLES[a]for a in k),'WX '+k,'COSTUMES   /   '+{'贯通':'BASE','北侧':'NORTH','内循环':'INSIDE'}[mode],'单位为秒。穿脱目标为排练估计，不能作为已实测的演员工时。')
            p.label(14,167,'动作窗口已核对同版走位。全段脚点固定，演员可能仍在戏内。先计穿戴，再计听候、活动和恢复。',3.7,STEEL,'c')
            cols=[13,36,13,13,13,22,83,76]
            assert sum(cols)==269
            header=['角','窗口','可用','目标','余量','地点','动作','留意']
            bar(p,14,162,cols,header,3.15)
            hh=min(16,130/len(sub))
            y=153
            for i,t in enumerate(sub):
                role,cn,a,b,w,sec0,delta,place,xy,note,why=t
                vals=[role,a+' – '+b,w,sec0,delta,place,note,why]
                p.box(14,y-hh,269,hh,SNOW if i%2==0 else WHITE)
                x=14
                for j,(val,width)in enumerate(zip(vals,cols)):
                    c=CO[role]if j==0 else RUST if j==4 and delta<15 else STEEL if j==4 else INK
                    if j<=4:p.label(x+1.77,y-5.55,str(val),3.18,c,'n' if j in (0,4)else 'm',maxw=width-3)
                    else:flex(p,x,y,width,hh,[(str(val),'c',c)],1.02,3.31,.8,1.34)
                    x+=width
                y-=hh;p.line(14,y,283,y,ASH,.13)
            p.next()
    p.done();prooffile(p)
def handdesk():
    p=Page(S1/'取放与触点.pdf','取放与触点  /  演出换件',297,210)
    p.mark('后台发件')
    p.box(0,0,p.w,p.h,INK)
    p.image(ART/'演出换件台.jpg',0,0,198,210,'contain')
    p.label(13,188,'STATION 12   /   02     +    PROP TABLE',3.37,WHITE,'m')
    p.label(202,164,'取放与触点',9.34,WHITE,'t')
    p.label(202,150,'28 件    /    103 个时点',4.15,'#EFBE83','b')
    for j,t in enumerate(['换件台是米制同尺合影。每个 Y 号可单独在 Blender 打开。领件照封面查位置，复位照下页查去向。','触点编号为 P 加三位数字。角色按传出、接入的次序排列。编号对应台本同一段。手势给观众看，物件交接只在演员之间做。','XY 是真人脚下参考点。XYZ 是要碰的软标或悬空交接点。会动的手、布与贴片要在排练时逐一实测。']):
        p.para(202,131-j*34.2,t,79,3.81,5.74,WHITE,'s')
    p.label(13,13,'演出与道具部门联合检查。未含合法安全净空确认。',3.42,'#CEDCDB')
    p.next()
    for j,sub in enumerate(rowchunks(list(case),6)):
        mini(p,'发件与复位    /    '+sub[0]+' – '+sub[-1],f'KIT {j+1:02d}','stand-ins and costume parts','同名换件以 04_Blender / 手持与替件 为准。把手、软扣和假弧都不连接执行设备。')
        for i,k in enumerate(sub):
            x=14+136.1*(i%2);top=169-49.5*(i//2)
            n,z,note=case[k]
            p.image(STUDIO/(k+'.jpg'),x,top-41,41,41)
            p.label(x+45,top-5,k,4.56,CLAY,'n')
            p.label(x+58,top-4.94,n,4.04,INK,'b',maxw=74)
            y=p.para(x+45,top-13,note,85.81,3.39,4.97,INK,'c')
            lab='  '.join(q['id']for q in contacts['贯通']if k in q['prop'])
            p.label(x+45,top-38.3,z+'  /  '+lab,3.12,STEEL,'m',maxw=86)
            p.line(x,top-45.1,x+132,top-45.1,ASH,.21)
        p.next()
    guards={}
    for name in TYPES:
        # straight plan-distance screens, no proof of swept volume or human reach
        w=paths(name)
        tray=box(.86,8.64,1.412,8.928)
        people=min((tray.distance(LineString(list(zip(*a[1:])))),k)for k,a in w.items())
        distance=min((Point(position(w,r,q['at'])).distance(LineString([z['xy'],q['point'][:2]])),q['id'],r)for q in contacts[name]if q['point']for z in q['targets']for r in w if r.startswith('P'))
        highest=max((z['mm'],q['id'])for q in contacts[name]for z in q['targets'])
        guards[name]={'toe':people,'player_hand':distance,'reach':highest}
    savej(TEMP/'hand_qa.json',guards)
    sheet=contacts['贯通']
    for j,sub in enumerate(pagesplit(sheet,11)):
        mini(p,'触点    /    '+sub[0]['clock']+' – '+sub[-1]['clock'],f'P {j+1:02d}','contact   /   SW origin   /   m','贯通走位。方位从北顺时针。距离只计平面，单位毫米。替代走法见末页及三种走法 CSV。')
        p.label(14,168,'先确认对手站稳，再递进同一块光里。手距列双人依左右出现次序列出。',3.47,STEEL,'c')
        cols=[21,18,32,49,27,21,101]
        bar(p,14,163,cols,['触点','时点','人和物件','软标 XYZ 米','平距 mm','方位 °','接法及回收'])
        top=154;hh=12.1
        for m,q in enumerate(sub):
            x=14
            tar=q['targets'];u=q['point']
            mark='/'.join('%.3f'%i for i in u)if u else '随身或视线'
            dc='/'.join(str(t['mm'])for t in tar)if u else'—'
            az='/'.join(str(t['az'])for t in tar)if u else'—'
            vals=[q['id'],q['clock'],q['roles']+' '+q['prop'],mark,dc,az,q['hand']+'  '+q['how']]
            p.box(14,top-hh,269,hh,SNOW if m%2==0 else WHITE)
            for idx,(s0,wd)in enumerate(zip(vals,cols)):
                if idx<6:p.label(x+1.56,top-6.24,s0,3.16,CLAY if idx==0 else STEEL if idx in (4,5)else INK,'n'if idx==0 else'm',maxw=wd-2.78)
                else:flex(p,x,top,wd,hh,[(s0,'c',INK)],1.36,3.36,.5,1.37)
                x+=wd
            top-=hh
            p.line(14,top,283,top,ASH,.14)
        p.next()
    mini(p,'换走法时怎样复核触点','P 11','variants   /   reach screens')
    y=167
    for k,z in guards.items():
        p.label(14,y,k,4.46,CLAY,'t')
        p.label(54,y,'目标最远  %d mm · %s'%z['reach'],3.84,INK)
        p.label(129,y,'手势平面线段距玩家轴点最近 %.3f m · %s / %s'%z['player_hand'],3.77,INK)
        y-=10
    p.line(14,y,282,y,ASH,.22)
    for j,(a,b0)in enumerate([
        ('差别','内循环的 26:42 在 E 内短框对位，北侧和内循环的 57:34 在 S10 侧做半盔廊影。走位替换后，其他接触点仍在相同标位范围。不同版的脚点另有三张轨迹表。'),
        ('浅盘','托盘轮廓 X 0.860 到 1.412，Y 8.640 到 8.928。与教授再次经过的中心轨迹最近 0.357 米。相邻 A13 为扁平景片。先穿实鞋走过去，过不了就撤盘，只做空筒声音。'),
        ('假轮','V 在右侧拿住软弧，N 只覆四指，不必伸到墙边硬轮。两半巾在同一时间发两件。K 台预置与领口分离的第三件。'),
        ('边界','平面线段由脚点连到接触点。没有模拟臂长、视野、衣厚、软景摆动、膝关节负荷和七位真实玩家的走位差异。道具先按演员实测身高调托架，再按场记做暗场交接。')]):
        y-=12;p.label(14,y,a,4.36,STEEL,'b')
        y=p.para(45,y,b0,236,3.88,5.61,INK,'c')-2.25
    p.next();p.done();prooffile(p)
if __name__=='__main__':db();standby();handdesk()
