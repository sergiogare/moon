import bpy, math, numpy as np, sys, time
from pathlib import Path
from mathutils import Vector, Euler
from math import radians,cos,sin,pi

D=Path(__file__).resolve().parent
O=D.parent/'outputs'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
final='final' in args
assert not bpy.data.filepath, 'Solo funciona en una instancia nueva.'
print('Escena de inicio',bpy.context.scene.name,list(bpy.data.objects.keys()),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Luna  |  Hemisferio visible'
s.unit_settings.system='NONE'
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=s.render.resolution_y=4096 if final else 1280
s.render.film_transparent=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16' if final else '8'
s.render.image_settings.compression=22
s.render.dither_intensity=.35
s.cycles.samples=32 if final else 4
s.cycles.preview_samples=12
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.009
s.cycles.adaptive_min_samples=12 if final else 2
s.cycles.use_denoising=False
s.cycles.use_preview_denoising=False
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=0
s.cycles.transmission_bounces=0
s.cycles.transparent_max_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
s.cycles.filter_width=1.38
s.cycles.sample_clamp_indirect=1.0
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=0.28
s.render.use_file_extension=True
pref=bpy.context.preferences.addons['cycles'].preferences
try:
    pref.compute_device_type='OPTIX';pref.get_devices()
    for d in pref.devices:
        d.use=(d.type=='OPTIX')
    s.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
except Exception as e:
    print('CPU',e);s.cycles.device='CPU'
print(s.cycles.device,flush=True)
def group(n):
    x=bpy.data.collections.new(n)
    s.collection.children.link(x)
    return x
def link(obj,col):
    for co in list(obj.users_collection): co.objects.unlink(obj)
    col.objects.link(obj)
    return obj
model=group('01   •   Luna')
lights=group('02   •   Iluminación')
optics=group('03   •   Cámaras')
world=bpy.data.worlds.new('Espacio profundo')
world.color=(.001,.0014,.0025)
s.world=world
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.00032,.00046,.00082,1)
bg.inputs[1].default_value=1
R=1.7374
# -Y is the near-side meridian. Compute per-corner UVs, including the anti-meridian.
bpy.ops.mesh.primitive_uv_sphere_add(segments=288,ring_count=144,radius=R,calc_uvs=True)
moon=link(bpy.context.object,model)
moon.name='Luna   |   LRO'
mesh=moon.data
mesh.name='Superficie esférica   •   1 737,4 km'
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v)
v=v.reshape(-1,3)
ids=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',ids)
x,y,z=v[ids].T
u=np.arctan2(x,-y)/(2*np.pi)+.5
w=np.arctan2(z,np.hypot(x,y))/np.pi+.5
poles=(x*x+y*y)<1e-10
starts=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_start',starts)
counts=np.diff(np.append(starts,len(ids)))
ref=np.repeat(np.add.reduceat(np.where(poles,0,x),starts)>0,counts)
u[(u<.002)&ref]+=1.
u[(u>.998)&~ref]-=1.
u[poles]=np.repeat(np.add.reduceat(np.where(poles,0,u),starts)/np.maximum(1,counts-np.add.reduceat(poles.astype('i'),starts)),counts)[poles]
uv=mesh.uv_layers.active;uv.name='Selenográficas'
uv.data.foreach_set('uv',np.column_stack((u,w)).astype('f').ravel())
mesh.update()
del v,ids,x,y,z,u,w,poles,ref,starts,counts
moon.rotation_euler=Euler((radians(-3.2),radians(10.5),radians(-2.7)),'XYZ')
moon['Radio medio (km)']=1737.4
moon['Escala de escena']='1 unidad = 1 000 km'
moon['Datos']='LROC WAC / LOLA · NASA Goddard / ASU / MIT'
moon.cycles.shadow_terminator_geometry_offset=.12
def load(name,label,color):
    img=bpy.data.images.load(str(D/name),check_existing=True)
    img.name=label;img.colorspace_settings.name=color
    print(label,tuple(img.size),img.depth,flush=True)
    return img
geo=load('LOLA_4608.png','LOLA   •   Alturas  /  16 bits','Non-Color')
albedo=load('lroc_color_poles_16k.tif','LROC   •   Color  /  16K','sRGB')
normals=load('LOLA_N_16k.png','LOLA   •   Normales  /  16K','Non-Color')
# Terrain sampled from the unit direction, independent of UV seams.
gn=bpy.data.node_groups.new('Luna   |   Topografía LOLA','GeometryNodeTree')
gn.is_modifier=True
gn.interface.new_socket(name='Malla',in_out='INPUT',socket_type='NodeSocketGeometry')
gn.interface.new_socket(name='Malla',in_out='OUTPUT',socket_type='NodeSocketGeometry')
for name,kind,val,lo,hi in [('Detalle en visor','Int',1,0,3),('Detalle en render','Int',3 if final else 2,0,4),('Relieve','Float',1.,0.,5.)]:
    sock=gn.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
    sock.default_value=val;sock.min_value=lo;sock.max_value=hi
def gnnode(typ,label,x,y,w=160):
    n=gn.nodes.new(typ);n.label=label;n.name=label;n.location=(x,y);n.width=w
    return n
def plug(a,ao,b,bi):gn.links.new(a.outputs[ao],b.inputs[bi])
def scalar(op,label,x,y,a,b=0.,c=0.):
    n=gnnode('ShaderNodeMath',label,x,y)
    n.operation=op
    for j,v in enumerate([a,b,c]):
        if type(v)==tuple:plug(v[0],v[1],n,j)
        else:n.inputs[j].default_value=v
    return n
gi=gnnode('NodeGroupInput','Controles',-1380,600,190)
go=gnnode('NodeGroupOutput','Superficie',1210,560)
mode=gnnode('GeometryNodeIsViewport','Modo de vista',-1370,300)
switch=gnnode('GeometryNodeSwitch','Detalle',-1050,430);switch.input_type='INT'
plug(mode,0,switch,0);plug(gi,2,switch,1);plug(gi,1,switch,2)
div=gnnode('GeometryNodeSubdivideMesh','Resolución',-800,620)
plug(gi,0,div,0);plug(switch,0,div,1)
pos=gnnode('GeometryNodeInputPosition','Vértice',-1400,70)
rad=gnnode('ShaderNodeVectorMath','Dirección radial',-1180,70);rad.operation='NORMALIZE';plug(pos,0,rad,0)
xyz=gnnode('ShaderNodeSeparateXYZ','Coordenadas',-960,0);plug(rad,0,xyz,0)
minus=scalar('MULTIPLY','Meridiano central',-742,-80,(xyz,'Y'),-1.)
lam=scalar('ARCTAN2','Longitud',-520,35,(xyz,'X'),(minus,0))
phi=scalar('ARCSINE','Latitud',-520,-220,(xyz,'Z'))
U=scalar('MULTIPLY_ADD','U',-304,35,(lam,0),.5/pi,.5)
V=scalar('MULTIPLY_ADD','V',-304,-220,(phi,0),1/pi,.5)
pair=gnnode('ShaderNodeCombineXYZ','Mapa global',-90,35);plug(U,0,pair,'X');plug(V,0,pair,'Y')
sample=gnnode('GeometryNodeImageTexture','LOLA  /  Altitud',120,35,212);sample.inputs['Image'].default_value=geo
sample.interpolation='Linear';sample.extension='EXTEND';plug(pair,0,sample,'Vector')
offset=scalar('MULTIPLY_ADD','Altura en la escena',390,35,(sample,0),.0327675,-.010)
radius=scalar('MULTIPLY_ADD','Radio + relieve',605,230,(gi,3),(offset,0),R)
sph=gnnode('ShaderNodeVectorMath','Posición final',820,360);sph.operation='SCALE';plug(rad,0,sph,0);plug(radius,0,sph,'Scale')
place=gnnode('GeometryNodeSetPosition','Terreno',1015,580);plug(div,0,place,0);plug(sph,0,place,'Position')
plug(place,0,go,0)
for n in gn.nodes:n.select=False
mod=moon.modifiers.new('Topografía   •   LOLA','NODES');mod.node_group=gn


def empty(name,where):
    ob=link(bpy.data.objects.new(name,None),lights);ob.location=where
    ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.22
    return ob
target=empty('Centro lunar',(0,0,0));target.hide_select=True
phase=radians(55); elevation=radians(20)
sunpos=Vector((sin(phase)*cos(elevation),-cos(phase),sin(phase)*sin(elevation)))*5.6
aim=empty('Sol   |   Mover para cambiar la fase',sunpos)
aim.lock_rotation=(True,True,True);aim.lock_scale=(True,True,True)
aim.empty_display_type='SPHERE'
def lamp(name,v,energy,color,angle):
    data=bpy.data.lights.new(name,'SUN')
    ob=link(bpy.data.objects.new(name,data),lights);ob.location=v
    data.energy=energy;data.color=color;data.angle=radians(angle)
    ob.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
    return ob
sun=lamp('Sol   •   0,53°',sunpos,4.88,(.984,.994,1),.53)
sun.parent=aim;sun.location=(0,0,0)
track=sun.constraints.new('TRACK_TO');track.target=target;track.track_axis='TRACK_NEGATIVE_Z';track.up_axis='UP_Y'
earth=lamp('Luz cenicienta',(0,-6,0),.019,(.59,.74,1),1.90)
def cam(name,loc,width,offset=(0,0,0)):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=width
    data.display_size=.45;data.clip_start=.01;data.clip_end=200
    data.passepartout_alpha=1
    c=link(bpy.data.objects.new(name,data),optics);c.location=loc
    c.rotation_euler=(Vector(offset)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return c
main=cam('01   •   Disco lunar',(0,-12,0),4.045)
s.camera=main
main.location.x=.066
main.location.z=.019

print('Comienza el shader',flush=True)
mat=bpy.data.materials.new('Regolito   |   Lommel–Seeliger')
mat.use_nodes=True;mesh.materials.append(mat)
tree=mat.node_tree;tree.nodes.clear()
def node(t,kind,name,x,y,width=180):
    n=t.nodes.new('ShaderNode'+kind if not kind.startswith('Node') else kind)
    n.name=name;n.label=name;n.location=x,y;n.width=width
    return n
def wire(t,a,ao,b,bi):
    t.links.new(a.outputs[ao],b.inputs[bi])
def calc(t,op,name,x,y,a,b):
    n=node(t,'Math',name,x,y,160);n.operation=op
    for i,q in enumerate((a,b)):
        if isinstance(q,tuple):wire(t,q[0],q[1],n,i)
        else:n.inputs[i].default_value=q
    return n
def vcalc(t,op,name,x,y,a,b=None):
    n=node(t,'VectorMath',name,x,y,175);n.operation=op
    wire(t,*a,n,0)
    if b: wire(t,*b,n,1)
    return n
g=bpy.data.node_groups.new('Fotometría lunar   |   Lommel–Seeliger','ShaderNodeTree')
g.interface.new_socket(name='Normal',in_out='INPUT',socket_type='NodeSocketVector')
g.interface.new_socket(name='Factor',in_out='OUTPUT',socket_type='NodeSocketFloat')
gin=node(g,'NodeGroupInput','Relieve',-780,150)
gout=node(g,'NodeGroupOutput','Respuesta',1080,130)
geom=node(g,'NewGeometry','Punto y observador',-1060,430)
relative=node(g,'TexCoord','Posición relativa al Sol',-1060,-80);relative.object=aim
direction=vcalc(g,'SUBTRACT','Hacia el Sol',-790,-90,(geom,'Position'),(relative,'Object'))
unit=vcalc(g,'NORMALIZE','Dirección solar',-560,-100,(direction,0))
mu=vcalc(g,'DOT_PRODUCT','Ángulo de emisión',-290,370,(gin,0),(geom,'Incoming'))
mu0=vcalc(g,'DOT_PRODUCT','Ángulo de incidencia',-290,50,(gin,0),(unit,0))
view=calc(g,'MAXIMUM','Observador',-70,370,(mu,'Value'),0)
inc=calc(g,'MAXIMUM','Incidencia solar',-70,50,(mu0,'Value'),0)
total=calc(g,'ADD','Suma de cosenos',150,260,(view,0),(inc,0))
guard=calc(g,'ADD','Borde del disco',365,260,(total,0),.065)
ls=calc(g,'DIVIDE','Lommel–Seeliger',580,260,1.76,(guard,0))
blend=calc(g,'ADD','Aporte lambertiano',795,260,(ls,0),.12)
wire(g,blend,0,gout,0)
uvn=node(tree,'UVMap','Longitud y latitud',-1090,140);uvn.uv_map=uv.name
def it(img,name,y):
    a=node(tree,'TexImage',name,-840,y,260);a.image=img;a.interpolation='Linear'
    wire(tree,uvn,0,a,0);return a
color=it(albedo,'LROC   /   Color de la superficie',440)
h=it(normals,'LOLA   /   Orientación del terreno',70)
nm=node(tree,'NormalMap','Normal en espacio local',-520,40,210);nm.space='OBJECT'
wire(tree,h,0,nm,'Color')
phot=node(tree,'Group','Fotometría lunar',-240,35,195);phot.node_tree=g
wire(tree,nm,0,phot,0)
mix=node(tree,'VectorMath','Reflectancia lunar',5,430);mix.operation='SCALE'
wire(tree,color,0,mix,0);wire(tree,phot,0,mix,'Scale')
diff=node(tree,'BsdfDiffuse','Regolito',255,430);diff.inputs['Roughness'].default_value=0
wire(tree,mix,0,diff,'Color');wire(tree,nm,0,diff,'Normal')
output=node(tree,'OutputMaterial','Superficie',510,430);wire(tree,diff,0,output,'Surface')
for q in tree.nodes:q.select=False
color.select=True;tree.nodes.active=color
bpy.context.view_layer.objects.active=moon;moon.select_set(True)
print('Evaluando la malla',flush=True)
bpy.context.view_layer.update()
print('Material y geometría preparados.',flush=True)
if __name__=='__main__':
    s.render.filepath=str(D/'prueba.png')
    bpy.ops.render.render(write_still=True)
