from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from luna import *
from mathutils import Quaternion
print('Escena final',flush=True)
def configure():
    # Keep viewport navigation fluid. The complete material is evaluated by Cycles.
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.overlay.show_overlays=False
                sp.show_gizmo=False
                sp.clip_start=.005;sp.clip_end=500.
                sp.shading.type='SOLID'
                sp.shading.light='STUDIO'
                sp.shading.studio_light='paint.sl'
                sp.shading.color_type='TEXTURE'
                sp.shading.background_type='WORLD'
                sp.shading.show_object_outline=False
                sp.shading.show_specular_highlight=False
                sp.shading.show_cavity=False
                sp.shading.show_shadows=False
                sp.region_3d.view_location=(0,0,0)
                sp.region_3d.view_distance=5.95
                sp.region_3d.view_rotation=main.rotation_euler.to_quaternion()
                sp.region_3d.view_perspective='ORTHO'
                if sc.name=='Layout':
                    sp.region_3d.view_perspective='CAMERA'
                    sp.region_3d.view_camera_zoom=2.
            if area.type=='PROPERTIES' and sc.name=='Layout':
                area.spaces.active.context='MODIFIER'
    for ob in bpy.context.selected_objects:ob.select_set(False)
    bpy.context.view_layer.objects.active=moon
    s.frame_start=1;s.frame_end=120
    bpy.context.preferences.filepaths.save_version=0
    s.render.filepath='//Luna_4K.png'
    for im in [geo,albedo,normals]:
        im.pack()
        print('Integrada',im.name,im.packed_file.size,flush=True)
    note=bpy.data.texts.new('Léeme   •   Luna')
    note.write("""LUNA    /    HEMISFERIO VISIBLE

F12 vuelve a renderizar el disco a 4096 × 4096 px.
Con el botón central puedes orbitar el modelo. El teclado numérico 0 devuelve la vista de cámara.
La vista sólida prioriza la navegación. Pulsa Z y elige Renderizado para ver la luz solar y las sombras de los cráteres.

FASE
Selecciona «Sol | Mover para cambiar la fase» en Iluminación y usa G para moverlo alrededor del origen. La fuente de luz apunta siempre al centro lunar.
En el campo de posición, X = 0, Y = -6 y Z = 0 producen luna llena. Con X = 6, Y = 0 y Z = 0 se ve un cuarto.

SUPERFICIE
La malla tiene un radio medio de 1 737,4 km. Una unidad de escena equivale a 1 000 km.
El desplazamiento usa alturas de LOLA a escala natural. Las normales de objeto derivan del mismo modelo de elevación y preservan los detalles finos.
La respuesta de la superficie combina una aproximación de Lommel–Seeliger y una componente difusa.
La orientación, la fase y la intensidad de la luz cenicienta se eligieron para esta composición.

CARTOGRAFÍA
NASA Scientific Visualization Studio · CGI Moon Kit · Ernie Wright
https://svs.gsfc.nasa.gov/4720/
Color — LROC WAC / Lunar Reconnaissance Orbiter · NASA / GSFC / Arizona State University
lroc_color_poles_16k.tif
Elevación — LOLA / Lunar Reconnaissance Orbiter · NASA / GSFC / MIT
ldem_64_uint.tif, 64 muestras por grado, 0,5 m por nivel y cota cero en 20 000.
Los tres mapas necesarios están integrados en el archivo.
""")
configure()
print('Guardando',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Luna.blend'),compress=True,relative_remap=True)
print('Guardado',flush=True)
s.render.filepath=str(O/'Luna_4K.png')
bpy.ops.render.render(write_still=True)
print('Render completo',flush=True)
