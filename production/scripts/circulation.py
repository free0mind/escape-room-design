"""Whole route, including station approaches, boarding, cross-over, dispersal.
Continuous checks on linear trajectories, not an evacuation or pedestrian-flow model.
"""
import sys,math,json
from itertools import combinations
from collections import defaultdict
from math import dist,hypot
from shapely.geometry import box,LineString,Point
from shapely.ops import unary_union,nearest_points
import numpy as np
from plan import DEPT,BASE,BUILD,rooms,props,walls,doors,windows
from score import sec,mm,table,dump,rows
from verify_space import marks,marks5,objects,static_walls
from lane import cast,crossing,interp
import north
D=DEPT['03']
stages=['入站','南井入席','南井离席','分线','病房','合流','回升','离席与换线','向北闸','接人','出站']
edges=[0,480,1030,1270,1420,1970,2130,2700,3070,3560,3990,4200]
selections={4:[1,4,5,7],5:[1,3,4,5,7],6:[1,2,3,4,5,7],7:[1,2,3,4,5,6,7]}
pos={k:{int(i[1:]):(x,y) for i,x,y,_ in v if i[0]=='U'} for k,v in {**marks,'R5bis':marks5}.items()}
def stage(t):
    return stages[next(i for i,end in enumerate(edges[1:]) if t<end+.0000001)]
def T(value):return sec(value) if isinstance(value,str) else value
def label(t):return mm(t)+('' if abs(t-int(t))<1e-4 else ('%.2f'%(t%1))[1:])
def assemble(n):
    people=defaultdict(list)
    # B1 occupies fixed seat 7. Pre-assigned positions do not imply a task or identity.
    A=['A'+str(i+1) for i in range(n//2)]
    B=['B'+str(i+1) for i in range(n-n//2)]
    kids=B+A
    selected=selections[n]
    entry=[u for u in [4,3,2,1,7,6,5] if u in selected]
    seats=selected[::-1]
    ain=[1,2,3] if len(A)==3 else [1,3]
    bin=[1,2,3,4] if len(B)==4 else [1,3,4] if len(B)==3 else [1,4]
    front=sorted([i for i in selected if i<5],reverse=True)
    rear=sorted([i for i in selected if i>4],reverse=True)
    r3b={2:[7,4],3:[7,6,4],4:[7,6,5,4]}[len(B)]
    mapping={name:dict(R1=v,T=s,R3=p,R4=q,R5bis=u,R6=u) for name,v,s,p,q,u in zip(kids,entry,seats,r3b+ain[::-1],bin+[None]*len(A),front+rear,strict=True)}
    assert len(mapping)==n
    def push(k,t,x,y):
        t=T(t);seq=people[k]
        if seq and abs(seq[-1][0]-t)<.0001 and dist(seq[-1][1:],(x,y))<.0001:return
        if seq:assert seq[-1][0]<t,(k,seq[-1],[t,x,y])
        seq.append([round(t,4),round(x,4),round(y,4)])
    def put(k,*pts):
        for t,x,y in pts:push(k,t,x,y)
    def freeze(k,t):push(k,t,*people[k][-1][1:])
    def follow(k,start,v,pts):
        t=T(start)
        for i,p in enumerate(pts):
            if i:t+=dist(pts[i-1],p)/v
            push(k,t,*p)
        return t
    def go(k,start,v,*pts):return follow(k,start,v,[people[k][-1][1:],*pts])
    # R1. Use two columns, staying out of the S1 side of the gallery.
    put('P',(0,1.02,.08),(7,1.028,3.38),(11,2.50,3.53),(17,4.29,3.075),
        ('0120',4.33,2.842),('0200',4.26,3.32),('0230',4.292,3.61),('0244',3.39,3.614),('0250',2.723,3.592),('0315',2.52,3.61),('0331',2.524,3.615),('0352',2.525,3.201),('0357',2.04,2.855),('0400',1.50,2.87),('0535',1.50,2.87),('0557',1.147,3.45),('0608',1.194,3.535),('0613',1.34,3.13),('0716',1.42,3.21),
        ('0727',3.27,3.145),('0745',4.265,3.083),('0800',4.80,2.65))
    put('F',(0,1.560,.452),('0040',1.560,.452),(43,1.062,.989),(49,1.064,2.965),
        (55,2.643,2.983),(61,3.137,3.03),('0114',3.50,3.05),('0122',3.56,2.993),('0225',3.63,2.99),
        ('0237',4.09,3.034),('0240',4.37,2.96),('0249',4.507,2.662),('0250',4.8,2.65),('0253',5.591,2.65),('0257',5.822,3.41),('0510',6.16,3.315),
        ('0710',5.79,3.346),('0737',5.827,3.128),('0756',5.838,3.279),('0800',5.837,3.387))
    put('V',(16,1.02,.08),(24,1.035,3.39),(27,1.73,3.51),(44,1.778,3.538),
        (52,2.22,3.541),(64,2.591,3.519),('0110',2.864,3.248),('0120',2.703,3.118),
        ('0210',2.35,3.046),('0244',3.434,3.025),('0252',4.14,3.007),('0305',4.30,2.945),
        ('0326',2.549,3.016),('0337',1.112,2.824),('0347',1.113,2.779),('0353',1.116,3.49),('0404',1.117,3.554))
    vtrack=next(r['p'] for r in cast if r['actor']=='V')
    put('V',*vtrack)
    go('V','0712',.26,(14.06,7.942),(13.30,8.082),(11.321,8.092),(11.03,8.23))
    go('V','1937',.265,(13.65,8.237),(14.463,8.674),(14.468,9.263))
    go('V','2008',.267,(14.451,8.673),(13.708,8.273),(11.052,8.243))
    for j,k in enumerate(kids):
        u=mapping[k]['R1'];x,y=pos['R1'][u]
        follow(k,2+j*1.864,.431,[(1.02,.08),(1.04,y),(x,y)])
        depart=484+j*3.6+(9 if u>4 else 0)
        freeze(k,depart)
        # Join the common door line in order, led by the nearest eastern marker.
        x2=pos['R2'][seats[j]][0]
        go(k,depart+.06,.363,(x,2.574),(4.8,2.65),(5.708 if seats[j]==1 else x2,2.65))
        if seats[j]==1:go(k,535,.362,(x2,2.47),(x2,2.015))
        else:go(k,people[k][-1][0]+.02,.362,(x2,2.015))
        go(k,555+2.358*j,.305,pos['R2'][seats[j]])
    put('P',('0804',5.673,2.674),('0812',7.727,3.39),('0819',8.546,3.32),('0835',8.447,3.31),('0841',8.553,3.254),('0854',8.128,2.848),('0900',8.045,2.826),
        ('0915',8.532,3.195),('0936',5.67,3.20),('1310',5.67,3.20),('1430',5.477,3.047),('1500',5.67,3.2),('1521',5.67,3.2),('1532',8.27,3.053),('1557',8.232,3.081),('1624',9.556,2.889),('1652',9.554,2.839))
    put('F',('0848',5.836,3.417),('0854',6.818,3.532),('0900',8.28,3.57),('0908',9.152,3.458),
        ('0925',9.458,3.184),('1050',9.15,3.09),('1510',9.15,3.09),('1533',8.994,3.054),('1600',9.15,3.52))
    # Hand off H3 near the eastern end. No one crosses the seat row while moving.
    put('P',('1700',8.217,3.052),('1710',8.421,3.095),('1729',9.55,2.984),
        ('1736',9.607,2.98),('1745',9.677,2.96),('1755',9.739,2.928),('1800',10.2,2.65),('1802',10.882,2.611),('1803',11.102,2.337),
        ('1806',11.306,1.405),('1810',11.83,1.421),('1840',11.79,1.412),('1900',11.801,1.403))
    put('F',('1710',9.477,3.524),('1719',9.693,3.57),('1746',9.73,3.52),
        ('1805',9.633,3.411),('1825',9.597,3.31),('1832',10.20,2.65),('1835',10.894,2.679),('1838',11.156,3.218),
        ('1841',11.55,3.419),('1853',13.8,3.17),('1920',13.8,3.17))
    for j,k in enumerate(kids):
        sit=seats[j]
        x,y=pos['R2'][sit]
        go(k,1030+3.4*j,.305,(x,2.107))
        wait=9.42-.654*j
        go(k,1050+2.4*j,.277,(x,2.448),(wait,2.49))
        x3,y3=pos['R3'][mapping[k]['R3']]
        sequence=[(10.2,2.65)]
        if k in B:sequence.extend([(11.072,2.435),(11.167,1.95)])
        sequence.append((x3,y3))
        go(k,1082+1.795*j,.347,*sequence)
    # Actors can pass the front arc only on the south side of the desk, before splitting.
    put('P',('1930',11.92,1.405),('2020',11.89,1.416),('2100',11.728,1.416),
        ('2140',11.69,1.398),('2220',11.617,1.424),('2300',11.62,1.388),('2317',11.66,1.481),
        ('2340',11.74,1.448),('2357',11.148,1.512),('2420',11.136,1.496),('2443',11.025,2.525),('2456',10.92,3.13),
        ('2620',10.92,3.13),('2650',10.924,3.14),('2656',11.421,3.197),('2708',10.927,3.132),
        ('2717',11.034,2.40),('2727',11.169,1.493),('2741',12.21,1.536),('2810',13.39,1.479),
        ('2906',13.437,1.52),('2926',12.208,1.491),('3010',12.162,1.545),('3130',12.235,1.501),('3225',12.26,1.481),
        ('3250',13.463,1.764),('3312',14.016,2.717),('3325',14.016,2.717))
    put('F',('1940',13.88,3.284),('2020',13.882,3.286),('2100',13.876,3.155),
        ('2200',13.965,3.315),('2250',14.06,2.718),('2255',14.06,2.718))
    for side,keys,leader in [('B',B,'F'),('A',A,'P')]:
        trans=crossing(n,side)
        for q in trans:
            k=q['actor'];path=q['p']
            if k=='尾':k='尾'+side
            if k in keys:
                i=keys.index(k);xx,yy=people[k][-1][1:]
                rate=.32
                target=T('2300' if side=='B' else '3330')+2.5*(i+1)
                # Paths approach the common entry with the same inter-person spacing.
                pts=[(14.06,yy),(14.06,4.2)]
                d=(14.06-xx)+(4.2-yy)
                go(k,target-d/rate,rate,*pts)
            put(k,*path)
            if side=='B':
                if k=='F':
                    go(k,path[-1][0],.346,(14.06,8.326),(11.71,8.297))
                elif k in B:
                    x,y={1:(11.159,7.050),2:(11.814,7.050),3:(11.195,7.663),4:(11.837,7.688)}[mapping[k]['R4']]
                    go(k,path[-1][0],.321,(14.06,7.72),(x,7.72),(x,y))
                else:go(k,path[-1][0],.31,(14.06,7.25),(14.335,7.706))
            else:
                if k=='P':go(k,path[-1][0],.35,(5.64,6.316),(5.193,6.61))
                elif k in A:
                    x=pos['R5'][mapping[k]['T']][0]
                    go(k,path[-1][0],.318,(5.778,6.531),(5.755,7.165),(x,7.527),(x,7.925))
                else:go(k,path[-1][0],.355,(5.777,6.414),(5.805,6.975))

    # R4. Move the loose H8 to the cart. The sisters' basin remains in position.
    put('F',('2340',11.719,8.316),('2346',11.659,8.279),('2426',11.91,8.274),('2430',13.299,8.291),
        ('2432',13.61,8.661),('2446',13.72,8.654),('2451',13.40,8.345),('2457',12.04,8.29),('2500',11.74,8.26),
        ('2550',11.701,8.27),('2616',11.809,8.281),('2639',11.842,8.273),('2650',11.72,8.25),
        ('2657',12.413,8.24),('2701',12.444,7.395),('2715',12.455,7.399),('2723',13.82,8.318),('2730',13.83,8.36),('2737',13.806,8.30),('2744',13.806,8.13),
        ('2758',13.773,7.824),('2803',12.438,7.726),('2810',12.417,6.95),('2828',12.368,6.805),
        ('2850',12.406,6.974),('3014',12.406,6.974),('3020',11.832,6.852),('3026',12.319,6.839),
        ('3041',12.414,6.906),('3050',12.387,6.911),('3140',12.395,6.892),('3230',12.392,6.862),
        ('3250',12.406,6.974),('3314',12.406,6.974),('3322',11.035,6.819),('3330',10.716,7.271),
        ('3339',10.785,7.224),('3350',10.751,7.298),('3425',10.793,7.193))
    put('V',('2340',11.014,8.228),('2346',11.004,8.226),('2408',11.061,8.227),('2431',11.204,8.26),
        ('2439',11.649,8.306),('2451',11.26,8.295),('2500',11.05,8.197),('2630',11.04,8.16),
        ('2639',11.232,8.245),('2656',11.162,8.252),('2701',11.73,8.244),('2706',12.127,8.266),
        ('2714',13.813,8.346),('2718',14.467,8.627),('2724',14.491,9.322),('2730',14.492,9.266),('2733',14.462,8.434),('2744',14.424,8.167),
        ('2756',14.432,8.345),('2802',13.313,8.326),('2814',10.687,8.28),('2821',10.581,7.235),('2837',10.815,7.237),
        ('2850',10.81,7.24),('3010',10.81,7.24),('3019',11.134,6.863),('3026',11.69,6.814),
        ('3050',11.764,6.888),('3140',11.723,6.898),('3214',11.739,6.902),('3229',10.806,6.99),('3235',10.745,8.219),
        ('3306',11.053,8.272),('3348',11.028,8.202),('3425',11.025,8.224))
    for k in B:
        u=mapping[k]['R4']
        go(k,'2822' if u>2 else '2826',.106,pos['R4'][u])
    # A approaches only the western seats. B enters after a positive release, led by F.
    put('P',('3430',5.193,6.634),('3435',5.217,6.779),('3438',5.222,6.933),('3445',5.222,6.933),('3454',6.093,6.671),('3520',6.10,6.63))
    put('F',('3443',10.651,7.359),('3445',10.20,7.39),('3447',9.247,7.372),('3449',9.21,6.545),('3458',9.286,6.638),('3514',9.28,6.624))
    for i,k in enumerate(B):
        x=pos['R5'][mapping[k]['T']][0]
        go(k,2084+2.593*i,.365,(10.79,7.41),(10.2,7.39),(9.047,7.285),(x,7.295),(x,7.925))
    go('V','3459',.349,(10.735,7.83),(10.2,7.39),(9.111,7.211),(5.27,7.277))
    for j,k in enumerate(kids):
        go(k,2130+j*2.22,.316,pos['R5'][mapping[k]['T']])
    # R5. Loose clothes and the radio travel with the cast throughout.
    put('V',('3530',5.27,7.31),('3540',5.23,7.291),('3600',7.754,7.445),('3610',8.08,7.18),
        ('3629',8.062,7.12),('3650',8.164,7.14),('3736',8.207,6.943),('3750',8.255,7.124),
        ('3810',7.891,6.928),('3835',7.691,7.10),('3905',7.096,6.843),('3910',6.872,7.042),('3920',5.219,7.491),
        ('4000',5.251,7.307),('4030',5.27,7.32),('4100',5.27,7.32),('4420',5.27,7.32),('4500',5.27,7.32))
    put('F',('3530',9.56,6.66),('3544',9.059,6.832),('3610',8.704,7.018),('3700',8.838,7.051),('3736',8.855,6.886),
        ('3800',9.046,7.017),('3913',9.446,6.898),('3930',9.492,6.857),('4010',9.56,6.66),('4030',9.56,6.66),('4500',9.56,6.66))
    put('P',('3530',6.10,6.63),('3600',5.94,6.635),('3820',6.02,6.737),('3837',6.02,7.941),
        ('3850',8.553,7.86),('3858',7.817,7.632),('3905',7.564,7.37),('3914',6.985,7.95),
        ('3920',5.751,7.937),('3926',6.11,7.282),('3930',6.09,6.698),('4030',6.10,6.63),
        ('4100',6.10,6.63),('4400',6.15,6.635),('4500',6.10,6.63))
    put('V',('4507',5.43,7.48),('4513',7.222,7.321),('4515',7.365,7.326),('4519',8.34,7.48),('4529',9.23,6.98),('4540',9.23,6.98),
        ('4910',9.23,6.98),('4952',9.042,6.726),('5013',9.142,6.744),('5025',7.765,6.731),
        ('5041',7.384,6.752),('5100',9.242,6.727),('5110',9.23,6.98))
    put('P',('4506',5.239,6.548),('4518',5.642,6.693),('4528',5.676,6.693),
        ('4540',5.374,6.57),('4552',5.21,6.934),('4600',5.21,6.934),('4608',5.635,6.473))
    put('P',*next(r['p'] for r in cast if r['actor']=='P'))
    put('F',('4504',9.534,6.661),('4513',7.391,6.679),('4515',7.312,6.667),('4519',6.328,6.678),('4521',6.303,6.695),('4530',6.686,6.817),
        ('4540',6.73,6.88),('4910',6.73,6.88),('5013',6.706,6.847),('5041',6.733,6.78),
        ('5058',6.45,6.792),('5110',6.236,6.86),('5112',5.878,7.242))
    for j,k in enumerate(kids):
        x=pos['R5'][mapping[k]['T']][0];u=mapping[k]['R5bis']
        go(k,2740+3.41*j,.341,(x,8.021),pos['R5bis'][u])
    # Walk D56. The two lines close like a zip, rather than trying to turn together.
    put('F',('5115',4.8,7.39),('5118',3.92,6.84),('5200',3.92,6.84),('5220',4.19,6.903),
        ('5240',4.17,6.81),('5309',3.92,6.84),('5610',3.92,6.84),('5640',3.746,6.874),
        ('5710',3.261,6.927),('5729',3.313,6.927),('5740',3.535,6.898),('5819',3.563,6.916),('5838',1.433,6.952),('5850',1.36,6.944))
    for j,k in enumerate(sorted(kids,key=lambda name:mapping[name]['R6'])):
        u=mapping[k]['R6'];x,y=pos['R6'][u]
        path=[(6.252,7.441),(4.8,7.39)]
        if u>4:path.insert(0,(6.80,8.052));path.append((4.224,8.011))
        to_door=[people[k][-1][1:],*path[:path.index((4.8,7.39))+1]]
        d=sum(map(dist,to_door,to_door[1:]))
        go(k,3081+j*3.65-d/.379,.379,*path,(x,y))
    go('V','5134',.37,(8.73,6.723),(6.128,6.805),(5.597,7.297),(5.243,7.331),(4.8,7.39),(4.167,8.174),(3.767,8.491),(3.742,8.658))
    put('V',('5200',3.612,8.604),('5220',3.668,8.602),('5240',3.473,8.659),('5300',3.44,8.647),
        ('5310',1.156,8.618),('5316',1.14,6.944),('5326',3.232,6.928),('5331',3.253,6.923),('5351',1.36,6.949),('5354',1.14,7.01),('5634',1.14,7.01),('5639',1.312,6.927),('5653',2.471,6.951),('5715',2.614,6.935),('5729',2.653,6.933),
        ('5752',1.791,6.94),('5808',1.152,7.023),('5820',1.207,8.632),('5834',3.688,8.641),('5847',3.717,8.644))
    for k in kids+['F','V']:
        key='U'+str(mapping[k]['R6']) if k in kids else k
        put(k,*north.tr[key])
    # Keep the west door clear of the soft costume. Hand off the count to FOH outside the footprint.
    put('V',('6645',1.207,8.622),('6650',.67,8.49),('6720',.679,8.514),('6806',.833,8.422),
        ('6836',.743,8.549),('6840',.654,8.553),('6843',.08,8.52),('6847',-.655,8.523))
    put('F',('6641',1.098,7.048),('6650',.85,7.878),('6710',.639,7.856),('6806',.755,7.846),
        ('6822',.681,7.862),('6840',.634,7.878),('6912',.551,7.902),('6916',.15,8.454),('6919',-.65,8.519))
    final=[(1.624,7.752),(2.417,7.727),(3.056,7.593),(3.68,7.528),(1.510,8.41),(2.228,8.429),(3.15,8.315)]
    exitorder=[u for u in [5,6,7,1,2,3,4] if u in selected]
    for k in kids:
        u=mapping[k]['R6']
        put(k,('6646',*north.players[u-1]),('6705',*final[u-1]))
        j=exitorder.index(u)
        go(k,4126+j*3.233-dist(final[u-1],(1.066,8.508))/.368,.368,(1.066,8.508),(.08,8.52),(-.65,8.523))
    return people,mapping

def combined(n):
    people,mapping=assemble(n)
    tracks={k:dict(actor=k,role=k,p=pts,r=.24 if k in 'PFV' else .23) for k,pts in people.items()}
    for i,c in enumerate(cast):
        if c['actor'] in 'LM':
            tracks['K%02d'%(i+1)]={k:c[k] for k in ('actor','role','p','r')}
    return tracks,mapping
geom=dict(objects,G5A=box(6.285,5.966,6.515,6.248),H10=box(1.86,6.345,2.739,6.621),P27=box(.175,6.215,.645,7.545),G6=box(1.76,5.88,4.30,6.292))
geom['墙窗']=unary_union(static_walls)
def inspect(n):
    import shapely as sh
    tracks,mapping=combined(n)
    a=sorted(set(t for r in tracks.values() for t,x,y in r['p'])|set(edges))
    a=np.array(a)
    branches=np.searchsorted(edges,a[:-1],side='right')-1
    def coords(p):
        t,x,y=np.array(p).T
        return np.array([np.interp(a,t,col,left=np.nan,right=np.nan) for col in (x,y)]).T
    points={k:coords(r['p']) for k,r in tracks.items()}
    lmt=len(stages)
    results=[]
    for j,k in combinations(points,2):
        q=points[j]-points[k]
        active=~np.isnan(q[1:,0]+q[:-1,0])
        if not active.any():continue
        delta=q[:-1];v=np.diff(q,axis=0);d=np.einsum('ij,ij->i',v,v)
        t=np.clip(-np.einsum('ij,ij->i',delta,v)/np.maximum(1e-13,d),0,1)
        dis=np.linalg.norm(delta+v*t[:,None],axis=1)-tracks[j]['r']-tracks[k]['r']
        for ix in np.unique(branches[active]):
            b=np.argmin(np.where(active&(branches==ix),dis,1000))
            results.append((int(ix),j,k,dis[b],a[b]+t[b]*(a[b+1]-a[b]),'对位'))
    for k,r in tracks.items():
        pts=np.array(r['p']);dt=pts[1:,0]-pts[:-1,0];speed=np.linalg.norm(pts[1:,1:]-pts[:-1,1:],axis=1)/dt
        xy=pts[:,1:]
        lines=sh.linestrings(np.stack([xy[:-1],xy[1:]],axis=1))
        hit=np.array([sh.distance(lines,s) for s in geom.values()])-r['r']
        names=list(geom)
        if k in mapping:
            u=mapping[k]['T'];bank='A' if u<4 else 'B' if u<7 else 'F'
            for wing,seat in [('R2','T1'+bank),('R5','T2'+bank)]:
                x,y=pos[wing][u]
                own=np.abs(xy[:,0]-x)<.01
                own&=np.abs(xy[:,1]-y)<1.22
                hit[names.index(seat),own[:-1]&own[1:]]=1000
        si=np.searchsorted(edges,pts[:-1,0]+.00001,side='right')-1
        for ix in np.unique(si):
            w=si==ix
            for h,ob in enumerate(names):
                d=np.argmin(np.where(w,hit[h],1000))
                if hit[h,d]>.55:continue
                l=lines[d]
                p=nearest_points(l,geom[ob])[0]
                t=pts[d,0]+(dt[d]*l.project(p,normalized=True) if l.length else 0)
                results.append((int(ix),k,ob,hit[h,d],t,'定景'))
            d=np.argmax(np.where(w,speed,-1))
            results.append((int(ix),k,'',speed[d],pts[d,0],'速度'))
    return results
def brief():
    for n in ([int(w) for w in sys.argv[1:] if w.isdigit()] or [7]):
        a=inspect(n)
        for ix,l,r,d,t,typ in sorted(a,key=lambda row:(row[0],row[4])):
            if (typ=='速度' and d>.551) or (typ!='速度' and d<.03):
                print(n,'%02d'%ix,label(t),l,r,typ,'%+d'%round(d*1000))


events=[
('0000','入站','P 先过门，F 在入口旁收肩。学生一列入，两排停。V 从末尾带入旧衣。'),
('0240','钥匙','F 开 D12 时 P 向窗边错开。钥匙一直由 F 保管。'),
('0409','留衣','V 在 S1 边挂 H3。教授进入窗后，再也不回抢外衣。'),
('0608','空袖','P 拿走门边的 H3。窗里收的是 H7。'),
('0800','前往南井','靠门一端先走。前排最后一人走清转角，才收起第二排。'),
('0849','收内门','1 号位先往前让一步，等 D12 收妥再回到座前。'),
('0915','依次入座','先东后西。7 是单独静止席。入场前约定是否运动，可锁定整组三联席。'),
('1533','递棉衣','T1 已停稳，P 从西端走到 F 一臂之内，把 H3 交给她。'),
('1710','起立','独立确认空挡和各组停稳。起身后先到座前，等过道亮起再走。'),
('1800','交接门口','P 先过 D23 靠近 P15，避开学生活动带。F 在末人过线后再过门。'),
('2250','跨廊前','开 S3。F 举袖示意，等 K 实际清空、两端报到再带 B 穿行。'),
('2300','B 组过廊','F 直过 S4。B 的跟尾最后过门，P 仍在调度台旁。'),
('2346','敷伤','F 在床侧用 H3 压住 V 前臂。后排把床侧让出来。'),
('2616','腕带','F 找出妹妹的 H4，收回旧衣。A 正在看 V3 的窄盔。'),
('2737','弹柄','V 把从录像台拿下的 H8 交给 F，F 带到车外侧。'),
('2822','换朝向','留出车边位置，后排先转向玻璃。两排错开。'),
('2935','一次雷','两边同时听到。A 只听声，B 看到手。'),
('3140','两端送电','A 侧 P 做 H13 动作。F 压 H8，V 稳住外壳。均为空载道具。'),
('3330','A 组过廊','P 带 A 沿 K 向西。F 在病房等第二次车灯，D45 内先数人。'),
('3415','西端接人','S5 东轴向舱内开。P 出门后立即向西站，给后队留出通过的位置。'),
('3438','合流','A 在西段，留东端给 B。确认 S5 队尾过门且交汇区已清，F 才开 D45。'),
('3454','到座前','先到的人靠近座前候位。后到的人沿空出的过道继续向西。V 最后穿过。'),
('3530','座位不变','先复点，再坐。需要静止的座组保持静置，任何人可申请取消运动。'),
('3905','手持台','P 巡席，沿中段把手持 H1 递给 V。自己保留衣领话路。'),
('4314','错位','L 和 M1 先后起势，不贴身。两人都留在隔景线外。'),
('4514','交电台','V 沿座前向东，F 沿窗向西。两人在中线停一拍，V 把 H1 递给 F。'),
('4521','交灯','P 把 H5 交 F，K 另有一只备用。H3 仍在 F 手上。'),
('4540','空车','先 7，再从东向西逐组离座。前一排向窗，后一排填入空隙。'),
('4611','换线','P 核实人已离开动态区，再进 S5。下次再见他是在玻璃后。'),
('4914','撤人','P 自己向西撤，H6 替帽与 H9 接手。M2 等他让开，向东撤。'),
('5110','靠北闸','先靠窗一排，后靠椅一排。过 D56 后再散开，V 跟末人到位。'),
('5327','挡手','F 隔着衣料压下 V 试闸的手。他先朝西让开。'),
('5720','收手','V 刚向莉达伸手，F 握住父亲的袖口，慢慢向下带。'),
('5920','让西边','队形向东微调。西侧能通行了，F 才能走向台边捧盆。'),
('6209','引开','F 放开 H3，V 拿到东端抖开，向远处借声。'),
('6258','给后排','F 双肘下沉，盆沿掠过胸前。不停下来等人看见。'),
('6353','递盆','F 与 V 站定隔盆递两侧。V 转向北，盆底朝台面方向退出。'),
('6357','取衣','盆已离开两人中线，F 取回 V 右臂搭着的 H3。V 从西面绕回桌边。'),
('6440','近手','L 已由 W0 撤离。F 接 H10 空袖。G6 保持开位，直至现场另行确认。'),
('6630','转向西门','先让 V 绕过后排到 E6。随后两行前移，F 退向门内南侧。'),
('6840','接应','V 先行。西门观众先走靠门的一排。F 守住南侧，在队尾交接后离开。'),
('6920','全员在外','图外接应区复点。整个主题以原速演出时，最后 40 秒在接应区。')]
exchanges=[
('1533','P','F','H3 棉衣'),('2346','F','V','H3 敷伤'),('2616','V','F','H3 取回'),
('2737','V','F','H8 弹柄'),('3140','F','V','H8 扶稳'),('3736','F','V','H4 拦取，未交出'),
('3905','P','V','H1 手持台'),('4514','V','F','H1 手持台'),('4521','P','F','H5 带场灯'),
('5327','F','V','按下试闸的手'),('5720','F','V','扶住袖口'),('6209','F','V','H3 引开'),
('6353','F','V','P26 只递盆'),('6357','V','F','H3 取回衣角'),('6806','V','F','H3 递回衣角')]
def publish():
    from lane import windows_k
    import portals
    portals.publish()
    ps=[['人数','图例','身份','造型','相对秒','全场钟','X mm','Y mm','设定半径 mm','阶段']]
    ss=[['人数','调度符','R1','南井座','R3','R4','北井座','R5 离席','R6','说明']]
    audit=[['人数','阶段','项目','分项','对照','最近点或段首','相对秒','示意余距 mm','段速 m/s','限定']]
    distances=[['人数','图例','角色','造型','首点','末点','图内路径 m','移动段峰值 m/s','限定']]
    hand=[['时点','全场秒','动作','发起','接近','中心距 mm','仅供排练']]
    runs={}
    for n in selections:
        tracks,mapping=combined(n)
        rows1=inspect(n)
        runs[n]=dict(tracks=tracks,mapping=mapping)
        for ix,name in enumerate(stages):
            for metric in ['定景','对位','速度']:
                data=[line for line in rows1 if line[0]==ix and line[-1]==metric]
                if not data:continue
                speed=metric=='速度'
                _,a,b,d,t,_=(max if speed else min)(data,key=lambda l:l[3])
                assert (d<=.51 if speed else d>=.05),(n,name,metric,a,b,t,d)
                audit.append([n,name,metric,a,b,label(t),round(t,3),'' if speed else int(d*1000),round(d,3) if speed else '','本阶段分项极值，包含房内与 K；按点列平移，未计体型差、门扇、摆幅和随身物'])
        for k,v in mapping.items():
            def u(key):return 'U'+str(v[key]) if v[key] else '不进'
            ss.append([n,k,u('R1'),v['T'],u('R3'),u('R4'),v['T'],u('R5bis'),u('R6'),'A 留调度，B 先行。7 为固定席。两次座号一致，保留同组照顾，必要时整组静置'])
        for k,r in tracks.items():
            p=r['p'];length=0.;speed=0.
            for t,x,y in p:
                ps.append([n,k,r['actor'],r['role'],t,label(t),round(x*1000),round(y*1000),round(r['r']*1000),stage(t)])
            for (a,x,y),(b,u,v) in zip(p,p[1:]):
                l=hypot(u-x,v-y);length+=l;speed=max(speed,l/(b-a))
            distances.append([n,k,r['actor'],r['role'],label(p[0][0]),label(p[-1][0]),round(length,2),round(speed,3),'段均速，无定员意义；场外候场、通往更衣区及姿态动作不计'])
        for at,a,b,what in exchanges:
            ds=dist(*[interp(sec(at),tracks[k]['p']) for k in (a,b)])
            if at=='6353':
                # Only this handoff spans the full diameter of a 472 mm bowl.
                assert 1.070<ds<1.092 and (ds-.472)/2<.312,(at,ds)
            else:assert ds<.91,(at,ds)
            if n==7:hand.append([mm(sec(at)),sec(at),what,a,b,round(ds*1000),'各人数相同。只量躯干圆心，手长、身高、手持重量需实排'])
        for _,p in mapping.items():
            assert 0<p['T']<=7 and p['R6'] in selections[n]
        print(n,'people /',len(rows1),'checks /',len(tracks),'paths /',len(ps)-1,'points so far')
    table(D/'全程排位.csv',ss);table(D/'人员坐标.csv',ps);table(D/'转场抽查.csv',audit);table(D/'排演步程.csv',distances)
    table(DEPT['01']/'近身与递物.csv',hand)
    cfg=dict(rooms=rooms,doors=doors,walls=walls,windows=windows,leaves=portals.as_dict(),
        geom={k:list(v.bounds) for k,v in geom.items() if k!='墙窗'},runs=runs,edges=edges,stages=stages,
        shots=[[sec(t),a,b]for t,a,b in events],passes=[[sec(t),a,b,c] for t,a,b,c in exchanges],
        cues=[[r['from_s'],r['to_s'],r['id'],r['track'],r['beat'],r['player']] for r in rows],
        shift=[[sec(a),sec(b),o,l] for a,b,o,l,c in windows_k],
        note='西南角原点，单位米。末位与外接圆仅为开灯走戏假设。不得由本图确定现场人员容量、实际速度、疏散距离或运动许可。')
    from reach import check
    cfg['touches']=check(cfg)
    from basin import trace
    cfg['basin']=trace(cfg)
    dump(D/'走位点列.json',cfg)
    src=BASE/'production/design/circulation.html'
    if src.exists():(D/'全程人员调度.html').write_text(src.read_text().replace('__DATA__',json.dumps(cfg,ensure_ascii=False,separators=(',',':'))))
if __name__=='__main__':
    if 'publish' in sys.argv:publish()
    else:brief()
