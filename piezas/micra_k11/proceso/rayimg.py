import numpy as np, trimesh
from PIL import Image
D=""
V=np.load(D+"V.npy"); F=np.load(D+"F.npy"); C=np.load(D+"C.npy")[:,:3].astype(float)
m=trimesh.Trimesh(V,F,process=False)
FC=C[F].mean(1)
I=trimesh.ray.ray_pyembree.RayMeshIntersector(m)
res=5.0
def cast(axis_u,axis_v,dirv,rng_u,rng_v,origin_w):
    us=np.arange(rng_u[0],rng_u[1],res); vs=np.arange(rng_v[0],rng_v[1],res)
    U,Vv=np.meshgrid(us,vs[::-1])
    O=np.zeros((U.size,3)); O[:,axis_u]=U.ravel(); O[:,axis_v]=Vv.ravel()
    w=3-axis_u-axis_v; O[:,w]=origin_w
    Dd=np.tile(dirv,(len(O),1)).astype(float)
    tri,ray=I.intersects_first(O,Dd),None
    img=np.full((U.size,3),255.0); depth=np.full(U.size,np.nan)
    hit=tri>=0
    img[hit]=FC[tri[hit]]
    # depth via locations
    locs,ri,ti=I.intersects_location(O,Dd,multiple_hits=False)
    depth[ri]=locs[:,w]
    return img.reshape(U.shape+(3,)).astype(np.uint8), depth.reshape(U.shape), us, vs
out={}
out['izq']=cast(0,2,[0,1,0],(0,3720),(0,1440),-2000)   # view the y<0 side looking +y
out['der']=cast(0,2,[0,-1,0],(0,3720),(0,1440),2000)
out['arriba']=cast(0,1,[0,0,-1],(0,3720),(-950,950),3000)
out['detras']=cast(1,2,[-1,0,0],(-950,950),(0,1440),6000)
out['delante']=cast(1,2,[1,0,0],(-950,950),(0,1440),-2000)
for k,(img,dep,us,vs) in out.items():
    Image.fromarray(img).save(k+".png"); np.save(k+"_d.npy",dep); np.save(k+"_c.npy",img)
print("ok")
