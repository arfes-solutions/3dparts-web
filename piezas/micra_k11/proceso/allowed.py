# región donde puede ir el interior: hueco interior con holgura, y que entre por la abertura de abajo
import numpy as np, trimesh
from scipy import ndimage as nd
from skimage import measure
d=np.load("vol.npz"); h=float(d['h']); o=d['origin']
dist=np.load("distS.npy")
WALL=1.2*43; CL=0.25*43
f=np.clip((dist-(WALL+CL))/h+0.5,0,1).astype(np.float32)
v,fa,_,_=measure.marching_cubes(np.pad(f,2),0.5)
v=(v-2)*h+o+h*.5
t=trimesh.Trimesh(v,fa[:,::-1]); t=t.simplify_quadric_decimation(face_count=300000)
print(t.is_watertight); t.export("allowed.ply")
# huella de la abertura a ZO
zs=o[2]+h*(np.arange(dist.shape[2])+.5); k=np.argmin(abs(zs-430))
foot=dist[:,:,k]>WALL
np.save("foot.npy",foot)
