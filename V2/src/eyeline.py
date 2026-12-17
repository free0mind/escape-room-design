"""Directional score for sightline review. The original scene pivots are
referenced in metres; side movement is interpolated in walking time."""
from troupe import *
from functools import lru_cache
marks={**audience(),**ensemble()}
# Times at which a new focal station is established. Leads leave the group as
# indicated in the script, so eyes pass on to windows, bells and isolated sound.
CUES={
 '00:00':(1.74,3.52,1.53),'00:46':(2.598,3.51,1.65),'01:03':(2.923,3.517,1.834),
 '01:22':(.144,1.47,1.661),'01:43':(1.99,.25,.906),'02:00':'V','03:24':(4.02,2.914,1.21),'03:52':'V','04:37':(.45,2.08,.628),'04:55':'V',
 '06:13':(4.31,1.161,1.25),'06:44':'V','07:15':(7.94,3.29,1.435),'08:43':(7.96,3.36,1.115),'09:14':(7.96,3.36,1.59),'09:25':'V',
 '10:42':(6.53,3.24,1.18),'11:15':(4.88,5.85,1.307),'11:30':'V','12:00':'N','12:38':'V','13:17':(5.94,5.67,1.261),'13:46':'N','14:19':(6.203,5.89,1.142),
 '15:06':(7.93,9.19,1.679),'15:54':(7.63,9.149,1.912),'16:22':(7.358,8.968,1.52),'16:50':'N','17:27':'V','18:10':'N',
 '18:42':(6.36,6.135,1.11),'19:04':'V',
 '31:30':(6.294,6.00,1.237),'31:58':'N','32:38':'V','33:14':'N','33:38':'V','33:59':(6.144,5.658,.994),'34:11':'V',
 '34:23':(7.631,8.968,1.432),'34:33':(7.91,8.643,1.088),'34:43':'N','35:48':(9.752,8.518,1.24),
 '36:02':(7.769,9.044,1.498),'36:35':(8.103,9.09,1.967),'37:31':(7.99,5.159,.737),'38:22':(9.133,5.599,.982),
 '38:54':(6.624,9.181,.894),'39:50':(7.721,9.142,1.197),'40:13':(6.605,9.286,1.241),'40:33':(8.346,9.367,1.683),
 '40:48':(7.673,8.953,1.452),'41:34':(9.356,6.11,1.0),'42:24':(13.682,4.916,1.124),'43:19':(12.176,4.893,.677),
 '44:09':(13.08,2.861,.774),'45:06':(13.987,2.903,1.202),'46:34':(13.78,2.659,.428),
 '46:59':(13.852,2.708,1.46),'47:45':(13.815,2.972,1.511),'48:18':(13.605,2.051,1.011),'49:48':(13.605,1.894,1.125),
 '50:25':(13.741,3.101,1.425),'51:05':(13.884,3.281,1.489),'51:17':(13.876,3.227,1.618),
 '51:30':(13.926,3.204,1.427),'52:54':(13.641,2.212,1.114),'53:26':(14.166,2.712,1.403),'54:21':(14.142,2.956,.216),
 '54:48':(14.246,2.889,1.334),'55:46':(14.432,3.04,1.233),'56:35':(13.563,1.776,1.035),
 '57:29':(14.41,3.922,1.941),'57:57':(14.071,3.104,1.156),'58:34':(13.498,1.856,1.114),
 '59:02':(13.377,3.01,1.413),'59:14':(12.98,3.104,1.288),'59:28':'N','60:48':(12.118,4.942,1.311),
 '61:23':'N','62:14':(7.915,3.287,1.239),'63:16':(7.963,3.366,1.411),'63:49':'N','64:19':(2.202,.22,.791),
 '64:42':(.439,1.746,.681),'65:01':'N','65:18':(1.863,3.383,1.556),'65:57':(1.334,3.38,1.391),
 '67:19':(2.644,3.38,1.353),'68:13':(1.881,3.33,1.437)}
A={'19:05':'V','19:55':(1.11,9.332,1.334),'20:27':'V','21:25':(3.506,8.786,1.486),'25:42':(3.224,8.924,1.18),'26:21':(3.567,8.965,1.46),'26:41':(3.627,9.118,2.086),'26:51':(3.401,8.858,1.317),'27:24':(3.93,9.045,1.27),'29:33':'V','30:54':(5.287,6.106,1.094)}
B={'19:05':'N','20:06':(12.201,8.879,.912),'20:32':'N','21:45':(13.011,8.333,1.112),'22:41':(13.639,8.405,1.099),'25:47':(12.288,9.018,.71),
   '26:38':(12.14,8.984,.817),'27:18':(12.616,9.131,1.009),'28:15':(13.621,8.366,1.109),'29:42':'N','31:04':(9.253,6.082,1.147)}
def sequence(d):return sorted([(sec(k),v)for k,v in d.items()])
C={'A':sequence({**CUES,**A}),'B':sequence({**CUES,**B})}
def track(p):return 'A' if p in ['P1','P2','P3']else 'B'
@lru_cache(maxsize=50000)
def pivot(k,t):
    return tuple(map(float,marks[k].pos(t)))
def target(v,t):
    if isinstance(v,str) and v in ROLES:
        return (*pivot(v,t),1.368 if v=='V'else 1.341)
    return tuple(map(float,v))
def aim(k,t):
    seq=C[track(k)]
    j=max(0,sum(x<=t for x,_ in seq)-1);ti,q=seq[j]
    a=target(q,t)
    if t-ti>=1.75 or j==0:return a
    b0=target(seq[j-1][1],ti);u=(t-ti)/1.75;u=u*u*(3-2*u)
    return tuple(x*(1-u)+v*u for x,v in zip(b0,a))
def turn(k,t,x,y):
    if k in 'VMLNU':
        if 12.941<x<15.01 and 0<y<4.907:
            if k=='N'and t>3540:return 90
            return -88 if k in 'NL'else -44
        if 8.4<y<10 and 2.46<x<12.943:
            if k=='L'and 2449<t<2486:return 177
            if k=='L'and 2051<t<2149:return 42
            return 1 if k in 'MV'else -3 if k=='L'else 28
        if 5.85<x<10.4 and y<3.16:return -69
        if 5.18<x<10.5 and 5.04<y<8.48:
            return 112 if k=='V'else (152 if t<2000 else -22)
        if y>6 and x<4.68:return 12
        if y>6 and x>10.6:return -13
        if k=='N'and x>10 and y<4.88:return 96
        return 145 if k=='V'else 192
    if sitting(k,t,x,y):return 90 if x>10.32 and y<4.91 else 180
    f=aim(k,t)
    return math.degrees(math.atan2(f[0]-x,-f[1]+y))
def sitting(k,t,x,y):
    q=min(math.dist((x,y),h0)for row in seats.values()for h0 in row)
    return q<.115
def direction(k,t):
    x,y=pivot(k,t)
    d=np.subtract(pivot(k,t+.77),pivot(k,t-.31))
    if np.linalg.norm(d)>.026 and (k[0]!='P'or not sitting(k,t,x,y)):
        return math.degrees(math.atan2(d[0],-d[1]))
    return turn(k,t,x,y)
def build(path=None,team=None):
    global marks
    if team is not None:marks={**audience(),**team};pivot.cache_clear()
    d={};pos={};seatwindows={}
    for k,p in marks.items():
        values=sorted({min(4200,max(0,round(t+delay,3)))for t,*_ in p.log for delay in [-1.05,-.3,0,.75,1.4]})
        if k[0]=='P':
            values=sorted(set(values)|{t+l for t,_ in C[track(k)]for l in (0,1,2)})
            windows=[]
            for (t,*a),(u,*b)in zip(p.log,p.log[1:]):
                if u-t>=5 and math.dist(a,b)<.002 and sitting(k,t,*a):windows.append((t,u))
            seatwindows[k]=windows
        pts=[];last=0
        for t in values:
            y=direction(k,t)
            if pts:y=last+(y-last+180)%360-180
            if len(pts)>=2 and abs(pts[-2][1]-y)<.05 and abs(last-y)<.05:pts.pop()
            pts.append([t,round(y,3)]);last=y
        d[k]=pts
    h={'look':{k:[[t,v]for t,v in q]for k,q in C.items()},'yaw':d,'sitting':seatwindows}
    savej(path if path else D['02']/'走位/视线与朝向.json',h)
    return h
if __name__=='__main__':
    a=build();print({k:len(v)for k,v in a['yaw'].items()},a['sitting']['P2'])
