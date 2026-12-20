# Construye el volumen "a quitar" de la carrocería: hueco interior abierto por abajo + ventanillas.
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import convex_hull_image, disk, binary_opening
from skimage import measure
import trimesh
d=np.load("vol.npz"); vol=d['vol']; h=float(d['h']); o=d['origin']
nx,ny,nz=vol.shape
xs=o[0]+h*(np.arange(nx)+.5); ys=o[1]+h*(np.arange(ny)+.5); zs=o[2]+h*(np.arange(nz)+.5)
volS=nd.gaussian_filter(vol.astype(np.float32),1.6)>0.5
dist=nd.distance_transform_edt(volS).astype(np.float32)*h
np.save("distS.npy",dist)
P=dict(np.load("params.npz")) if False else None
WALL=1.2*43; ZC=330; ZO=430
XW=(708,3024); ZWC=318; RA=340; YIN=560
cont=np.clip((dist-WALL)/h+0.5,0,1).astype(np.float32)
cav=dist>WALL
# abrir por abajo con la huella a ZO
k=np.argmin(abs(zs-ZO)); foot=cav[:,:,k]
ext=np.zeros_like(cav); cur=foot.copy()
for z in range(k-1,-1,-1):
    cur=cur&(nd.distance_transform_edt(vol[:,:,z])*h>WALL)
    ext[:,:,z]=cur
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij',sparse=True)
archm=np.zeros_like(cav)
for xw in XW:
    archm|=((X-xw)**2+(Z-ZWC)**2<(RA+2*WALL)**2)&(np.abs(Y)>YIN-2*WALL)
# alrededor de las ventanillas, pared maciza (borde limpio): se quita el hueco en una franja de 70 mm
# por encima de la cintura no hay hueco de vóxeles: el habitáculo y las ventanillas se cortan con prismas limpios
ZB2=900
kk=np.searchsorted(zs,ZB2)
cav[:,:,kk:]=False
cont[:,:,kk:]=0
cav=(cav|ext)&~archm
f=np.maximum(cont,nd.gaussian_filter(ext.astype(np.float32),0.7))*(1-nd.gaussian_filter(archm.astype(np.float32),0.7))
cut=np.zeros_like(cav)
np.save("cut.npy",cut)
f=np.maximum(f,nd.gaussian_filter(cut.astype(np.float32),0.7))
cut|=cav
f=np.pad(f,2)
v,fa,_,_=measure.marching_cubes(f,0.5)
v=(v-2)*h+o+h*.5
mt=trimesh.Trimesh(v,fa[:,::-1])
print("cutter wt",mt.is_watertight,len(mt.faces), mt.volume>0)
mt.export("cutter.ply")
