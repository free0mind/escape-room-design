"""Park only the inspection figures crossing the desk/ward dolly.
The overhead assembly and every performance frame retain the cast."""
def survey(scene):
    before=scene.frame_current
    scene.frame_set(2040)
    for rig in scene.objects:
        role=rig.get('id')
        if rig.type!='ARMATURE' or role not in ('P','F','V'):continue
        lo=2161 if role=='P' else 2449
        group=[o for o in rig.children_recursive if o.type in ('MESH','CURVE','FONT')]
        assert group
        for piece in group:
            assert not piece.hide_render,piece.name
            for f,hide in ((lo-1,False),(lo,True),(lo+95,True),(lo+96,False)):
                piece.hide_render=hide;piece.keyframe_insert(data_path='hide_render',frame=f)
    scene.frame_set(before)
    scene['survey']='P off camera 2161–2256 and V/F off camera 2449–2544 for unobstructed room review.'
if __name__=='__main__':
    import bpy as b
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from plan import DEPT,BUILD
    s=b.context.scene
    assert Path(b.data.filepath)==DEPT['04']/'ST12.blend' and len(s.objects)==5054
    assert 'survey' not in s and s.frame_current==2040
    b.context.preferences.filepaths.save_version=0
    survey(s)
    b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
