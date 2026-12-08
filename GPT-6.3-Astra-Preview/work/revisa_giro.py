import bpy, math
from mathutils import Vector, Matrix
s=bpy.context.scene
m=next(x for x in s.objects if x.type=='MESH')
imgs=[im for im in bpy.data.images if im.packed_file]
assert len(imgs)==3 and sum(im.packed_file.size for im in imgs)>390e6
assert s.frame_start==1 and s.frame_end==180 and s.render.fps==60 and s.render.fps_base==1
assert s.render.resolution_x==1920 and s.render.resolution_y==1080
assert s.render.ffmpeg.codec=='H264' and s.render.image_settings.file_format=='FFMPEG'
assert s.render.ffmpeg.format=='MPEG4' and s.render.resolution_percentage==100
assert s.camera.data.type=='ORTHO' and not s.camera.animation_data
assert s.cycles.samples==96 and s.cycles.adaptive_min_samples==36
s.frame_set(1)
start=m.matrix_world.to_3x3().copy()
axis=start@Vector((0,0,1))
poses={o.name:o.matrix_world.copy() for o in s.objects if o.type!='MESH'}
err=0
for n in range(1,181):
    s.frame_set(n)
    real=m.matrix_world.to_3x3()
    expected=start @ Matrix.Rotation(math.radians(4.5*(n-1)/60),3,'Z')
    err=max(err,max(abs(real[r][c]-expected[r][c]) for r in range(3) for c in range(3)))
    assert (real@Vector((0,0,1))-axis).length < 1e-5
    assert all((s.objects[name].matrix_world==mat) for name,mat in poses.items())
assert err<1e-5
print('Verificación final',s.render.resolution_x,s.render.resolution_y,s.render.fps,'fps',s.frame_end,'fotogramas, error de orientación máx.',err)
print('Mapas integrados',[(im.name,im.packed_file.size) for im in imgs])
print('Cámara fija',s.camera.data.ortho_scale,'Eje',axis,'Exportación',s.render.filepath)
