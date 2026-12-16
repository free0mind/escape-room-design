"""Dry role rehearsal for each side. Derive audible lines from the same bus table.
Nodes are time windows for table reads. No triggers or other device outputs."""
import re,math,json,csv,subprocess,base64
import numpy as np
from pathlib import Path
from collections import Counter
from score import sec,stamp,mm,table
from plan import BASE,DEPT,OUT,BUILD
D=DEPT['02']
def when(t):
    ms=round(t*1000);ts,ms=divmod(ms,1000);hr,s=divmod(ts,3600);mi,s=divmod(s,60)
    return f'{hr:02d}:{mi:02d}:{s:02d}.{ms:03d}'
def heard(s):
    takes=[];cuts=[];paths={'A':[],'B':[]}
    for q in s['cues']:
        for m in q['beats']:
            if not m['speaker'] and not m.get('recording'):continue
            t=m['at_s'];k=m['speaker'];tr=q['track']
            recording=m.get('recording')
            if recording:
                v=recording;ident=v['take'];name=v['voice'];line=v['text'];note=v['direction']
                chan=next(b for b in q['buses'] if b['source'].startswith(ident+' '))
                kind='录音';source=chan['dest'];duration=v['seconds']
            else:
                ident=k+'-'+m['clock'].replace(':','');name=s['roles'][k];line=m['line'];note=m['action']
                chan=next((b for b in q['buses'] if b['at_s']==t and b['speaker']==k),None)
                kind='现场';source=chan['dest'] if chan and chan['bus']=='下行' else q['zone']+' 内'
                duration=None
            base=dict(id=ident,clock=m['clock'],cue=q['id'],track=tr,role=k or 'VO',name=name,text=line,note=note,location=source,
                      kind=kind,a=t,duration=duration,group='〔N〕' in line,patch=chan['no'] if chan else '')
            audience=['A','B'] if tr=='ALL' else [tr]
            if ident=='F-2939':
                # Independently staged laugh. No trimming the first second from a spoken file.
                bite=dict(base,id='F-2939-X',text='〔半口笑〕',note='单独留一条无字气笑。A 侧只听见这一下。',role='F',kind='气声',duration=.87)
                cuts.append([m['clock'],'B→A',bite['id'],'仅笑声',chan['dest'],chan['note']])
                takes.append(bite)
                paths['A'].append((bite,'对讲','B→A'))
                paths['B'].append((bite,'本侧','B'))
                base.update(a=t+1,clock=stamp(t+1),note='让开笑声。断开对侧送话后，留在病房说完。',patch='')
            if not recording and chan and chan['bus'] in ('A→B','B→A') and ident!='F-2939':
                target=chan['bus'][-1]
                assert tr!=target
                blocked='单耳' in chan['dest']
                cuts.append([m['clock'],chan['bus'],ident,'仅耳返' if blocked else '送到对侧',chan['dest'],chan['note']])
                if not blocked:
                    paths[target].append((base,'对讲',chan['bus']))
            if not recording and chan and ident!='F-2939':
                base['gate']=chan['to_s']
            takes.append(base)
            for a in audience:
                hearing='录音' if recording else '近声' if chan and chan['bus']=='下行' else '本侧'
                paths[a].append((base,hearing,tr))
    assert len(takes)==175 and len(set(t['id']for t in takes))==175
    assert len(cuts)==8
    for k,items in paths.items():
        items.sort(key=lambda x:x[0]['a'])
        assert len({m['a']for m,_,_ in items})==len(items)
        for i,(r,bus,route) in enumerate(items):
            a=r['a']
            next_at=items[i+1][0]['a'] if i+1<len(items) else 4200
            reel=next(x for x in s['rehearsal'] if x['track'] in (k,'ALL') and x['from_s']<=a<x['to_s'])
            edge=min(next_at,reel['to_s'],r.get('gate',1e9))
            r['latest']=min(r.get('latest',1e9),edge)
    takes.sort(key=lambda x:(x['a'],x['id']))
    for m in takes:
        text=m['text'].replace('〔N〕','七')
        if m['duration'] is None:
            breath=.23*len(re.findall(r'[，。？！]',text))+.27*text.count('…')
            goal=max(1.25,len(re.findall(r'\w',text))*.282+breath)
            duration=round(min(m['latest']-m['a']-.06,goal+.8),2)
            assert duration>=.96,(m,duration)
            m['duration']=duration
        m['b']=round(m['a']+m['duration'],2)
        assert m['b']<=m['latest']+.001,m
        del m['latest']
        if 'gate' in m:del m['gate']
        m['file']=m['id']+('-N4…N7' if m['group'] else '')
    spec=Counter(m['kind']for m in takes)
    assert spec==dict(现场=135,气声=1,录音=39)
    flow={}
    for tr,items in paths.items():
        card=['WEBVTT','',f'NOTE 十二号站  /  {tr} 路  /  仅供听排。〔N〕用实到人数。时轴含开场。','']
        flow[tr]=[]
        for x,via,from_ in items:
            info={'id':x['id'],'via':via,'origin':from_}
            flow[tr].append(info)
            card.extend([x['id'],when(x['a'])+' --> '+when(x['b']),x['name']+('（'+from_+'）' if via=='对讲' else '')+'　'+x['text'],''])
        (D/(tr+'_听排.vtt')).write_text('\n'.join(card)+'\n',encoding='utf-8')
    table(D/'分线听排.csv',[['起秒','停秒上限','开口','窗口秒','底名','类别','声源','所属段','A 听到','B 听到','台词或气声','处理','原话路','事件']]+[
          [m['a'],m['b'],m['clock'],m['duration'],m['file'],m['kind'],m['name'],m['track'],
           *[next((j['via']for j in flow[r]if j['id']==m['id']),'—')for r in 'AB'],m['text'],m['note'],m['patch'],m['cue']]for m in takes])
    table(D/'两侧人声切换.csv',[['开口','向','底名','送达范围','接收点','提示']]+sorted(cuts))
    return dict(calls=takes,paths=flow,beds=s['rehearsal'],cuts=sorted(cuts))
def envelopes(beds):
    # 10 bins/sec. Read each original AAC file once, never embed a second recording.
    root=BUILD/'beds';root.mkdir(exist_ok=True)
    for x in beds:
        p=OUT/x['clip'];n=x['to_s']-x['from_s'];dest=root/(p.stem+'.bin')
        if dest.exists() and dest.stat().st_mtime>p.stat().st_mtime and dest.stat().st_size==n*10:
            data=dest.read_bytes()
        else:
            h=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-vn','-ac','1','-ar','6000','-f','f32le','-'])
            q=np.frombuffer(h,dtype='<f4');k=n*6000
            assert abs(len(q)-k)<4096
            if len(q)<k:q=np.pad(q,(0,k-len(q)))
            rms=np.sqrt(np.mean(q[:k].reshape(n*10,600)**2,axis=1))
            data=np.clip(255*(63+20*np.log10(1e-7+rms))/56,0,255).astype(np.uint8).tobytes()
            dest.write_bytes(data)
        x['wave']=base64.b64encode(data).decode('ascii')
def publish():
    data=heard(json.loads((D/'show.json').read_text()))
    envelopes(data['beds'])
    print(len(data['calls']),{k:len(v)for k,v in data['paths'].items()})
    page=BASE/'production/design/hearing.html'
    if page.exists():(D/'分线听排.html').write_text(page.read_text().replace('__SPEECH__',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
if __name__=='__main__':publish()
