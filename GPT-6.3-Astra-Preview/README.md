[← Todas las versiones](../)

# GPT 6.3 Astra Preview

[Ver la animación en MP4](outputs/Luna_1080p.mp4) · [Abrir el render en 4K](outputs/Luna_4K.png)

[![Cara visible de la Luna en fase gibosa sobre fondo negro](outputs/Vista_previa.png)](outputs/Luna_4K.png)

La cámara y el Sol permanecen fijos mientras la Luna gira **4,5° por segundo** sobre su eje polar. En los tres segundos de la toma se aprecia cómo los cráteres del sur entran en la luz. La fase gibosa permite ver a la vez los mares de la cara visible y las sombras del relieve.

## Archivos

| Resultado | Formato |
| --- | --- |
| [Animación](outputs/Luna_1080p.mp4) | MP4 · 1920 × 1080 · 60 fps · 180 fotogramas |
| [Imagen fija](outputs/Luna_4K.png) | PNG · 4096 × 4096 · 16 bits por canal |
| [Modelo 3D](outputs/Luna.blend) | Blender 5.3 · escena estática |
| [Escena animada](outputs/Luna_giro.blend) | Blender 5.3 · rotación editable |

Las dos escenas incluyen sus texturas. Si clonaste el repositorio, ejecuta `git lfs pull` con Git LFS instalado. Abre `Luna_giro.blend` y pulsa la barra espaciadora para reproducir el giro. Con **Z → Renderizado** puedes revisar la iluminación y con **F12** renderizar un fotograma.

## Cómo se hizo

El color proviene de la cámara LROC y las alturas del altímetro LOLA de la misión Lunar Reconnaissance Orbiter. La malla usa las elevaciones a escala natural y un mapa de normales de 16K conserva el detalle fino. Blender Cycles calcula la iluminación y las sombras de cada fotograma. FFmpeg genera el MP4 en H.264.

Los [scripts de producción y validación](work/) acompañan a las escenas. Para reconstruir el terreno desde cero, guarda los dos TIFF del [CGI Moon Kit de la NASA](https://svs.gsfc.nasa.gov/4720/) en `work/` y ejecuta `terrain.py` con NumPy y Pillow.

- [Color LROC de 16K](https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_16k.tif) · NASA / GSFC / Arizona State University
- [Altitud LOLA de 64 muestras por grado](https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_64_uint.tif) · NASA / GSFC / MIT

## Encargo original

**1. Modelo**

> Haz un modelo 3D de la luna en fondo oscuro. Puedes utilizar Blender y hazlo lo más realista posible que se pueda

**2. Animación**

> Ahora haz una animación con una duración de 3 seg. de la luna girando lentamente sobre su eje, manteniendo el fondo oscuro y el mismo nivel de realismo. Resolución de 1080p.
