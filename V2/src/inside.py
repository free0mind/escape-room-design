"""Tight plan. No performer uses space outside of the 15x10 axes.
Starts with five actors in empty rooms. Unused scene cells rotate into quiet
waiting positions. Keep all exits, technical and guest services independent.
"""
from shortway import *
from itertools import combinations
def pick(k,p,t0,t1):
    q=ensemble()[k];a,b=absolute(t0),absolute(t1)
    p.at(a,q.pos(a))
    for t,x,y in q.log:
        if a<t<b:p.at(t,(x,y))
    p.at(b,q.pos(b))
    return p
def internal():
    team={}
    b2k=[(13.954,7.77),(13.973,7.171),'G8',(13.667,5.588),(11.514,5.663),(10.307,5.772),'G6',(8.426,6.528),(7.285,6.981)]
    # Professor waits inside the dogleg.
    p=team['V']=PathMark('V',(5.126,1.792))
    p.go('01:57','02:05',(4.611,1.274),'G1',(3.623,.871))
    pick('V',p,'02:07','39:49')
    p.go('39:49','40:02',(6.755,9.42),(7.19,9.691))
    # Behind L, below the light. No one passes him on the north.
    p.go('42:02','42:22',(7.205,9.348),(7.433,9.131))
    p.go('44:19','44:33',(9.153,9.126),(9.85,9.159),'S2')
    p.go('44:33','44:51',*r1)
    p.go('44:51','44:56',(14.04,3.999))
    pick('V',p,'45:00','59:51')
    p.go('59:52','60:33',(14.073,4.241),*r1[9:0:-1],r1[0],(9.72,8.044),(8.91,8.032),(7.55,7.572),(6.027,6.589)).end()
    # N uses the now vacant T-shaped junction between the two branches.
    n=team['N']=PathMark('N',(7.211,6.782))
    n.go('10:21','10:53',(6.886,6.419),NK)
    pick('N',n,'11:11','22:25')
    n.go('22:25','22:48',*b2k[:5])
    n.go('22:49','23:10',*b2k[5:])
    n.go('28:59','29:45',*b2k[-2:1:-1])
    n.go('29:45','29:54',*b2k[1::-1])
    pick('N',n,'29:59','35:40')
    n.go('35:40','35:57','S2',(9.847,9.078),(10.48,9.055))
    n.go('44:19','44:25',(9.876,9.008),'S2')
    n.go('44:25','44:42',*r1)
    n.go('44:42','44:49',(14.17,3.742),(14.152,3.117))
    pick('N',n,'44:56','65:15')
    n.go('65:15','65:29',(3.826,1.656),(3.979,1.305),'G1',(4.993,1.691),(5.313,2.155)).end()
    l=team['L']=PathMark('L',(5.418,9.136))
    l.go('15:48','16:16',(6.031,9.134))
    pick('L',l,'16:17','16:36')
    l.go('16:36','16:48',(6.732,9.216),(5.431,9.157))
    l.go('20:10','20:37','S1',(5.525,7.724),(6.22,7.634))
    l.go('28:19','28:39',(5.46,7.753),'S1',(5.442,9.142),(5.075,9.156))
    l.go('34:17','34:25',(5.609,9.159),(6.408,9.145),(6.743,9.297))
    pick('L',l,'34:26','41:26')
    l.go('41:27','41:49',(7.858,9.387),(8.477,9.144),(8.776,9.111))
    l.go('44:13','44:17',(9.257,9.077),(9.824,9.060),'S2')
    l.go('44:17','44:34',*r1)
    l.go('44:34','44:42',(14.096,3.54),(13.642,3.031),(13.666,2.574))
    pick('L',l,'45:00','59:33')
    l.go('59:37','59:48',(13.58,3.43),(13.549,3.707))
    l.go('59:55','60:04',(14.04,4.041),r1[-1],'S10',(13.83,5.64))
    l.go('60:04','60:37',*r1[7:0:-1],r1[0],'S2',(9.788,9.092),(8.453,9.154),(7.185,9.47)).end()
    # The tall performer never passes another person in K. Remove his full
    # extension at the marked backstage hold before any regular-height door.
    m=team['M']=PathMark('M',(8.848,9.19))
    m.at('14:44')
    pick('M',m,'14:55','16:51')
    m.go('16:51','17:13',(7.666,9.21),(6.99,9.47))
    m.go('23:26','23:49',(6.313,9.192),(5.118,9.112))
    m.at('25:47')
    pick('M',m,'26:04','26:49')
    m.go('26:49','27:11',(4.204,9.255),(5.525,9.143),(7.35,9.242),(8.897,9.171),(10.48,9.055))
    m.go('35:24','35:34',(9.811,9.099),(8.901,9.124))
    pick('M',m,'36:26','41:44')
    m.go('41:44','42:01',(9.803,9.045))
    m.go('44:12','44:28','S2',(9.846,8.004),(8.961,7.903),(6.139,7.558),(5.863,6.775))
    m.go('54:02','54:43',(7.556,6.833),(8.787,6.184),*r1[4:9])
    m.go('57:14','57:30',(13.862,5.142))
    m.go('57:39','58:04',(13.95,5.851),'G8',(13.938,7.787),(14.2,8.268)).end()
    # C into A after both groups are back in E.
    u=team['U']=PathMark('U',(11.896,1.631))
    u.go('32:17','33:31',(11.956,4.356),*CX[1:],(8.611,2.065),(6.767,1.976),(6.509,2.735),'G3',*WE[:3],(4.398,5.111),*WA[4:],(1.32,8.103))
    via=[(1.46,8.152),(2.141,8.736),(2.331,8.892),(2.48,9.01),'S8',(3.30,9.182),(4.721,9.081)]
    u.go('37:26','37:50',*via)
    pick('U',u,'37:51','41:19')
    u.go('41:19','42:02',*via[::-1],(1.245,7.885)).end()
    return team
def check3(printall=True):
    m=internal();teams={**audience(),**m}
    distances=[(i,j,*interval(a,b))for (i,a),(j,b)in combinations(teams.items(),2)]
    badpairs=[r for r in distances if r[2]<.5]
    g=corridor(m,geometry());badw=[r for r in g if r[1]<.205]
    print('PAIRS',badpairs,'STATIC',badw)
    if badpairs or badw:
        for i,j,d,t in badpairs:print(i,j,sl(t),tuple(map(float,teams[i].pos(t))),tuple(map(float,teams[j].pos(t))))
        for i,d,t,c in badw:
            obs=geometry()[c]
            p=m[i]
            for (t,x,y),(u,v,w)in zip(p.log,p.log[1:]):
                l=LineString([(x,y),(v,w)])
                if l.distance(obs)<.205 and c not in ['P/C02','P/C07','P/C08','P/C03']:print(i,c,round(l.distance(obs),3),sl(t),x,y,v,w)
        return
    assert all(.23<=x<=14.77 and .23<=y<=9.77 for p in teams.values()for _,x,y in p.log)
    assert not badpairs and not badw
    d=D['02']/'走位'
    rows=routeStats(m)
    csvfile(d/'内循环_步程.csv','编号 角色 参与 路程m 最高均速m每秒 标点间移动时长 关键帧数'.split(),rows)
    savej(d/'内循环_备选.json',dict(mode='严格占地版。须配合 A25 和 A26 切换影像与调度。无场外演员候演。',unit='m',paths={k:p.log for k,p in m.items()},checks=distances,edges=g))
    print('TIGHT',rows)
if __name__=='__main__':check3()
