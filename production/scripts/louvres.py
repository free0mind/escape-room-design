"""G3 · one arm changes the sight line from cuffs to helmet. Isolated rehearsal clock."""
from math import radians,hypot,sin,cos
arm=.054
index=radians(55)
pitch=.192
leaf_height=.189
leaf_width=2.485
depth=.018
# Local frame offsets at 24 Hz. Main take starts at frame 481.
keys=[(0,8),(41,13),(94,85),(138,102),(188,102),(233,8),(240,8)]
def angle(frame):
    for (j,a),(k,b) in zip(keys,keys[1:]):
        if j<=frame<=k:
            u=(frame-j)/(k-j)
            return radians(a+(b-a)*u*u*(3-2*u))
    return radians(keys[0][1] if frame<0 else keys[-1][1])
def sweep():
    # Bounds of the ideal rectangular slat in section, in metres. Hardware apart.
    d=hypot(depth,leaf_height);last=.45+11*pitch
    return dict(slant_max=d,pitch=pitch,adjacent=pitch-d,top=(2.79-.11)-(last+d/2),
                lower=.45-d/2-.3225,cheek=(2.81-2*.1445-leaf_width)/2,
                spindle_vs_tie=min(arm*cos(angle(t)-index) for t in range(241)),
                linkage_swing=max(arm*abs(sin(angle(t)-index)) for t in range(241)))
if __name__=='__main__':print(sweep())
