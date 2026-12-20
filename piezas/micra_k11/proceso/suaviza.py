# alisa la franja del marco de las ventanillas (goma negra con ruido) antes de cortar
import numpy as np, json, trimesh, scipy.sparse as sp
from shapely.geometry import Polygon
from shapely import contains_xy
D=""
V=np.load(D+"V.npy"); F=np.load(D+"F.npy"); C=np.load(D+"C.npy")[:,:3].astype(int)
t0=trimesh.Trimesh(V,F,process=True); V=np.asarray(t0.vertices); F=np.asarray(t0.faces)
ven=json.load(open("ventanas.json"))
sel=np.zeros(len(V),bool)
for k,v in ven.items():
    P=Polygon(v['poly']); big=P.buffer(90); small=P.buffer(-70)
    if v['eje']=='n':
        e1,e2,n,c=map(np.array,(v['e1'],v['e2'],v['n'],v['c']))
        u=(V-c)@e1; w=(V-c)@e2; d=(V-c)@n
        m=contains_xy(big,u,w)&~contains_xy(small,u,w)&(d>v['dmin']-60)&(d<v['dmax']+60)
    else:
        u=V[:,0]; w=V[:,2]
        m=contains_xy(big,u,w)&~contains_xy(small,u,w)&(V[:,1]*v['lado']>350)
    sel|=m
print("vértices a alisar",sel.sum())
# laplaciano uniforme
e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.vstack([e,e[:,::-1]])
A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),len(V))).tocsr(); A.data[:]=1
deg=np.asarray(A.sum(1)).ravel(); L=sp.diags(1/deg)@A
# peso suave en el borde de la selección
w=sel.astype(float)
for _ in range(3): w=np.maximum(w*0, (L@w)) if False else w
X=V.copy()
for it in range(40):
    for lam in (0.55,-0.57):
        X[sel]+=lam*((L@X)[sel]-X[sel])
mv=np.linalg.norm(X-V,axis=1)
print("desplazamiento máx",mv.max().round(1),"medio",mv[sel].mean().round(1))
t=trimesh.Trimesh(X,F,process=False); print("estanco",t.is_watertight)
np.save("Vs.npy",X); np.save("Fs.npy",F)
