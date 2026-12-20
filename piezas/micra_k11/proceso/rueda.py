import numpy as np, trimesh
from shapely.geometry import Polygon
from manifold3d import Manifold, CrossSection, OpType
def T(m):
    me=m.to_mesh(); return trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts,process=True)
def U(ms): return Manifold.batch_boolean(ms,OpType.Add)
R=315; A=170; RL=190; E=43
# neumático con flancos redondeados: perfil revolucionado
prof=[(RL-20,-A/2),(R-35,-A/2),(R-12,-A/2+12),(R,-A/2+40),(R,A/2-40),(R-12,A/2-12),(R-35,A/2),(RL-20,A/2)]
neum=CrossSection([prof]).revolve(128)   # revolve en torno a Y del plano XY -> eje Z? 
# CrossSection.revolve gira el perfil (x=radio, y=altura) alrededor del eje Z
cara=A/2-18     # la cara de la llanta queda un poco hundida respecto al neumático
llanta=Manifold.cylinder(A-36, RL, RL, 128).translate((0,0,-A/2+18))
# disco con 5 radios: hueco entre radios
hueco=[]
for i in range(5):
    a0=2*np.pi*i/5+np.radians(14); a1=a0+2*np.pi/5-np.radians(28)
    ang=np.linspace(a0,a1,20)
    ri,ro=70,RL-22
    pts=[(ri*np.cos(t),ri*np.sin(t)) for t in ang]+[(ro*np.cos(t),ro*np.sin(t)) for t in ang[::-1]]
    from shapely.geometry.polygon import orient
    p=orient(Polygon(pts).buffer(-12).buffer(12),1.0)
    hueco.append(CrossSection([list(p.exterior.coords)[:-1]]).extrude(60).translate((0,0,cara-45)))
r=neum+llanta-U(hueco)
# ceja de la llanta y buje
r=r-Manifold.cylinder(14,RL-8,RL-8,128).translate((0,0,cara-4))+Manifold.cylinder(18,RL-22,RL-22,128).translate((0,0,cara-18))-U(hueco)
r=r+Manifold.cylinder(22,62,55,48).translate((0,0,cara-14))
# 4 tuercas
for i in range(4):
    a=2*np.pi*i/4+np.pi/4
    r=r+Manifold.cylinder(14,13,11,16).translate((40*np.cos(a),40*np.sin(a),cara+4))
r=r-Manifold.cylinder(A+40,1.7*E/2,1.7*E/2,32).translate((0,0,-A/2-20))
print(r.status(), r.volume()/E**3)
t=T(r); t.export("rueda_real.ply")
