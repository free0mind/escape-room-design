"""Verify the ST12 rehearsal workbook against the score, one cell at a time. No office suite needed."""
from pathlib import Path
from zipfile import ZipFile
import csv,math,unicodedata,sys
from xml.etree import ElementTree as Tree
from plan import DEPT as D
NAME='ST12_排演工作簿.xlsx'
STEPS=[
    ('全轨','全轨表',119,3,list(range(18)),(1,2),(3,),21),
    ('逐拍','分秒提示',700,3,list(range(13)),(0,),(1,4),13),
    ('人声','分线听排',175,3,[2,13,7,5,6,10,8,9,11,0,1,3,4,12],(0,),(9,10,11),14),
    ('试光','演出光表',171,4,list(range(11)),(0,),(1,7),11),
    ('机关','设备点表',36,3,list(range(10)),(1,2),(5,6),10),
    ('换装','换装时间预算',10,4,list(range(11)),(1,2),tuple(range(3,10)),20)]
def clean(t):return unicodedata.normalize('NFC',t.replace('\n','').replace('\r',''))
def check(file=None,private=None):
    fields=0;fx=0;measured=0;seconds={'A':0,'B':0}
    with ZipFile(file or D['02']/NAME) as z:
        assert z.testzip() is None
        assert not any('vbaproject' in k.lower() or 'externalLinks' in k for k in z.namelist())
        for k in z.namelist():
            if private:private(file or D['02']/NAME,z.read(k))
        def parse(k):return Tree.fromstring(z.read('xl/'+k+'.xml'))
        strings=[''.join(t.itertext()) for t in parse('sharedStrings').findall('{*}si')]
        book=parse('workbook')
        assert [s.get('name') for s in book.findall('.//{*}sheet')]==[i[0] for i in STEPS]
        assert book.find('{*}calcPr').get('calcMode')=='autoNoTable'
        for i,(tab,src,n,pin,select,times,numbers,w) in enumerate(STEPS,1):
            sh=parse(f'worksheets/sheet{i}')
            assert sh.find('.//{*}pane').get('topLeftCell')==chr(65+pin)+'8'
            t=parse(f'tables/table{i}')
            addr=f'B7:{chr(65+w)}{n+7}'
            assert t.get('ref')==addr and t.find('{*}autoFilter').get('ref')==addr
            cells={e.get('r'):e for e in sh.findall('.//{*}c')}
            for cell in cells.values():
                assert cell.get('t')!='e',cell.attrib
                if cell.find('{*}f') is not None:fx+=1
            assert len(sh.findall('.//{*}dataValidation'))=={1:1,6:5}.get(i,0)
            def value(k):
                if k not in cells:return ''
                c=cells[k]
                v=c.findtext('{*}v') or ''
                return strings[int(v)] if c.get('t')=='s' else v
            dept=D['01' if src=='换装时间预算' else '02']
            with (dept/(src+'.csv')).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))[1:]
            assert len(rows)==n
            for j,row in enumerate(rows,8):
                for num,idx in enumerate(select):
                    ref=chr(66+num)+str(j);v=value(ref);expected=row[idx]
                    if num in times:
                        a,b=map(float,expected.split(':'));ok=abs(float(v)*86400-(a*60+b))<1e-5
                    elif num in numbers:ok=math.isclose(float(v),float(expected),abs_tol=1e-7)
                    else:ok=clean(expected)==clean(v)
                    assert ok,(tab,ref,v,expected)
                    fields+=1
                if tab=='全轨':
                    assert not value('T'+str(j)) and not value('V'+str(j))
                    assert cells['U'+str(j)].find('{*}f') is not None
                    for side in seconds:
                        if value('F'+str(j)) in ('ALL',side):seconds[side]+=float(value('E'+str(j)))
                if tab=='换装':
                    assert not any(value(c+str(j)) for c in 'MNOPQU')
                    assert all(cells[c+str(j)].find('{*}f') is not None for c in 'RST')
                    measured+=5
    assert seconds=={'A':4200,'B':4200}
    return dict(tabs=len(STEPS),source_fields=fields,formula_cells=fx,timing_entries=measured,seconds=seconds)
if __name__=='__main__':print(check(Path(sys.argv[1]) if len(sys.argv)>1 else None))
