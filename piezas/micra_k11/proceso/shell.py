import numpy as np, trimesh
from manifold3d import Manifold, Mesh
D=""
def M(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(m):
    me=m.to_mesh(); return trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts,process=False)
body=M(trimesh.Trimesh(np.load("Vs.npy"),np.load("Fs.npy")))
cut=trimesh.load("cutter.ply"); cut=M(cut)
print("body",body.status(),"cut",cut.status())
ZC=330; XW=(708,3024); ZWC=318; RA=340; YIN=560
def cyl_y(xc,zc,r,y0,y1):
    c=Manifold.cylinder(y1-y0,r,r,128).rotate((-90,0,0)).translate((xc,y0,zc))
    return c
arches=Manifold.compose([]) if False else None
ar=[]
for xw in XW:
    ar.append(cyl_y(xw,ZWC,RA,YIN,1200)); ar.append(cyl_y(xw,ZWC,RA,-1200,-YIN))
arch=ar[0]
for a in ar[1:]: arch=arch+a
top=Manifold.cube((5000,3000,2000)).translate((-500,-1500,ZC))
ejes=Manifold.cylinder(1400,60,60,32).rotate((-90,0,0)).translate((XW[0],-700,315))+Manifold.cylinder(1400,60,60,32).rotate((-90,0,0)).translate((XW[1],-700,315))
import json
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from manifold3d import CrossSection
def prism(poly,eje,a,b):
    p=orient(Polygon(poly),1.0); m=CrossSection([list(p.exterior.coords)[:-1]]).extrude(b-a).translate((0,0,a))
    if eje=="z": return m
    return m.transform(np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float))  # (u,v,w)->(x=u,y=w,z=v)
ven=[]
for k,v in json.load(open("ventanas.json")).items():
    if v['eje']=='n':
        e1,e2,n,c=map(np.array,(v['e1'],v['e2'],v['n'],v['c']))
        m=prism(v['poly'],'z',v['dmin']-650,v['dmax']+400)
        A=np.c_[e1,e2,n,c]; ven.append(m.transform(A))
    elif v['lado']>0: ven.append(prism(v['poly'],'y',300,1500))
    else: ven.append(prism(v['poly'],'y',-1500,-300))
vent=ven[0]
for q in ven[1:]: vent=vent+q
from shapely.ops import unary_union
V_=json.load(open("ventanas.json"))
lat=unary_union([Polygon(V_[k]['poly']) for k in ('puerta_der','trasera_der','puerta_izq','trasera_izq')]).convex_hull.buffer(-40)
YR=520
hab=prism(list(lat.exterior.coords),'y',-YR,YR)
# que el habitáculo baje hasta el hueco de abajo
low=Polygon([(p[0],p[1]) for p in lat.exterior.coords])
hab=hab+(prism(list(lat.exterior.coords),'y',-YR,YR).translate((0,0,0)))
hab=hab+Manifold.cube((float(lat.bounds[2]-lat.bounds[0]),2*YR,200)).translate((lat.bounds[0],-YR,850))
open("hab.json","w").write(json.dumps(dict(poly=list(lat.exterior.coords),YR=YR)))
shell=(body^top)-cut-arch-ejes-vent-hab
print("shell",shell.status(),shell.num_tri(),shell.volume()/43**3,"cm3 print")
t=T(shell); t.merge_vertices()
ps=sorted(t.split(only_watertight=False),key=lambda p:-p.volume)
print("quito islas", [round(p.volume/43**3,2) for p in ps[1:]])
ps[0].export("shell_real.ply")
np.save("arch_params.npy",np.array([ZWC,RA,YIN]))
