"""One-file reading copy, with a choice of routes through the uncut manuscript."""
from pathlib import Path
import re,html,io,base64
from PIL import Image
src=Path(__file__).resolve().parent
out=src.parent/'deliverables'
text=out/'01_剧本'/'十二号站_玩家视角完整剧情.md'
dest=text.with_name('玩家故事.html')
esc=html.escape
assets=out/'04_Blender'/'场景图'
def photograph(index):
    p=next(assets.glob(f'{index:02d}_*_检视.jpg'))
    buf=io.BytesIO()
    with Image.open(p) as image:
        image.thumbnail((1088,612),Image.Resampling.LANCZOS)
        image.save(buf,'JPEG',quality=84,subsampling=0,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
def chapter(k,a):
    name,*lines=a.strip().split('\n\n')
    when,name=name.split('\u3000',1)
    start,end=when.split(' - ')
    return {'index':k,'start':start,'end':end,'title':name,'lines':lines}
def prose(lines):
    return ''.join('<p>'+esc(line)+'</p>\n'for line in lines)
def section(ch,k):
    x=ch[k]
    split=k==3
    seq=k+1-(k>=5)
    title='两扇门'if split else x['title']
    left=x['start'];right=x['end'];name=f'{seq:02d}'
    chapter_id='p'+name
    menu=f'<a href="#{chapter_id}" data-page="{seq}"><time>{left}</time><span>{esc(title)}</span><i></i></a>'
    mobile=f'<option value="{seq}">{left}　{esc(title)}</option>'
    content=f'<section id="{chapter_id}" class="chapter'+(' fork'if split else'')+f'" data-index="{seq}" tabindex="-1"><header><div class="period"><span>{name}</span><time>{left} ─ {right}</time></div><h2>{esc(title)}</h2></header>'
    if split:
        content+='<div class="chooser" role="group" aria-label="选择支线"><button type="button" data-go="a">只看 A 路</button><button type="button" data-go="b">只看 B 路</button><button type="button" data-go="ab" aria-pressed="true">两路对读</button></div><div class="tracks">'
        for lane,groups,z in zip(('a','b'),[(3,8),(2,8)],ch[3:5]):
            i,j=groups;lines=z['lines'];label=z['title'].split('·')[-1].strip()
            content+=f'<div class="route" data-lane="{lane}"><h3><b>{lane.upper()}</b>{esc(label)}</h3>'
            for a in [lines[:i],lines[i:j],lines[j:]]:content+='<div class="pairpoint">'+prose(a)+'</div>'
            content+='</div>'
        content+='</div><div class="switch"><button type="button" id="other">换一路读</button><a data-page="5" href="#p05">到回风口会合 　↓</a></div>'
    else:content+=prose(x['lines'])
    return menu,mobile,content+'</section>'
def publish():
    raw=text.read_text()
    assert raw==(src.parent/'output'/text.name).read_text()
    name,*parts=raw.split('\n## ')
    assert len(parts)==10 and name.strip()=='# 十二号站'
    a=[chapter(k,t)for k,t in enumerate(parts)]
    assert a[3]['start']==a[4]['start']=='19:30' and len(a[3]['lines'])==11 and len(a[4]['lines'])==10
    menu,mobile,story=['\n'.join(column)for column in zip(*(section(a,k)for k in [0,1,2,3,5,6,7,8,9]))]
    pics=[]
    for k,title,index in zip(['1','2','3','4a','4b','5','6','7','8','9'],
            ['候车室里挂着一排空棉衣','井壁上有一颗星','值班台上留着一部电话','两盘胶卷','病房里留着一张床','百叶后面的通道','通向暗室的岔口','三脚架上的相机','我们回到升降井','墙上的合照'],
            [1,3,20,8,9,17,14,19,2,21]):
        pics.append(f'<img src="{photograph(index)}" data-still="{k}" alt="{title}" '+('class="active"'if k=='1'else'')+' width="1088" height="612">')
    buf=(src/'fiction.inc').read_text().replace('@@PICTURES@@',''.join(pics)).replace('@@MENU@@',menu).replace('@@SELECT@@',mobile).replace('@@CHAPTERS@@',story)
    assert '@@' not in buf
    dest.write_text(buf);print('STORY',len(parts),sum(len(z['lines'])for z in a),dest.stat().st_size)
if __name__=='__main__':publish()
