"""A3 projection cue book. The stills are from inspection.py, not illustrations."""
from paper import *
from book import sl
root=TEMP/'contact'
def programme(doc):
    q={v[0]['k']:v for v in doc}
    yield '地面　／　灰尘和手持机','棉衣交班、实习队手持机和棚顶分别起片。等最后一块影子从铁皮上退干净，别让黑位亮成一块灰。',q['Q0a']+q['Q0b']+q['Q0c']
    west=q['Q1a']+q['Q1b']
    yield '洗印室　／　第 043-Б 号','每次把手伸进画面都要能认出同一枚戒指。先确认边座能看到戒面，再决定局部停多久。',west[:14]
    yield '洗印室　／　格子里的东西','银幕退下后，由隔间里的铝罐接过去。重新出片时先看网有没有在动，再回到退件上。',west[14:]
    yield '隔离病房　／　枕边','照片上的手势一闪而过。姐姐的手和旧照片要留一点空隙，不给观众指认哪个人是谁。',q['Q2a']
    yield '隔离病房　／　家访','低机位对着床脚，信从镜头前经过。卧室与洗印室共用一只场内钟，各自听本路声。',q['Q2b']
    yield '隔离病房　／　隔帘','手先到，第二个影子再跟上。退黑要与实物的起光分开检查，看得出投影矩形时先处理边缘。',q['Q2c']
    yield '值班厅　／　电话','十三分钟后首次放出姐姐带下来的影像。照片退出后还有房间里的呼吸，影像轨本身没有声音。',q['Q3a']
    yield '值班厅　／　两份证据','看两组人有没有在同一秒明白手上拿的东西。先留给画面，教授接话时眼神不跟着字幕走。',q['Q3b']
    end=q['Q4a']
    yield '快门之后　／　两扇窗  1','片头在 64:58 预置黑场。65:30 以后，两窗才给出玩家刚才不可能同时看到的视角。',end[:9]
    yield '快门之后　／　两扇窗  2','沿用上一页同一文件的计数。左幅和右幅不可分开拖动。只保留环境、机声与音乐，尾帧留黑。',end[9:]
    yield '侧影　／　玻璃、井道与门','水、风、跟过来的影子和手，各自走独立文件。最后的 Q5e 用两秒全黑检查漏投。',sum([q['Q5'+x]for x in 'abcde'],[])
def plot(doc):
    pages=list(programme(doc));out=D['06']/'放映'/'放映选帧与对时_A3.pdf'
    p=Page(out,'十二号站  ·  放映选帧与对时',420,297)
    assert len(pages)==11
    assert [v for _,_,z in pages for v in z]==[v for r in doc for v in r]
    for title,desc,cards in pages:
        keys=list(dict.fromkeys(v['k'] for v in cards))
        p.mark('/'.join(keys)+'   '+title)
        p.box(0,0,420,297,'#F6F4EC')
        p.box(0,264,420,33,INK)
        p.label(14,283.5,'十二号站    /    02      ·      场内影像',3.3,PALE,'b')
        p.label(14,270.7,'   '.join(keys),5.4,GOLD,'n',maxw=86)
        p.label(108,279.5,title,7.55,WHITE,'s',maxw=208)
        p.label(108,270.6,desc,3.37,PALE,'c',maxw=259)
        p.label(406,281.6,'12 fps',3.76,GOLD,'m','r')
        p.label(406,270.7,f'{p.n:02d} / 11',4.5,WHITE,'n','r')
        many=len(cards)>12;two=keys==['Q4a'];cols=5 if many else 3 if len(cards)<=9 else 4
        step=(392+5)/cols;cw=step-5
        ih=54 if many else 57
        f=3.19 if many else 3.45
        for j,c in enumerate(cards):
            n=c['k'];off=c['code']=='off'
            x=14+(j%cols)*step;top=257.8-(j//cols)*79.3
            p.box(x,top-ih,cw,ih,'#181F21')
            p.image(root/c['image'],x,top-ih,cw,ih,'contain')
            if off:
                p.line(x+1,top-ih+.35,x+cw-1,top-ih+.35,CLAY,.7)
                p.box(x+2,top-ih+2,13.7,6.4,INK)
                p.label(x+8.85,top-ih+3.8,'留黑',3.22,GOLD,'b','c')
            y=top-ih-5.36
            p.label(x,y,n,3.64,CLAY if off else STEEL,'n')
            p.label(x+10.1,y,sl(c['a'])+'–'+sl(c['b']),3.39,INK,'m')
            p.label(x+cw,y,f"f{c['start']:04d} / {c['pick']:04d}",3.35,MUTED,'m','r')
            p.label(x,y-6.66,c['note'],f,INK,'b',maxw=cw)
        if len(cards)<cols*3:
            x=14+(len(cards)%cols)*step;y=257.8-2*79.3
            w=406-x;p.line(x,y,406,y,STEEL,.6)
            p.label(x,y-10,'接下来看哪里',4.6,INK,'b',maxw=w)
            msg=pages[p.n][0]if p.n<len(pages) else '回到放映表，逐个复位'
            p.label(x,y-19,msg,3.86,STEEL,'b',maxw=w)
            p.label(x,y-32,'本页最后出画',3.44,MUTED)
            p.label(x,y-42,sl(cards[-1]['b']),6,INK,'n')
            p.label(x,y-56,'以全场时间为准。并行的卷各自起片。',3.4,MUTED,'c',maxw=w)
        p.line(14,19,406,19,ASH)
        p.label(14,12.05,'场内起止时间    /    f 后为该文件首帧号与选帧号，均从 0 开始。每格取本段约 48% 处。留黑标记只印在纸上。',3.49,INK,'b')
        p.label(14,5.87,'原片无声。按放映表单独送声。每扇窗的边缘、底黑和亮度都要回到实景重看。',3.2,MUTED)
        p.label(406,11.85,'两窗合幅    1280 × 720'if two else '单路画面    960 × 720',3.6,STEEL,'b','r')
        p.label(406,5.62,'投影复排   /   127 段   /   16 卷',3.25,MUTED,'c','r')
        p.next()
    p.done()
