"""Offline bilingual cover and local catalogue. All file links are relative to deliverables."""
from plan import BASE,OUT,DEPT,BUILD,rooms,windows,doors,walls,props
from shots import items
from score import refs,mm
from pathlib import Path
from html import escape as esc
import shutil,json,sys,os,csv
font='ui-monospace, Menlo, monospace'
D=DEPT
def path(p):return str(Path(p).relative_to(OUT))
def href(url,caption,aux='',cls='',extra=''):
    return f'<a class="{cls}" href="{esc(str(url))}" {extra}>{esc(str(caption))}'+(f'<small>{esc(aux)}</small>' if aux else '')+'</a>'
def link(p,caption,aux='',cls='',extra=''):
    return href(path(p),caption,aux,cls,extra)
def media(kind,content,src,title,extra=''):
    return '<button type="button" data-'+kind+'="'+esc(str(src))+'" data-title="'+esc(title)+'" '+extra+'>'+content+'</button>'
def eye(k,mode):
    return path(D['04']/'场景图'/('POV%02d_%s场.jpg'%(k,'明' if mode else '暗')))
def clean(p):
    return p.is_file() and not p.name.startswith('.') and p.suffix!='.blend1' and p.name not in ['index.html','SHA256SUMS.txt','校验结果.json']
def jsonstr(ob):return json.dumps(ob,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def chart():
    # Physical ground plan. Route line bends through the same openings as A03.
    svg=['<svg role="group" class="diagram" aria-label="六室平面，点按各室切换讲解" viewBox="-16 -16 632 432" xmlns="http://www.w3.org/2000/svg">']
    def xy(x,y):return round(x*40,2),round((10-y)*40,2)
    def rect(x,y,w,h,attr):
        u,v=xy(x,y+h);svg.append(f'<rect x="{u}" y="{v}" width="{w*40:.1f}" height="{h*40:.1f}" {attr}/>')
    def seg(x,y,u,v,cl):
        x,y=xy(x,y);u,v=xy(u,v)
        svg.append(f'<path class="{cl}" d="M{x} {y}L{u} {v}"/>')
    def trajectory(points,code,cls):
        xyz=' '.join(str(x)+','+str(y)for x,y in [xy(*j) for j in points])
        svg.append(f'<polyline class="route {cls}" data-run="{code}" points="{xyz}"/>')
    lettering=[]
    for code,(name,x,y,u,v) in rooms.items():
        if code=='K':continue
        svg.append(f'<g data-map="{code}" role="button" tabindex="0" aria-label="{code} {name}">')
        rect(x,y,u-x,v-y,'class="room"')
        cx,cy=xy((x+u)/2,(y+v)/2)
        offs=1 if y==0 else 4
        svg.append('</g>')
        lettering.append(f'<text x="{cx}" y="{cy+offs-7}" class="index mark">{code}</text><text x="{cx}" y="{cy+offs+16}" class="title mark">{name}</text>')
    rect(.1,4.27,14.8,1.46,'class="lane"')
    svg.append('<text x="111" y="205" class="index">K　检修廊</text>')
    svg.append('<g pointer-events="none">')
    for _,x,y,u,v,w in walls:seg(x,y,u,v,'shell')
    for code,(x,y,w,side) in windows.items():seg(x-w/2,y,x+w/2,y,'glass')
    for code,p in props.items():
        if p['z']>.15 or code.startswith('H') or code.startswith('G'):continue
        rect(p['x']-p['dx']/2,p['y']-p['dy']/2,p['dx'],p['dy'],'class="fixed"')
    mid=(12.75,2.65)
    trajectory([(1.02,.08),(1.02,2.65),mid],'R1 R2 R3','both')
    trajectory([mid,(14.06,2.65),(14.06,5),(5.64,5),(5.64,7.39),(7.5,7.39)],'R3 R5','a')
    trajectory([mid,(14.06,2.65),(14.06,7.39),(7.5,7.39)],'R4 R5','b')
    trajectory([(7.5,7.39),(1.16,7.39),(1.16,8.52),(.08,8.52)],'R5 R6','both')
    for x,y,r,css in [(1.02,.1,5,'dot'),(.08,8.52,5,'dot'),(7.5,7.39,5,'joint'),(*mid,5,'joint')]:
        u,v=xy(x,y);svg.append(f'<circle class="{css}" cx="{u}" cy="{v}" r="{r}"/>')
    for x,y,g,cl in [(8.1,4.63,'A','a-text'),(11.77,7.03,'B','b-text')]:
        u,v=xy(x,y);svg.append(f'<text class="{cl} index" x="{u}" y="{v}">{g}</text>')
    svg.extend(lettering)
    svg.append('</g></svg>');return ''.join(svg)
def create():
    folders={k:v.name for k,v in D.items()}
    previews={'空罐':122,'物证':218,'盆沿':380}
    for nm,f in previews.items():
        src=BUILD/'inserts'/('%04d.jpg'%f);output=D['09']/(nm+'.jpg')
        if src.exists():shutil.copyfile(src,output)
    s=[]
    for unit in items():
        f=D['08']/unit['video'];a=unit['id']
        dim=D['08']/'压光版'/unit['video'];low=D['04']/'场景图'/('POV%02d_压光.jpg'%a)
        assert low.exists()
        s.append({**unit,'ready':f.exists(),'src':path(f),'dark':eye(a,False),'light':eye(a,True),'low':path(low),'dim':path(dim) if dim.is_file() and dim.stat().st_size>32_000 else ''})
    areas=[
      ['00:00','09:00','失踪','Q0600','风口里伸来一只长手。刚才还让学生留在门口的警察，突然决定带所有人下井。','P · V · F','G1　回风口',1],
      ['09:00','19:00','下行','Q1310','一件棉衣从警察手里传到女孩手里。井壁在向上走，脚下只轻轻偏了一下。','P · F','T1　纵轴侧摆',2],
      ['19:00','35:30','A 跟警察','Q2620A','23:00 起，留在调度室的人看见高耸的铝罐。监控又倒回两秒，长手正把另一道影子拦在门外。','P · M1','G3　观察百叶',3],
      ['23:00','35:30','B 跟姐姐','Q2930B','走过检修廊的人看见两只腕带。姐姐在盆沿上敲出一场雨，停在最后一拍。窗后补了一声雷。','F · V · L','G4　观察玻璃',4],
      ['35:30','52:00','合流','Q4310','两边第一次看见同一只长手把背留给学生。离座后，警察独自走到玻璃外，再没走回来。','P · F · V · L · M','T2　短程升沉',6],
      ['52:00','70:00','换天气','Q6320','姐姐又一次在盆沿敲雨。车已经到西门，最后的闸门要关了。她还在等一个伸手的动作。','F · V · L · M','G6　北闸',8]]
    zones=[]
    for i,(lo,hi,cap,cue,para,who,piece,num) in enumerate(areas):
        code='R'+str(i+1)
        zones.append(dict(code=code,title=rooms[code][0],start=lo,end=hi,head=cap,cue=cue,p=para,who=who,piece=piece,num=num,src=path(next((D['04']/'场景图').glob(code+'_*jpg')))))
    film=D['09']/'十二号站_主题介绍.mp4'
    tour=D['04']/'总装与六室明场.mp4'
    with (D['09']/'剪辑表.csv').open(encoding='utf-8-sig') as stream:chapters=[[int(o[0]),o[4]]for o in list(csv.reader(stream))[1:]]
    plates=[q for q in refs if q['kind'] in ('戏内媒体','备用影版') and (q['key']!='G6F' or (OUT/q['file']).is_file())]
    proof={'P22':'03_第三步','P14':'05_拦截','G6V':'06_守门','G6F':'07_回风替影'}
    for q in plates:
        tag=q['key']
        if tag in proof:q['poster']='06_素材/放映带/'+proof[tag]+'.jpg'
        else:
            dst=D['06']/'放映带'/(tag+'_窗片.jpg')
            p=BUILD/'rolling'/(tag+'-'+str(1 if tag!='G2S' else 3)+'.jpg')
            assert p.exists()
            shutil.copyfile(p,dst);q['poster']=path(dst)
        q['duration']=mm(q['to_s']-q['from_s']);q['clock']=mm(q['from_s'])
    music=[dict(src=path(p),title=p.stem.replace('_','　'),len='03:00' if p.stem.startswith('ST12') else '00:30') for p in sorted((D['06']/'声音').glob('*.m4a'))]
    browse=[]
    for file in sorted(OUT.rglob('*')):
        if not clean(file):continue
        browse.append([path(file),file.stat().st_size])
    teaser=D['07']/'十二号站_无剧透预告.mp4'
    attrib=dict(teaser=path(teaser) if teaser.exists() else '',scenes=s,zones=zones,files=browse,titles=chapters,media=plates,music=music,
        film=path(film) if film.exists() else '',tour=path(tour) if tour.exists() else '')
    if 'release' in sys.argv:
        assert all(r['ready'] and r['dim'] and (OUT/r['light']).exists() and (OUT/r['dark']).exists() for r in s)
        assert attrib['film'] and attrib['tour'] and attrib['teaser'] and len(plates)==9
    keys={'DATA':jsonstr(attrib),'PLAN':chart()}
    html=(BASE/'production/design/home.html').read_text()
    for r,q in keys.items():assert '__'+r+'__' in html;html=html.replace('__'+r+'__',q)
    (OUT/'index.html').write_text(html)
    print('Catalogue',len(browse),'files,',sum(x['ready'] for x in s),'shots',len(plates),'projection media')
if __name__=='__main__':create()

