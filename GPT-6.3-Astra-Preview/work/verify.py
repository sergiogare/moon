import bpy, numpy as np, sys
from pathlib import Path
s=bpy.context.scene
obj=next(o for o in s.objects if o.type=='MESH')
print('ESCENA',s.name,'Motor',s.render.engine,'resolución',s.render.resolution_x,s.render.resolution_y,'cámara',s.camera.name,flush=True)
images=[i for i in bpy.data.images if i.source=='FILE' and i.users>0]
for im in images:
    print('INTEGRADA',im.name,im.colorspace_settings.name,im.packed_file.size if im.packed_file else None)
assert len(images)>=3 and all(i.packed_file and i.packed_file.size>0 for i in images)
assert s.render.resolution_x==4096 and s.render.resolution_y==4096
assert obj.modifiers[0].type=='NODES'
print('MODIFICADOR',[(k.name,getattr(k,'default_value','-')) for k in obj.modifiers[0].node_group.interface.items_tree if k.in_out=='INPUT'])
dg=bpy.context.evaluated_depsgraph_get()
mesh=obj.evaluated_get(dg).data
v=np.empty(len(mesh.vertices)*3,dtype='f');mesh.vertices.foreach_get('co',v)
v=v.reshape(-1,3)
r=np.linalg.norm(v,axis=1)*1000
print('MALLA',len(mesh.vertices),len(mesh.polygons),'RADIOS km',np.round(np.percentile(r,[0,5,50,95,100]),4),flush=True)
assert 1725<r.min()<1733 and 1743<r.max()<1750
assert len(mesh.polygons)>100000
print('DATOS UV',mesh.uv_layers.active.name,flush=True)
assert all(v.is_valid for t in [obj.modifiers[0].node_group,obj.active_material.node_tree] for v in t.links)
assert len(bpy.data.texts)>0
print('MODELO VALIDADO',flush=True)
