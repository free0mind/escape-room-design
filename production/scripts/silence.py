"""H9 drops a fraction later than the hat. H11 is touched only in silhouette.
Use the H9 and H11 source collections from blend.py without making them globally visible.
"""
def silence():
    switch(col('13 North window / double'))
    mount=Vector((7.720,5.897,1.080))
    for name,start in [('H9',1598),('H11',1441)]:
        d=empty('INSERT · '+name)
        d.instance_type='COLLECTION';d.instance_collection=pc[name]
        for f,hidden in [(1,True),(start-1,True),(start,False),(1680,False),(1681,True),(2736,True)]:
            key(d,'hide_render',f,hidden);key(d,'hide_viewport',f,hidden)
        if name=='H9':
            # A damped sweep around the far side of the window. Only the downstroke takes light.
            for f in range(1598,1681):
                t=(f-1598)/24
                theta=53+41*math.exp(-3.7*t)*(math.cos(9.1*t)+3.7/9.1*math.sin(9.1*t))
                e=Euler((0,radians(-theta),0),'XYZ')
                turn(d,f,e);at(d,f,mount-e.to_matrix()@mount)
silence()
