"""Performance geometry (metres). Single pipeline for displacement and display.
These data describe examples on five local rehearsal clocks, not a live-control surface.
"""
from math import radians,cos,sin,pi,hypot,degrees
import louvres as fins
from motion import profile,val,table,D,dump
# The tooth envelope is illustrative. Only pitch-point positions are verified here.
R=.059
L=.438
gear_offset=-.114
pitch=2*pi*R/24
pin_first=.958+gear_offset
pin_last=.573+gear_offset
rack_stop=(pin_first+pin_last)*.5
rack_offset=rack_stop-(.973+.203)/2
def chain(t):
    q=profile(t)
    # Mirror the G6 numbers explicitly to retain signs on the opposite side.
    a=radians(q[1]);phi=radians(q[3]);offset=.49*sin(a)
    g=q[6]
    mid=.958-.385*g
    near=.973-.77*g
    pin=mid+gear_offset
    rail=near+rack_offset
    angle=(pin-pin_first)/R
    lam=fins.angle(t*24)
    crank=lam-fins.index
    sleeve=val([(0,0),(111./24,0),(143./24,1),(10,1)],t)
    return dict(roll=a,ecc=-phi,s=offset,slip=.49*(1-cos(a)),heave=q[5]*.001,
        sleeve=sleeve,lam=lam,linkY=fins.arm*cos(crank),linkZ=fins.arm*sin(crank),
        phase=g,M=mid,N=near,F=.943,pin=pin,rail=rail,rot=angle)
def review():
    rows=[['局部 s','中片中心 X','前片中心 X','随行齿轮 X','固定齿条左端 X','固定齿条右端 X','前片齿条左端 X','前片齿条右端 X','较小的理想节切点端距','齿轮自转 °','两动齿条内端间距','距景箱外轴线','中片位移','前片位移']]
    fmt=lambda x:round(x*1e3,3)
    extremes=[]
    for i in range(241):
        t=i/24
        st=chain(t)
        xr=st['rail'];px=st['pin'];ph=st['rot']
        edge=L/2-max(abs(px-xr),abs(px-rack_stop))
        gap=2*(xr-L/2)
        bound=1.270-(xr+L/2)
        assert edge>.02649 and gap>.089 and bound>.01449,(t,edge,gap,bound)
        assert abs(px-ph*R-pin_first)<1e-8
        assert abs(px+ph*R-(st['N']-.973)-pin_first)<1e-8
        assert abs(st['s']+.020*sin(st['ecc']))<1e-6
        assert abs((st['M']-.958)*2-(st['N']-.973))<1e-7
        assert fins.arm*cos(st['lam']-fins.index)>.036
        rows.append([round(t,4),*map(fmt,(st['M'],st['N'],px,rack_stop-L/2,rack_stop+L/2,xr-L/2,xr+L/2,edge)),round(degrees(ph),3),*map(fmt,(gap,bound,.958-st['M'],.973-st['N']))])
        extremes.append([edge,gap,bound])
    table(D/'北闸节切点复核.csv',rows)
    evidence=dict(gear_pitch_radius_mm=fmt(R),pin_offset_mm=fmt(gear_offset),rack_length_mm=fmt(L),
      stationary_centre_mm=fmt(rack_stop),moving_offset_mm=fmt(rack_offset),
      pin_start_end_mm=list(map(fmt,(pin_first,pin_last))),
      min_distance_to_end_mm=fmt(min(v[0] for v in extremes)),min_between_racks_mm=fmt(min(v[1] for v in extremes)),
      min_to_outer_reference_mm=fmt(min(v[2] for v in extremes)),
      scope='仅两齿条节线与切点的理想几何关系。端距不是合格啮合长度或净空。未核定齿形、齿宽、接触比、端部齿数、承载、惯量、制动、装配和加厚窗楣尺寸。')
    dump(D/'北闸传动几何.json',evidence);return evidence
if __name__=='__main__':print(review())
