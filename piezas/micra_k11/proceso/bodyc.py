import numpy as np, trimesh
from scipy import ndimage as nd
from skimage import measure
d=np.load("vol.npz"); vol=d['vol']; h=float(d['h']); o=d['origin']
zs=o[2]+h*(np.arange(vol.shape[2])+.5); k=np.searchsorted(zs,420)
sub=vol[:,:,:k]
st=nd.generate_binary_structure(3,1); st=nd.iterate_structure(st,2)
c=nd.binary_closing(np.pad(sub,3),structure=st)[3:-3,3:-3,3:-3]|sub
f=nd.gaussian_filter(np.pad(c,2).astype(np.float32),0.7)
f[:,:,-3:]=0
v,fa,_,_=measure.marching_cubes(f,0.5); v=(v-2)*h+o+h*.5
t=trimesh.Trimesh(v,fa[:,::-1]); print(t.is_watertight,len(t.faces)); t.export("bodyc.ply")
