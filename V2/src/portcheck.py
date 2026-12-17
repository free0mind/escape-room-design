"""Emit browser-specific aperture and head-turn diagnostics. Run after
sweep.cjs final all and viewprint.cjs '{}' approved in the same workspace.
"""
from book import csvfile,sl
from plan import *
import collections
def survey():
    r=json.loads((TEMP/'apertures/approved.json').read_text())
    def spot(v):
        k=v['k']
        if k.startswith('Q3'):return 'E07 右部'
        if k.startswith('Q2'):return ['B05','床帘'][v['i']]
        if k.startswith('Q1'):return ['V1','A03'][v['i']]
        if k=='Q5c':
            if v['time']<2303:return 'V5'
            if v['time']<2313:return 'V6'
            return ['W40 值班厅侧','W47 东岔侧'][v['i']]
        if k=='Q5d':return ['V6','W47 东岔侧'][v['i']]
        return dict(Q0a='衣柜',Q0b='站窗',Q0c='帆布',Q5a='V2',Q5b='V5')[k]
    def score(a,b):return f'{100*a/b:.1f}%'if b else '画外'
    grid=[];pair=collections.defaultdict(list)
    for v in r:
        code=v['k'];t=v['time']
        a,b,c=[v[z]for z in ('crop','alone','current')]
        assert all(0<=q<=p<=m for q,p,m in zip(c,b,a))
        pose=[round(1000*x)for x in v['eye']+v['where']]
        band='C' if c[1] else 'B' if c[0] else 'A' if a[0] else 'X'
        desc={'C':'可见部分中央区','B':'仅见周边','A':'在画内但受遮','X':'当前朝向外'}[band]
        pair[t,v['player']].append(c[1])
        grid.append([code,sl(t),v['player'],v['tag'],spot(v),*pose,*a,*b,*c,score(c[0],a[0]),score(c[1],a[1]),desc])
    assert len(r)==272
    assert all(max(v)>0 for (t,p),v in pair.items() if t in (785,812,849,1914,1946,1958,1996,2314,2318,2327))
    csvfile(D['03']/'表格/11_投影视域抽查.csv',['文件号','全场钟','位置','画面','投影面','眼Xmm','眼Ymm','眼高mm','面心Xmm','面心Ymm','面心Zmm','画内总px','画内中央px','无同伴总px','无同伴中央px','在场总px','在场中央px','总可见比例','中央可见比例','取样结果'],grid)
    print('VIS',len(grid),len(pair),len(set(t for t,p in pair)),len(set(v['k']for v in r)),sum(max(v)>0 for v in pair.values()))
def sweep():
    data=json.loads((TEMP/'check/sweeps-final.json').read_text())
    assert len(data)==21 and len({(v['profile'],v['who'])for v in data})==len(data)
    assert not any(d['n'] for d in data)
    fields=['走法','玩家','每秒帧数','相邻帧对','最大步长发生秒','最大单步夹角度','大于7.5度步数']
    rows=[]
    for v in data:
        rows.append([v['profile'],v['who'],24,4200*24-1,*[round(s,4)for s in v['peak']],v['n']])
    print('SWEEP',sum(v[3]for v in rows),max(v[5]for v in rows))
    csvfile(D['04']/'交互/跟场转向抽检.csv',fields,rows)
if __name__=='__main__':
    survey()
    if 'planes'not in sys.argv:sweep()
