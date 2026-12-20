# parabrisas y luneta: contorno en el plano del cristal y corte perpendicular al cristal
import numpy as np, json
from scipy import ndimage as nd
from skimage.morphology import convex_hull_image, disk, opening
from skimage import measure
from shapely.geometry import Polygon
D=""
V=np.load(D+"V.npy"); F=np.load(D+"F.npy"); C=np.load(D+"C.npy")[:,:3].astype(int)
FC=C[F].mean(1); FCen=V[F].mean(1)
glass=(FC[:,1]-FC[:,0]>12)&(FC[:,2]-FC[:,0]>5)
out=json.load(open("ventanas.json"))
R=45
for k,sel,en in (("parabrisas",(FCen[:,0]>900)&(FCen[:,0]<1600)&(FCen[:,2]>880)&(np.abs(FCen[:,1])<640),15),
                 ("luneta",(FCen[:,0]>3050)&(FCen[:,2]>950)&(np.abs(FCen[:,1])<600),15)):
    P=FCen[glass&sel]
    c=P.mean(0); u,s,vt=np.linalg.svd(P-c); n=vt[2]
    if (n[2]<0): n=-n          # normal hacia fuera (arriba)
    e1=np.array([0,1.0,0]); e1-=n*np.dot(e1,n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
    q=np.c_[(P-c)@e1,(P-c)@e2]; dn=(P-c)@n
    # rasterizar en el plano, limpiar, envolvente convexa
    h=5; mn=q.min(0)-20; sh=((q.max(0)-mn)/h+40).astype(int)
    img=np.zeros(sh[::-1],bool); ij=((q-mn)/h).astype(int); img[ij[:,1],ij[:,0]]=True
    img=nd.binary_closing(img,iterations=3); img=nd.binary_fill_holes(img); img=opening(img,disk(2))
    lab,nl=nd.label(img); img=lab==(np.argmax(nd.sum(img,lab,range(1,nl+1)))+1)
    hull=convex_hull_image(img)
    cc=max(measure.find_contours(np.pad(hull,1).astype(float),0.5),key=len)-1
    pts=cc[:,::-1]*h+mn
    p=Polygon(pts).buffer(0).buffer(en-R).buffer(R).simplify(1.5)
    out[k]=dict(eje="n",poly=list(p.exterior.coords),c=c.tolist(),n=n.tolist(),e1=e1.tolist(),e2=e2.tolist(),dmin=float(dn.min()),dmax=float(dn.max()))
    print(k,"normal",np.round(n,3),"desv plano",round(dn.min()),round(dn.max()),"tam",np.round(p.bounds))
json.dump(out,open("ventanas.json","w"))
