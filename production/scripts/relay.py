"""Final ten seconds are an explicit ellipsis. Two separately blocked shots.
The two sides of the relay are never simultaneously shown. Executed inside blend.py.
"""
def relay():
    # F lifts the lightweight enamel bowl and listens. Place its wrists on opposite sides.
    h=1681
    yaw=radians(-51)
    F0=(4.21,6.989)
    def world(x,y,z):return (F0[0]+x*cos(yaw)-y*sin(yaw),F0[1]+x*sin(yaw)+y*cos(yaw),z)
    def bowl(t):
        q=curve(t,[(0,0),(19,.16),(50,.94),(85,1),(100,.94),(107,.63),(128,.06)])
        return -.421+.049*q,.967+.276*q
    action('F',8,'spine',[(0,6,0,0),(28,9,1,2),(71,16,6,1),(100,13,6,2),(111,3,-5,2),(130,6,0,0),(132,11,-1,0),(161,16,1,5),(215,9,-1,3),(239,9,-1,3)])
    action('F',8,'head',[(5,13,4,-2),(28,21,15,-21),(65,24,20,-35),(97,22,24,-40),(109,-18,-7,6),(122,-11,-11,3),(130,3,0,0),(132,18,-2,-2),(201,13,3,-5),(239,15,3,-6)])
    basin=b.data.objects['ITEM-P26']
    for f in [1,1680,1813,1921,2736]:at(basin,f,(2.05,9.39,1.24))
    for t in [*range(0,129,4),131]:
        y,z=bowl(t);at(basin,h+t,world(0,y,z))
    route('F',8,[(0,*F0,-51),(131,*F0,-51),(132,1.899,6.997,35),(176,1.941,6.999,43),(239,1.922,6.997,39)])
    route('V',8,[(120,1.10,7.25,76),(131,1.10,7.25,76),(132,3.72,8.617,173),(239,3.72,8.617,173)])
    for side,u in [('L',1),('R',-1)]:
        points=[]
        for t in [*range(0,129,4),131]:
            y,z=bowl(t)
            x,y,z=world(u*.236,y+.090,z+.106)
            points.append((t,x,y,z,-.7,-.54,-.29))
        if u==1:
            # fingertips alongside the cast palm. Same physical cradle as the library asset.
            points.extend([(132,2.415,6.684,1.035,-.18,-.7,.24),(156,2.441,6.669,1.067,-.21,-.72,.06),(194,2.421,6.693,1.033,-.18,-.71,.1),(239,2.422,6.67,1.083,-.23,-.76,.14)])
        else:
            points.extend([(132,2.03,6.647,1.278,.39,-.56,-.23),(159,2.032,6.641,1.198,.45,-.51,.11),(206,2.04,6.639,1.228,.55,-.53,-.15),(239,2.041,6.641,1.22,.57,-.42,.02)])
        arm_path(8,side,points,(u*.38,.43,-1),'F')
    # One collection instance. The original H10 remains available in the off-stage collection.
    switch(col('12 Editorial relay / H10'))
    d=empty('INSERT · wrist 02')
    d.instance_type='COLLECTION';d.instance_collection=pc['H10']
    for f,hidden in [(1,True),(1812,True),(1813,False),(1920,False),(1921,True),(2736,True)]:
        key(d,'hide_render',f,hidden);key(d,'hide_viewport',f,hidden)
    coat=b.data.objects['ITEM-H3']
    for f in [1,1812,1921,2736]:
        at(coat,f,handprops['H3'][2]);turn(coat,f,(0,0,pi));key(coat,'scale',f,(1,1,1))
    for f,y,z in [(1813,6.465,1.19),(1830,6.452,1.195),(1871,6.441,1.177),(1920,6.451,1.19)]:
        at(coat,f,(1.892,y+.090,z));turn(coat,f,(.14,.088,-.06));key(coat,'scale',f,(.76,.54,.72))
    for f,q in [(1,0),(1812,0),(1813,.033),(1827,-.061),(1844,-.044),(1854,.147),(1863,.11),(1893,.141),(1920,.066),(1921,0)]:
        turn(wrist,f,(0,q,0))
relay()
