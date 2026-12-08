import bpy,math,time,sys
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent.parent
work=root/'work'
scene=bpy.context.scene
r=scene.render
moon=next(x for x in scene.objects if x.type=='MESH')
assert Path(bpy.data.filepath).name=='Luna.blend' and not moon.animation_data and not moon.parent
assert scene.camera.data.type=='ORTHO' and scene.camera.data.sensor_fit=='AUTO'
assert sum(1 for x in bpy.data.images if x.packed_file)==3
fps=60
frames=3*fps
degrees_per_second=4.5
scene.name='Luna   |   Giro sobre el eje'
scene.frame_start=1;scene.frame_end=frames
r.fps=fps;r.fps_base=1.0
r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1.
scene.camera.data.ortho_scale*=1920/1080
r.use_persistent_data=True
r.use_motion_blur=False
scene.cycles.use_animated_seed=False
base=moon.rotation_euler.to_matrix()
axis=base @ Vector((0,0,1))
moon.rotation_mode='ZYX'
moon.rotation_euler=base.to_euler('ZYX')
start=moon.rotation_euler.z
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
for frame in [1,frames]:
    moon.rotation_euler.z=start+math.radians(degrees_per_second*(frame-1)/fps)
    moon.keyframe_insert(data_path='rotation_euler', index=2, frame=frame,group='Rotación sobre el eje lunar')
moon.animation_data.action.name='Giro uniforme   •   4,5° por segundo'
for layer in moon.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation='LINEAR'
                fc.update()
for frame in [1,2,45,90,135,179,180]:
    scene.frame_set(frame)
    real=moon.matrix_world.to_3x3()
    expected=base @ Matrix.Rotation(math.radians(degrees_per_second*(frame-1)/fps),3,'Z')
    diff=max(abs(real[i][j]-expected[i][j]) for i in range(3) for j in range(3))
    assert diff<1e-5 and (real@Vector((0,0,1))-axis).length<1e-5,(diff,frame)
    print('Eje verificado',frame,round(math.degrees(moon.rotation_euler.z-start),5),flush=True)
scene.frame_set(1)
for obj in bpy.context.selected_objects:obj.select_set(False)
moon.select_set(True);bpy.context.view_layer.objects.active=moon
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for device in p.devices:device.use=device.type=='OPTIX'
scene.cycles.device='GPU'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
    if screen.name=='Layout':
        for area in screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.region_3d.view_camera_zoom=20
note=next(iter(bpy.data.texts))
original=note.as_string()
note.clear()
note.write("""LUNA   /   GIRO SOBRE EL EJE

Duración de 3 segundos a 60 fotogramas por segundo, 1920 × 1080.
La cámara y las luces permanecen fijas. El modelo gira 4,5° por segundo sobre su eje polar.
La barra espaciadora reproduce la animación en el visor. Para ver la iluminación final pulsa Z y elige Renderizado.
Ctrl + F12 genera un MP4 junto al archivo de Blender. F12 renderiza un solo fotograma.
La rotación es lineal. Los dos fotogramas clave se pueden editar en la línea de tiempo.

"""+original[original.index('FASE'):])
i=r.image_settings
if hasattr(i,'media_type'):i.media_type='VIDEO'
i.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.gopsize=fps
r.ffmpeg.audio_codec='NONE'
r.filepath='//Luna_render_'
print('Configuración',r.fps,r.resolution_x,r.resolution_y,scene.cycles.samples,scene.cycles.adaptive_min_samples,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'outputs'/'Luna_giro.blend'),compress=True)
print('Escena animada guardada',flush=True)
if hasattr(i,'media_type'):i.media_type='IMAGE'
i.file_format='PNG';i.color_mode='RGB';i.color_depth='16';i.compression=15
r.filepath=str(work/'luna_frames'/'Luna_')
r.use_overwrite=False
r.use_placeholder=False
t=time.perf_counter()
@bpy.app.handlers.persistent
def progress(sc,*args):
    n=sc.frame_current
    if n<5 or n%10==0 or n==frames:
        print('FRAME',n,'TIEMPO',round(time.perf_counter()-t,2),flush=True)
bpy.app.handlers.render_write.append(progress)
bpy.ops.render.render(animation=True)
print('Secuencia completa',time.perf_counter()-t,flush=True)
