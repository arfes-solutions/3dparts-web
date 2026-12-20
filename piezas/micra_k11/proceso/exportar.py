import numpy as np, trimesh, json, os
from shapely.geometry import Polygon
import shapely.affinity as A
E=43.0
OUT="../../stl/micra"
os.makedirs(OUT,exist_ok=True)
def load(f): t=trimesh.load(f,process=True); t.merge_vertices(); return t
sh=load("shell_real.ply"); ba=load("base_real.ply"); ru=load("rueda_real.ply")
ZC=330; ZB=200
sh.apply_translation((0,0,-ZC)); ba.apply_translation((0,0,-ZB))
ru.apply_translation((0,0,-ru.bounds[0,2]))
for t in (sh,ba,ru): t.apply_scale(1/E)
# 4 ruedas en una bandeja
ws=[]
for i in range(4):
    w=ru.copy(); w.apply_translation(((i%2)*17.0,(i//2)*17.0,0)); ws.append(w)
r4=trimesh.util.concatenate(ws)
for name,t in (("micra_k11_1_carroceria.3mf",sh),("micra_k11_2_base_interior.3mf",ba),("micra_k11_3_ruedas_x4.stl",r4),("micra_k11_3_rueda_x1.stl",ru)):
    print(name,"estanco",t.is_watertight,"medidas mm",np.round(t.extents,1),"vol cm3",round(t.volume/1000,2),"caras",len(t.faces))
    t.export(os.path.join(OUT,name))
