
"""Camera masters for in-world reels. 24 fps editorial scene source, alternate
frames printed at 12/s. Projection and sound clocks are described in seconds."""
from plan import *
FROOT=D['06']/'放映'
BASEFILM=D['04']/'旧卷摄影_02.blend'
OUTPUT=TEMP/'render/film'
stills=D['04']/'片场照'
cameras=[
 ('BUS','沙里那辆车',12,'Q0','18.04.2000'),
 ('OUT','板缝',10,'Q0','18.04.2000'),
 ('CAL','镜头对准椅子',9,'Q1','III / 78'),
 ('TAG','留下号码',6,'Q1','III / 78'),
 ('WET','手还在往下滴',9,'Q1','III / 78'),
 ('TIN','穿上以后',8,'Q1','III / 78'),
 ('SPL','片尾脱齿',5,'Q1','III / 78'),
 ('BED','松开的床腿',11,'Q2','1980'),
 ('MAT','他睡地上',10,'Q2 Q4','1980 / 1983'),
 ('LET','盖住镜头的信',7,'Q2','1980'),
 ('REC','答录带',7,'Q3','17.04.2000'),
 ('VNT','鞋跟',8,'Q4','1990'),
 ('EAR','铁网后面',10,'Q4','1990'),
 ('HLD','她一直站在这儿',9,'Q4','1990—2000'),
 ('RIM','牵手',12,'Q4','2000'),
 ('END','背靠着门',12,'Q4','2000'),
 ('CRL','很低的一张脸',9,'Q5','2000'),
 ('PAL','隔着帘子',8,'Q2 Q5','2000'),
 ('SHT','再拍一张',7,'Q4','1983')]
shots={}
last=0
for no,(k,title,d,q,date)in enumerate(cameras,1):
    shots[k]=dict(id=k,num=no,name=title,duration=d,chan=q,start=last+1,end=last+d*24,epoch=date)
    last+=d*24
