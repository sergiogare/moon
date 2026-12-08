import bpy
from pathlib import Path
s=bpy.context.scene
d=Path(__file__).resolve().parent
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.get_devices()
for dev in p.devices: dev.use=(dev.type=='OPTIX')
s.cycles.device='GPU'
s.cycles.use_light_tree=False
s.cycles.light_sampling_threshold=0
s.cycles.sample_clamp_indirect=.045
s.cycles.adaptive_min_samples=36
s.cycles.samples=96
s.cycles.adaptive_threshold=.003
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//Luna_4K.png'
s.render.use_border=False
s.render.use_crop_to_border=False
print('Preparando la imagen final',s.cycles.samples,flush=True)
bpy.ops.render.render(write_still=True)
print('Guardando archivo final',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Listo',flush=True)
