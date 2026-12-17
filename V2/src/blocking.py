"""Silent movement studies. Times u are seconds within the ten-second take."""
from rigging import *
def incoming(T,u):
    v=el(u,2.26,4.79);rr=at(u,(0,0),(1.33,0),(3.67,1),(6.222,1),(7.992,.12),(8.881,0))
    yaw=-66-44*v+8*el(u,7.1,9.2)
    hand=V((8.375,2.578,.899)).lerp((7.963,3.085,1.483),rr)
    hand.z+=.256*el(u,3.39,5.49)*rr
    d={'head':(23-35*v,3+4*sin(u),-43+64*v),'chest':(6+4*rr,2,-8-9*rr),'upper.L':(7,4,0),'fore.L':(-29,0,13)}
    palm(d,'R',.18+.38*(1-rr))
    writepose('V',T,(8.552-.28*rr,2.743-.017*v,0),yaw,d,{'R':(hand,(0,-.87,-1),(-49-137*rr,10*rr,0))})
def tall(T,u):
    left=el(u,2.447,4.632);step=el(u,5.215,6.268);step2=el(u,6.245,7.33)
    h=el(u,4.28,5.549)
    p=(3.876-.381*left+.074*step,9.542-.108*step-.097*step2,0)
    d={'head':(18-7*h+9*step2,-23+22*h+14*step2,26-33*h+14*step2),'spine':(9+3*sin(u*2.19)-6*step2,4*step2,0),
       'chest':(-1+7*h,-4*left,4*step),'upper.L':(-9-12*step,1,13*step),'fore.L':(-1-8*step2,0,6),
       'upper.R':(-7-12*step2,9+4*step,5),'fore.R':(-12+5*sin(3*u),6,0)}
    palm(d,'L',.53-.39*step2)
    for side,t1,phase in [('.L',step,1),('.R',step2,-1)]:
        kick=sin(t1*pi);beta=(step-step2)*phase
        d['thigh'+side]=(-9.5*beta-15*kick,4*phase*beta,0)
        d['calf'+side]=(26*kick,0,0);d['foot'+side]=(-d['thigh'+side][0]-24*kick,0,0)
    writepose('M',T,p,-36+28*h+9*step,d,sink=.026*(step-step2)+.037*step2)
def ward(T,u):
    v=el(u,3.745,6.032)*(1-el(u,7.66,9.68));lift=el(u,6.191,7.252)*(1-el(u,7.22,8.19))
    reach=at(u,(0,(12.583,9.623,.553)),(3.835,(12.518,9.612,.58)),(4.97,(12.126,9.261,.978)),(6.242,(12.159,9.009,.849)),(6.79,(12.223,9.032,.907)),(7.464,(12.258,9.135,.931)),(8.154,(12.166,9.332,1.046)),(9.245,(12.578,9.598,.572)))
    d={'head':(12,-14,-9),'chest':(5,1,5),'upper.L':(9,4,0),'fore.L':(5,0,0)}
    palm(d,'R',.41-.358*v+.082*lift)
    writepose('L',T,(12.587,9.722,0),-8,d,{'R':(reach,(-.91,.4,.15),(-11-46*v-4*lift,7-18*v,0))},sink=.016*v,lean=1+6*v)
def vent(T,u):
    reach=el(u,2.554,4.669);snap=el(u,5.461,6.113);fall=el(u,5.587,6.321)
    curl=el(u,4.486,4.893)*(1-el(u,6.586,7.049))
    dx=-.277*snap-.43*el(u,6.073,7.324)
    v={'head':(22-14*reach-24*curl,6+19*snap,-34+27*reach+22*snap),
       'chest':(12-16*snap+21*fall,-6-11*fall,3+16*snap),'spine':(14-22*snap+36*fall,0,0),
       'upper.R':(-13-59*curl+17*snap,2+31*curl,0),'fore.R':(-42-16*curl,0,13),'upper.L':(-34-31*curl,-16,-7),'fore.L':(-21-41*curl,0,-13)}
    wp=V((7.412,8.921,.851)).lerp((7.618,8.897,1.294),curl)
    wp.x+=dx;wp.z-=.38*fall
    pivot=V((7.981,8.858,.864)).lerp((8.075,8.815,1.122),curl)
    pivot.x+=dx;pivot.z-=.425*fall
    palm(v,'R',.58*curl)
    writepose('V',T,(7.832+dx,9.166+.125*snap,0),-17-46*snap,v,{'R':(wp,(-1,.27,-.6),(-33-118*curl,0,15)),'L':(pivot,(.35,.19,-.54),(-21-39*curl,11,-24))},sink=.083+.526*fall)
    d={'head':(22-4*reach,-15,-24),'chest':(8,-8,3),'upper.R':(-19,14,0),'fore.R':(-17,0,0)}
    palm(d,'L',.38+.61*curl)
    r=V((7.202,9.494,1.117)).lerp((7.676,8.963,1.424),reach)
    r.x+=dx;r.y+=.156*fall;r.z+=.035*curl-.416*fall
    writepose('L',T,(6.874+dx*.68,9.374+.15*fall,0),47-31*fall,d,{'L':(r,(.23,1,.26),(-17,3,-14))},sink=.125+.226*fall,lean=9)
def shelter(T,u):
    v=el(u,.79,3.213);flinch=el(u,3.73,4.106)*(1-el(u,4.66,5.84));delta=el(u,5.23,8.46)
    d={'head':(13,-14+13*delta,29-63*el(u,2.44,5.779)),'chest':(11+7*flinch,3+4*flinch,3+2*sin(u*2.46))}
    target={}
    for side,sign in [('R',1),('L',-1)]:
        t=el(u,.946+.279*sign,3.015+.222*sign);palm(d,side,.49-.394*t)
        target[side]=((7.675+sign*(.427+.654*t),9.185+.086*t,.704+t*(.761+.193*sign+.078*sin(u*1.3+sign))-.123*flinch),(.24*sign,.41,-1),(-21+.22*t,sign*(4+66*t),0))
    writepose('L',T,(7.679,8.977+.023*v,0),176+4*sin(u*1.326),d,target,sink=.133*(1-v)+.07*flinch+.024*delta)
    retreat=el(u,4.07,5.796);atk=el(u,.01,2.863)
    d={'head':(8+8*atk+6*flinch,-9+6*flinch,-3-19*retreat),'chest':(7+9*atk-19*retreat,-1+8*flinch,-7),
       'upper.R':(-8-13*atk,3,8),'upper.L':(-18-41*atk+23*retreat,-10,12),'fore.L':(-11-14*flinch,-9,0)}
    writepose('M',T,(9.21-.614*atk+.665*retreat,9.468-.171*atk+.109*retreat,0),-30+27*retreat,d)
    creep=el(u,.346,3.348);fade=el(u,4.438,6.73)
    d={'spine':(44+3*sin(2*u),0,-4),'chest':(19-7*flinch,6,8),'head':(-29-22*flinch,4,8),
        'upper.R':(-93,-7,4),'upper.L':(-65-12*flinch,-16,0),'fore.R':(-4-17*flinch,0,0),
        'thigh.L':(-35,0,0),'thigh.R':(-23,0,0),'calf.L':(68,0,0),'calf.R':(59,0,0),'foot.R':(-36,0,0),'foot.L':(-33,0,0)}
    writepose('U',T,(5.822+.817*creep-.735*fade,9.617+.023*fade,0),31+12*fade,d,sink=.105)
def portrait(T,u):
    v=el(u,1.084,5.163);open=el(u,4.523,6.14);drop=el(u,7.67,9.666)
    d={'head':(24-15*v-5*open,-10+3*drop,-19-20*v),'chest':(3+3*v,-1,5*v)}
    rr=at(u,(0,(13.892,3.066,1.01)),(1.20,(13.891,3.113,1.126)),(3.8,(13.856,3.368,1.397)),(5.96,(13.928,3.301,1.646)),(7.44,(13.906,3.288,1.675)),(9.97,(13.854,3.259,1.656)))
    rr=V(rr)+V((.012*sin(u*4.622),.009*cos(u*6.11),.012*sin(u*4.229)))
    palm(d,'R',.984,open)
    d['f1.R']=(48*(1-open)+3,-13*open,1);d['f2.R']=(60*(1-open)+2,15*open,0)
    d['tip1.R']=(62*(1-open)+4,0,0);d['tip2.R']=(62*(1-open)+6,0,0)
    other=at(u,(0,(13.738,2.487,.893)),(1.19,(13.771,2.523,.946)),(3.331,(13.696,2.97,1.399)),(4.641,(13.723,3.002,1.459)),(6.344,(13.709,2.627,1.153)),(9.581,(13.805,2.389,.797)))
    palm(d,'L',.4)
    writepose('L',T,(14.105,2.721,0),-68,d,{'R':(rr,(.71,.89,-.28),(-71-101*v,9-13*open,4)),'L':(other,(0,-1,-.47),(-16-64*v+58*open,29+22*v,0))},sink=.09-.035*v)
    n={'head':(8-10*v+17*drop,-4+10*drop,6-2*v-19*drop),'chest':(2+7*drop,0,-6+8*drop),'upper.L':(-5,-3,0),'fore.L':(-13,0,12)}
    g=el(u,6.817,9.66);wrist=V((13.444,3.46,.837)).lerp((13.808,3.462,1.592),g)
    palm(n,'R',.47-.32*g)
    writepose('N',T,(13.649+.045*drop,3.29,0),-83+6*drop,n,{'R':(wrist,(-.11,.978,-.34),(-14-113*g,13*g,0))})
    writepose('V',T,(14.263,4.012,0),-41,{'head':(12-8*v+16*drop,-7,-6-6*open),'chest':(5+2*sin(u*1.3),-3,0),'upper.R':(-16,8,0),'fore.R':(-52,0,18),'upper.L':(-26,0,0),'fore.L':(-23,0,-6)})
def goodbye(T,u):
    v=el(u,.15,2.456);late=el(u,4.635,6.96);end=el(u,7.45,9.29)
    p={'head':(6+17*late,8,-11+7*late),'chest':(8+2*v,3,0)}
    palm(p,'R',.18-.158*v)
    hand=V((12.819,3.108,1.206)).lerp((12.867,3.015,1.426),v);hand.z-=.37*late+.164*end
    writepose('N',T,(12.541-.059*late,3.451,0),91,p,{'R':(hand,(-.16,-1,-.76),(-125-55*v,-3,-12))},sink=.105*late)
    q={'head':(22,5-14*v,-7-12*late),'chest':(5+6*late,4,11-6*v)}
    palm(q,'L',.13-.073*v)
    w=V((13.479,3.059,1.269)).lerp((13.238,3.154,1.399),v);w.z-=.359*late
    writepose('L',T,(13.815,3.365,0),-87,q,{'L':(w,(0,-.17,-1),(-115-61*v,0,7))},sink=.11+.304*late)
    sit=el(u,1.68,6.336)
    writepose('V',T,(14.308-.22*sit,2.709,0),-100,{'head':(7+14*sit,3,-16),'chest':(15+4*sit,0,-4),'upper.R':(-41,-1,9),'fore.R':(-27,6,21)},sink=.531*sit)
