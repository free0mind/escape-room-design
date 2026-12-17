"""Optional transfer when the venue has a north service apron but no through
staff loop to the east. Never a contingency to run mid-show. Requires an empty
monitored R corridor, the existing exterior exits and blackout lips at S10/G9."""
from runcheck import *
r1=[(9.876,8.044),(9.378,7.622),(8.946,7.177),(8.855,6.314),'G6',(10.103,5.887),(11.328,5.664),(12.51,5.54),(13.828,5.627),'S10',(14.092,4.266)]
def prefix(p,t):
    a=absolute(t)
    v=p.pos(t)
    p.log=[r for r in p.log if r[0]<a]
    p.at(t,v);return p
def join(p,time):
    t=absolute(time)
    x=ensemble()[p.k]
    p.at(time,x.pos(t))
    for a,b,c in x.log:
        if a>t:p.at(a,(b,c))
    return p
def variants():
    team=ensemble()
    n=prefix(team['N'],'35:48')
    n.go('35:49','36:04',(9.847,9.078),(10.48,9.055))
    n.go('44:11','44:18',(9.876,9.008),'S2')
    n.go('44:18','44:41',*r1)
    n.go('44:41','44:49',(14.17,3.742),(14.152,3.117))
    join(n,'44:56')
    u=prefix(team['U'],'41:38')
    u.go('41:39','42:01',(2.81,11.273),(1.828,11.273)).end()
    v=prefix(team['V'],'40:10')
    v.go('40:16','40:42',(6.57,11.384),(5.215,11.326))
    v.go('43:29','43:55',(7.15,11.326),'S6',(7.729,9.36))
    v.go('44:13','44:29',(9.193,9.126),(9.85,9.159),'S2')
    v.go('44:29','44:53',*r1)
    v.go('44:53','44:56',(14.04,3.999))
    join(v,'45:00');prefix(v,'59:51')
    v.go('59:52','60:28',(14.073,4.241),*r1[9:0:-1],r1[0],'S2',(9.869,9.127),(8.954,9.10),(7.24,9.49),'S6',(7.23,10.76))
    v.go('60:29','60:38',(5.34,10.915)).end()
    l=prefix(team['L'],'41:45')
    l.go('42:36','43:14',(7.143,10.475),'S6',(7.485,9.417),(9.216,9.135),(9.815,9.085))
    l.go('44:04','44:07','S2')
    l.go('44:07','44:30',*r1)
    l.go('44:30','44:42',(14.096,3.54),(13.642,3.031),(13.666,2.574))
    join(l,'45:00');prefix(l,'59:33')
    l.go('59:37','59:48',(13.58,3.43),(13.549,3.707))
    l.go('59:55','60:04',(14.04,4.041),r1[-1],'S10',(13.83,5.64))
    l.go('60:04','60:37',*r1[7:0:-1],r1[0],'S2',(9.788,9.092),(8.453,9.154),(7.185,9.554),'S6',(7.23,10.776)).end()
    m=prefix(team['M'],'52:31')
    m.go('54:02','54:55',(7.164,10.497),'S6',(7.655,9.462),(9.493,9.126),(9.814,9.129),'S2',*r1[:9])
    m.go('57:14','57:30',(13.862,5.142))
    m.go('57:39','58:04',(13.95,5.851),'G8',(13.938,7.787))
    m.go('58:16','58:47',(14.254,8.041),(14.478,8.578),'D6',(16.58,8.73)).end()
    return team
def check():
    m=variants();teams={**audience(),**m}
    distances=[(i,j,*interval(a,b))for (i,a),(j,b)in combinations(teams.items(),2)]
    badpairs=[r for r in distances if r[2]<.5]
    g=corridor(m,geometry());badw=[r for r in g if r[1]<.205]
    print('PAIRS',badpairs,'STATIC',badw)
    if badpairs or badw:
        diagnostic(teams)
        return
    assert not badpairs and not badw
    rows=routeStats(m);d=D['02']/'走位'
    csvfile(d/'东侧不贯通_备选步程.csv','编号 角色 参与 路程m 最高均速m每秒 标点间移动时长 关键帧数'.split(),rows)
    savej(d/'东侧不贯通_备选.json',dict(mode='替换相关调度后整场复排。主时轴和全程走位使用常规版。',unit='m',paths={k:p.log for k,p in m.items()},checks=distances,edges=g))
    print('ALT',rows)
if __name__=='__main__':check()
