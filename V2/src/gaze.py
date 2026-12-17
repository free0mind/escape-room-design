"""Bundle fixed eye-level, full 360° panoramas with a two-mode local reader."""
from sphere import *
from jobmeta import jpg
import csv,json,base64,io,urllib.parse
from PIL import Image
ROOT=Path(__file__).resolve().parent
PLACES=[
 ('候车室','看窗缝',-101,1,'看左边。先有百叶漏进来的一小条黄光，才轮到衣领。'),
 ('升降井','回看座位',157,-16,'转个身，星记看不见了。座位背后的墙近在手边。'),
 ('洗印室 · A','看仪表',-143,-8,'视线从仪表扫过胶片台，才落到百叶。还记得片子结束前谁站在这里吗？'),
 ('隔离病房 · B','看监视器',62,-3,'家里的带子在窗边。把目光从监视器移回枕头上。'),
 ('值班厅','看电话',-146,-12,'电话在身后，线却伸进了窗里。把两处位置连起来看。'),
 ('值班厅','看东岔口',92,-4,'窗里的人堵住了两边，玩家能走的路在右手。'),
 ('放映厅','回看凳子',137,-17,'三个人在窗内，地板上最后几块亮色留给我们的椅子。'),
 ('放映厅','看回程门',-55,-1,'从窗边往左看。门外的蓝绿色墙面把队伍领回井口。')]
def enc(b):return base64.b64encode(b).decode('ascii')
def generate(proof=False):
    root=TEMP/('spinproof'if proof else'sphere')
    q=ROOT/'gaze.inc';body=q.read_text()
    charts=list(csv.DictReader((D['08']/'镜头表.csv').read_text(encoding='utf-8-sig').splitlines()))
    assert len(charts)==8
    records=[];banks=[];rows=[]
    for i,(where,caption,lon,lat,hint)in enumerate(PLACES,1):
        mode={k:json.loads((root/f'{k}{i}.json').read_text())for k in 'BD'}
        meta=mode['B'];comp=mode['D']
        assert all(meta[k]==comp[k]for k in ['frame','xyz','pitch','flat','lens','px'])
        assert proof or meta['px']==[4096,2048]
        for key in ['B','D']:
            data=jpg((root/f'{key}{i}.jpg').read_bytes())
            assert b'Blender:File:'not in data[:8000]
            banks.append('<script type="application/octet-stream" id="src-'+key+str(i)+'">'+enc(data)+'</script>')
        im=Image.open(OUT/f'08_预演/选帧/{i:02}.jpg')
        im.thumbnail((290,164),Image.Resampling.LANCZOS)
        src=io.BytesIO();im.save(src,format='JPEG',quality=89)
        row=charts[i-1];m,s=map(int,row['场时'].split(':'))
        minute,sec=divmod(60*m+s+FRAME[i-1]/24,60)
        t=f'{int(minute):02}:{sec:05.2f}';order='AB'[i==4]
        deg=math.degrees(math.atan2(meta['flat'][1],meta['flat'][0]))
        hfov=math.degrees(math.atan(.5*meta['sensor']/meta['lens']))*2
        kc=dict(id=i,place=where,shot=row['题'],cue=row['段'],at=t,sec=60*m+s+FRAME[i-1]/24,route=order,guest='P4'if i==4 else'P1',
                rgba=enc(src.getvalue()),hint=hint,turn=caption,az=lon,el=lat,look=row['注意动作'],f=meta['frame'],pitch=meta['pitch'],
                origin=meta['xyz'],head=deg,hfov=hfov,px=meta['px'],start=row['场时'])
        records.append(kc)
        rows.append([i,t,row['段'],where,meta['frame'],*[round(r,4)for r in meta['xyz']],round(deg,3),round(meta['pitch'],3),round(hfov,3)])
    data={'walls':[[*w['a'],*w['b'],w['t']]for w in walls],'space':[list(v[1])for v in ZONES.values()],'list':records}
    body=body.replace('§DATA§',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('§BANK§','\n'.join(banks))
    assert '§'not in body
    dst=TEMP/'check/sphere.html'if proof else P/'玩家眼位全景.html'
    dst.write_text(body)
    if not proof:
        with (P/'全景相机.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow(['镜头','场时','段','地点','源帧 1','X 米','Y 米','眼高 米','朝向 ° 东0北90','俯仰 °','原水平视野 °']);w.writerows(rows)
    print('Spheres pairs',len(records),dst.name,dst.stat().st_size,flush=True)
    assert dst.stat().st_size<90_000_000
if __name__=='__main__':generate('proof'in sys.argv)
