from pathlib import Path
import numpy as np, math, gc, time
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
base=Path(__file__).resolve().parent
t=time.time()
src=Image.open(base/'ldem_64_uint.tif')
res=Image.Resampling
# The LDEM product is encoded in units of 0.5 m, with 20,000 as the datum.
# Develop two representations. The coarse one drives the actual tessellation.
# The second yields normals in the object's local frame, independent of the tessellation.
geo=src.resize((4608,2304),res.LANCZOS)
geo.save(base/'LOLA_4608.png',compress_level=4)
print('terrain ready',time.time()-t,flush=True)
W=16384; H=W//2
a=np.asarray(src.resize((W,H),res.LANCZOS))
src.close()
gc.collect()
print('resampled',time.time()-t,flush=True)
out=np.empty((H,W,3),np.uint8)
lon=(np.arange(W,dtype=np.float32)+.5)*(2*np.pi/W)-np.pi
si=np.sin(lon)[None,:]; co=np.cos(lon)[None,:]
step=2*np.pi*1737400./W
def diff(f,n):
    return np.roll(f,-n,axis=1)-np.roll(f,n,axis=1)
for start in range(0,H,64):
    end=min(H,start+64); y=np.arange(start,end)
    lat=((np.pi/2)-(y.astype('f')+.5)*(np.pi/H))[:,None]
    cl=np.cos(lat); sl=np.sin(lat)
    f=a[start:end].astype('f')
    # East and north derivatives with a centered five-point stencil.
    # Increase the longitude span towards the poles to preserve metric sampling.
    ex=np.empty_like(f)
    spans=np.clip(np.rint(.85/cl[:,0]),1,140).astype(int)
    for n in np.unique(spans):
        subset=spans==n
        s=f[subset]
        ex[subset]=(8*diff(s,n)-diff(s,2*n))*(.5/(12*step*n))/cl[subset]
    def at(k): return a[np.clip(y+k,0,H-1)].astype('f')
    ny=(8*(at(-1)-at(1))-(at(-2)-at(2)))*(.5/(12*step))
    # At the sub-Earth point the radial direction is -Y and east is +X.
    m=1.0/np.sqrt(1.0+ex*ex+ny*ny)
    q=cl+ny*sl
    xyz=(q*si-ex*co,-q*co-ex*si,sl-ny*cl)
    for i,v in enumerate(xyz):
        out[start:end,:,i]=np.clip(np.rint((v*m+1)*127.5),0,255).astype('uint8')
print('normals ready',time.time()-t,flush=True)
Image.fromarray(out).save(base/'LOLA_N_16k.png',compress_level=2)
print('complete',time.time()-t,flush=True)
