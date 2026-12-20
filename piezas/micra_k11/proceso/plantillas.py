import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
import shapely.affinity as A
E=43.0
v=json.load(open("ventanas.json"))
def pol(k):
    p=Polygon(v[k]['poly'])
    p=A.scale(p,1/E,1/E,origin=(0,0)).buffer(-0.1)
    return p
from shapely.geometry import box
def abajo_ancho(p):
    minx,miny,maxx,maxy=p.bounds; hh=(maxy-miny)*0.15
    wt=p.intersection(box(minx-1,maxy-hh,maxx+1,maxy+1)).bounds; wb=p.intersection(box(minx-1,miny-1,maxx+1,miny+hh)).bounds
    return A.scale(p,1,-1) if (wt[2]-wt[0])>(wb[2]-wb[0]) else p
piezas=[("Parabrisas",abajo_ancho(pol("parabrisas")),False),("Luneta trasera",abajo_ancho(pol("luneta")),False),
        ("Ventanilla puerta derecha",pol("puerta_der"),False),("Ventanilla puerta izquierda",A.scale(pol("puerta_izq"),-1,1),False),
        ("Ventanilla trasera derecha",pol("trasera_der"),False),("Ventanilla trasera izquierda",A.scale(pol("trasera_izq"),-1,1),False)]
fig=plt.figure(figsize=(210/25.4,297/25.4)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,210); ax.set_ylim(0,297); ax.axis("off")
ax.text(15,282,"Micra K11 1:43 · plantillas de los cristales",fontsize=13,weight="bold")
ax.text(15,275,"Imprime al 100 % (sin «ajustar a página») y comprueba que la regla mide 50 mm.",fontsize=8)
ax.text(15,270,"Recorta por dentro de la línea en plástico transparente (blíster) y encaja cada cristal en su hueco.",fontsize=8)
ax.plot([15,65],[262,262],"k-",lw=1); ax.plot([15,15],[260,264],"k-",lw=1); ax.plot([65,65],[260,264],"k-",lw=1); ax.text(15,256,"50 mm",fontsize=7)
x,y=20,240; rowh=0
for nombre,p,_ in piezas:
    minx,miny,maxx,maxy=p.bounds; w=maxx-minx; h=maxy-miny
    if x+w>195: x=20; y-=rowh+16; rowh=0
    q=A.translate(p,x-minx,y-maxy)
    xs,ys=q.exterior.xy; ax.plot(xs,ys,"k-",lw=0.35)
    ax.text(x,y+2.5,f"{nombre}",fontsize=6.5)
    x+=w+14; rowh=max(rowh,h)
fig.savefig("../../stl/micra/micra_k11_plantillas_cristales.pdf")
for n,p,_ in piezas: print(n,np.round(p.bounds,1), "tam", round(p.bounds[2]-p.bounds[0],1), "x", round(p.bounds[3]-p.bounds[1],1))
