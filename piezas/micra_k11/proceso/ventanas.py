# contornos suaves de las ventanillas (coordenadas reales) a partir de las máscaras del cristal
import numpy as np, json
from scipy import ndimage as nd
from skimage.morphology import convex_hull_image, disk, opening
from skimage import measure
from shapely.geometry import Polygon
def comp(name,i):
    lab=np.load(name+"_lab.npy"); dep=np.load(name+"_d.npy")
    m=opening(lab==i,disk(2)); hull=convex_hull_image(m)
    c=max(measure.find_contours(np.pad(hull,1).astype(float),0.5),key=len)-1
    d=dep[m&~np.isnan(dep)]
    return c,float(np.nanmin(d)),float(np.nanmax(d)),hull.shape
out={}
R=45  # radio de las esquinas (mm reales)
def suave(p,enco=5):  # enco: encoger un poco para dejar el marco negro
    return p.buffer(-enco-R).buffer(R).simplify(1.5)
for name,ids,lado in (("der",(2,3),1),("izq",(4,2),-1)):
    for i,k in zip(ids,("puerta","trasera")):
        c,dmin,dmax,(H,W)=comp(name,i)
        x=c[:,1]*5; z=(H-1-c[:,0])*5
        p=suave(Polygon(np.c_[x,z]).buffer(0),enco=-5)
        out[f"{k}_{'der' if lado>0 else 'izq'}"]=dict(eje="y",lado=lado,poly=list(p.exterior.coords),dmin=dmin,dmax=dmax)
for i,k,en in ((3,"parabrisas",-35),(4,"luneta",-45)):
    c,dmin,dmax,(H,W)=comp("arriba",i)
    x=c[:,1]*5; y=945-c[:,0]*5
    p=suave(Polygon(np.c_[x,y]).buffer(0),enco=en)
    out[k]=dict(eje="z",poly=list(p.exterior.coords),dmin=dmin,dmax=dmax)
for k,v in out.items(): print(k,np.round(Polygon(v['poly']).bounds),round(v['dmin']),round(v['dmax']))
json.dump(out,open("ventanas.json","w"))
