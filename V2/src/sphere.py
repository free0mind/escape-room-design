"""Offline spherical camera negatives for 8 seated eyewitnesses, paired lighting.
Uses the same sampled head as each player film. No stretching of the 16:9 take.
"""
import sys,json,os,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
P=D['04']
FRAME=[166,109,160,156,101,121,157,81]
def run(args):
    import bpy as b
    from mathutils import Vector as V
    from plates import intact
    scale,count,modes,idx=[int(args[0]),int(args[1]),args[2],args[3]]
    target=TEMP/('sphere'if scale>=2880 else'spinproof')
    if 'review' in args:target=TEMP/'fit/sphere'
    target.mkdir(exist_ok=True)
    for mode in modes:
        path=P/('十二号站_02_总装.blend'if mode=='B'else'十二号站_02_压光预演.blend')
        b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
        s=b.context.scene
        s.render.resolution_x=scale;s.render.resolution_y=scale//2;s.render.resolution_percentage=100
        s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
        s.render.use_persistent_data=True
        s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=2
        s.cycles.use_animated_seed=False;s.cycles.seed=7026;s.cycles.sample_clamp_indirect=5.5
        s.cycles.samples=count;s.cycles.use_adaptive_sampling=False;s.cycles.device='CPU'
        s.render.threads_mode='FIXED';s.render.threads=2
        if 'metal'in args:
            from atelier import gpu
            gpu(count)
        views={marker.frame:marker.camera for marker in s.timeline_markers if marker.camera}
        s.timeline_markers.clear()
        lens=b.data.cameras.new('全景 2-1');lens.type='PANO';lens.panorama_type='EQUIRECTANGULAR'
        lens.clip_start=.029;lens.clip_end=105;lens.dof.use_dof=False
        cam=b.data.objects.new('CAM · 全景眼位',lens);s.collection.objects.link(cam)
        for i in map(int,idx):
            n=FRAME[i-1];k=mode+str(i);frame=(i-1)*240+1+n
            file=target/(k+'.jpg');info=file.with_suffix('.json')
            if 'redo'not in args and intact(file)and info.is_file():continue
            t0=time.time();c=views[(i-1)*240+1];s.camera=c;s.frame_set(frame)
            trans=c.matrix_world
            facing=trans.to_3x3()@V((0,0,-1.));flat=V((facing.x,facing.y,0.)).normalized()
            cam.location=trans.translation;cam.rotation_euler=flat.to_track_quat('-Z','Y').to_euler();s.camera=cam
            b.context.view_layer.update()
            relative=cam.matrix_world.to_3x3().transposed()@trans.to_3x3()
            meta=dict(file=k+'.jpg',name=c.name,height=cam.location.z,frame=frame,photono=n,shot=i,
                      lens=c.data.lens,sensor=c.data.sensor_width,shift=[c.data.shift_x,c.data.shift_y],
                      xyz=list(cam.location),flat=list(flat),rotation=[list(row)for row in relative],
                      pan=[list(row)for row in cam.matrix_world.to_3x3()],px=[scale,scale//2],
                      pitch=math.degrees(math.asin(facing.z/facing.length)))
            tmp=target/('capture-'+mode+'.jpg')
            s.render.filepath=str(tmp);b.ops.render.render(write_still=True);assert intact(tmp)
            tmp.replace(file)
            savej(info,meta)
            print('PANO',k,frame,round(meta['pitch'],2),scale,count,file.stat().st_size,round(time.time()-t0,3),flush=True)
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1:])
