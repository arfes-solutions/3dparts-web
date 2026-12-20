import numpy as np, trimesh, shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from skimage import measure
from manifold3d import Manifold, Mesh, CrossSection, OpType
D=""
def M(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(m):
    me=m.to_mesh(); return trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts,process=False)
def cs(g):
    ps=[g] if g.geom_type=="Polygon" else list(g.geoms); c=[]
    for p in ps:
        p=orient(p,1.0); c+=[list(p.exterior.coords)[:-1]]+[list(i.coords)[:-1] for i in p.interiors]
    return CrossSection(c)
def caja(x0,x1,y0,y1,z0,z1): return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl_y(xc,zc,r,y0,y1,seg=96): return Manifold.cylinder(y1-y0,r,r,seg).rotate((-90,0,0)).translate((xc,y0,zc))
def U(ms): return Manifold.batch_boolean(ms,OpType.Add)
WALL=1.2*43; CL=0.25*43; ZC=330; ZB=200
XW=(708,3024); ZWC=318; RA=340; YIN=560
RW=315; ZW=RW; EJE=1.95*43
body=M(trimesh.Trimesh(np.load(D+"V.npy"),np.load(D+"F.npy")))
allowed=M(trimesh.load("allowed.ply"))
d=np.load("vol.npz"); h=float(d['h']); o=d['origin']
foot=np.load("foot.npy")
cont=max(measure.find_contours(np.pad(foot,1).astype(float),0.5),key=len)
pts=(cont-1)*h+o[:2]+h*.5
fp=Polygon(pts).buffer(0).simplify(3)
fp_in=fp.buffer(-CL).buffer(-20).buffer(20)
print("abertura",np.round(fp.bounds))
# arcos (los que se quitan a la carrocería) y arcos engordados (donde no puede entrar nada del chasis)
arch=U([cyl_y(x,ZWC,RA,s0,s1) for x in XW for s0,s1 in ((YIN,1200),(-1200,-YIN))])
archW=U([cyl_y(x,ZWC,RA+2*WALL+CL,s0,s1) for x in XW for s0,s1 in ((YIN-2*WALL-CL,1200),(-1200,-(YIN-2*WALL-CL)))])
# 1) bajos: la parte de abajo del coche, maciza, de ZB a ZC
bodyc=M(trimesh.load("bodyc.ply"))
bajos=((bodyc+body)^caja(-100,3900,-1200,1200,ZB,ZC))-arch
# 2) reborde que encaja dentro de la carrocería
lab=cs(fp_in).extrude(110).translate((0,0,ZC-1)) - cs(fp_in.buffer(-2.0*43)).extrude(130).translate((0,0,ZC-10))
lab=lab-archW
# 3) vigas de los ejes
vig=U([caja(x-75,x+75,-(YIN-2*WALL-CL),YIN-2*WALL-CL,ZB,ZW+90) for x in XW])
# 4) interior
zf=ZC
def rb(x0,x1,y0,y1,z0,z1,r=35):
    return Manifold.batch_hull([Manifold.sphere(r,16).translate((x,y,z)) for x in (x0+r,x1-r) for y in (y0+r,y1-r) for z in (z0+r,z1-r)])
inter=[]
# salpicadero (bajo el parabrisas)
inter.append(Manifold.batch_hull([caja(900,1120,-680,680,zf,860),rb(1100,1330,-660,660,620,840,40)]))
# guantera / consola central
inter.append(caja(1150,1720,-95,95,zf,560))
inter.append(Manifold.cylinder(170,22,18,16).translate((1520,0,560))+Manifold.sphere(45,16).translate((1520,0,735)))
# volante (conductor a la izquierda = y negativa? en coche europeo el volante va a la izquierda: y>0 mirando hacia delante)
def volante():
    R2=np.array([[0,0,1,0],[0,1,0,0],[-1,0,0,0]],float)
    aro=Manifold.cylinder(30,175,175,48).transform(R2)-Manifold.cylinder(40,138,138,48).translate((0,0,-5)).transform(R2)
    aro=aro+caja(-15,15,-140,140,-22,22)+caja(-15,15,-22,22,-140,0)+Manifold.cylinder(30,60,60,32).transform(R2).translate((-5,0,0))
    a=np.radians(-30); R=np.array([[np.cos(a),0,np.sin(a),0],[0,1,0,0],[-np.sin(a),0,np.cos(a),0]])
    return aro.transform(R)
YD=-360  # el lado del conductor
inter.append(volante().translate((1560,YD,850)))
inter.append(Manifold.batch_hull([caja(1300,1340,YD-30,YD+30,780,820),caja(1530,1570,YD-25,YD+25,830,870)]))
def asiento(xc,yc,ancho,alto=1120):
    cojin=rb(xc-270,xc+250,yc-ancho/2,yc+ancho/2,zf-40,590,45)
    resp=Manifold.batch_hull([rb(xc+170,xc+300,yc-ancho/2,yc+ancho/2,520,640,45),rb(xc+290,xc+410,yc-ancho/2+25,yc+ancho/2-25,alto-120,alto,45)])
    cab=rb(xc+320,xc+410,yc-115,yc+115,alto-60,alto+170,40)+caja(xc+345,xc+385,yc-60,yc+60,alto-80,alto-20)
    return cojin+resp+cab
inter.append(asiento(1900,-330,450)); inter.append(asiento(1900,330,450))
inter.append(rb(2500,2920,-640,640,zf-40,580,50))
inter.append(Manifold.batch_hull([rb(2840,2990,-620,620,500,640,45),rb(2950,3080,-600,600,940,1040,45)]))
# salpicadero con visera del cuadro delante del conductor
inter.append(rb(1180,1360,YD-200,YD+200,760,900,40))
interior=U(inter)
# límite: dentro del hueco con holgura y que pase por la abertura de abajo
import json
hb=json.load(open("hab.json")); from shapely.geometry import Polygon as P2
hp=P2(hb['poly']).buffer(-CL)
habm=cs(hp).extrude(2*(hb['YR']-CL)).translate((0,0,-(hb['YR']-CL))).transform(np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float))
habm=habm+caja(hp.bounds[0],hp.bounds[2],-(hb['YR']-CL),hb['YR']-CL,850,1060)
limite=((allowed^caja(-100,3900,-1200,1200,0,880))+habm)^cs(fp_in).extrude(1600).translate((0,0,ZC-5))
interior=(interior^limite)-archW
base=U([bajos,lab,vig,interior])
# agujeros de los ejes
base=base-U([cyl_y(x,ZW,EJE/2,-1200,1200,32) for x in XW])
print("base",base.status(),base.volume()/43**3)
t=T(base); t.merge_vertices()
ps=sorted(t.split(only_watertight=False),key=lambda p:-p.volume)
print("quito islas", [round(p.volume/43**3,2) for p in ps[1:]])
ps[0].export("base_real.ply")
