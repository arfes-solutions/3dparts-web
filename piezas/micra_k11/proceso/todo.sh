#!/bin/bash
# Regenera todas las piezas de la maqueta (tarda unos 15-20 min y necesita ~6 GB de RAM).
# pip install trimesh manifold3d shapely scikit-image scipy embreex fast-simplification matplotlib
set -e
cd "$(dirname "$0")"
python3 preparar.py      # modelo IA -> mm reales
python3 rayimg.py        # vistas planas con colores (para localizar los cristales)
python3 vox.py           # volumen macizo en vóxeles de 5 mm
python3 -c "import numpy as np; from scipy import ndimage as nd; d=np.load('vol.npz'); np.save('dist.npy',(nd.distance_transform_edt(d['vol'])*float(d['h'])).astype('float32'))"
python3 - <<'PY'
# máscaras de los cristales (color verdoso de la textura)
import numpy as np
from scipy import ndimage as nd
for k in ['der','izq','arriba','detras','delante']:
    c=np.load(k+"_c.npy").astype(int); R,G,B=c[...,0],c[...,1],c[...,2]
    g=(G-R>12)&(B-R>5); g=nd.binary_opening(g,iterations=1); g=nd.binary_closing(g,iterations=3); g=nd.binary_fill_holes(g)
    lab,n=nd.label(g); np.save(k+"_lab.npy",lab)
PY
python3 ventanas.py      # contornos de las ventanillas laterales
python3 ventanas2.py     # parabrisas y luneta en el plano del cristal
python3 suaviza.py       # alisa el marco de goma de las ventanillas
python3 bodyc.py         # bajos cerrados (para la base)
python3 cutter.py        # hueco interior abierto por abajo
python3 shell.py         # carrocería
python3 allowed.py       # espacio libre para el interior
python3 base.py          # base con interior
python3 rueda.py         # rueda
python3 montar.py        # ruedas colocadas (solo para ver)
python3 exportar.py      # STL/3MF a escala 1:43
python3 plantillas.py    # PDF de los cristales
