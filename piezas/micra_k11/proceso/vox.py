import numpy as np, trimesh
D=""
V=np.load(D+"V.npy"); F=np.load(D+"F.npy")
m=trimesh.Trimesh(V,F,process=False)
I=trimesh.ray.ray_pyembree.RayMeshIntersector(m)
h=5.0
x0,y0,z0=-20,-950,-20
nx,ny,nz=int(3760/h),int(1900/h),int(1480/h)
xs=x0+h*(np.arange(nx)+.5); ys=y0+h*(np.arange(ny)+.5); zs=z0+h*(np.arange(nz)+.5)
X,Y=np.meshgrid(xs,ys,indexing='ij')
O=np.c_[X.ravel(),Y.ravel(),np.full(X.size,-500.0)]
Dd=np.tile([0,0,1.0],(len(O),1))
locs,ri,ti=I.intersects_location(O,Dd,multiple_hits=True)
order=np.lexsort((locs[:,2],ri)); locs=locs[order]; ri=ri[order]
vol=np.zeros((nx*ny,nz),bool)
# group
starts=np.r_[0,np.flatnonzero(np.diff(ri))+1]; ends=np.r_[starts[1:],len(ri)]
bad=0
for s,e in zip(starts,ends):
    z=locs[s:e,2]
    # dedupe near-equal hits
    z=z[np.r_[True,np.diff(z)>1e-3]]
    if len(z)%2: bad+=1; z=z[:-1]
    r=ri[s]
    for a,b in zip(z[0::2],z[1::2]):
        vol[r,(zs>a)&(zs<b)]=True
vol=vol.reshape(nx,ny,nz)
print("odd columns",bad,"filled",vol.sum())
np.savez_compressed("vol.npz",vol=vol,origin=[x0,y0,z0],h=h)
