"""Genera site/assets/models.js con la geometría compacta (Int16 + índices) de las piezas, en Y-up."""
import sys, os, base64, json, numpy as np, trimesh
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "piezas"))
import geo
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = os.path.join(ROOT, "site", "assets", "models.js")
TTF = os.path.join(ROOT, "tools", "Unbounded-800.ttf")
if not os.path.exists(TTF):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(os.path.join(ROOT, "site", "assets", "fonts", "unbounded.woff2"))
    g = instancer.instantiateVariableFont(f, {"wght": 800}); g.flavor = None; g.save(TTF)
os.makedirs(os.path.dirname(OUT), exist_ok=True)

def tm(m):
    return geo.to_tm(m) if not isinstance(m, trimesh.Trimesh) else m

def yup(t):
    t = t.copy()
    v = t.vertices.copy()
    t.vertices = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    return t

def place(t):
    """centrar en x/z y apoyar en y=0"""
    t = t.copy(); b = t.bounds
    t.apply_translation([-(b[0][0] + b[1][0]) / 2, -b[0][1], -(b[0][2] + b[1][2]) / 2]); return t

def pack(t):
    t = t.copy(); t.merge_vertices()
    v = t.vertices.astype(np.float64); f = t.faces.astype(np.uint32)
    lo = v.min(0); hi = v.max(0); sc = (hi - lo).max() / 65000.0
    q = np.round((v - lo) / sc - 32500).astype(np.int16)
    idx = f.astype(np.uint16) if len(v) < 65535 else f
    return {"p": base64.b64encode(q.tobytes()).decode(), "o": lo.tolist(), "s": sc,
            "i": base64.b64encode(idx.tobytes()).decode(), "i32": bool(len(v) >= 65535),
            "nv": int(len(v)), "nf": int(len(f)), "size": (hi - lo).tolist()}

models = {}
def add(name, t):
    t = place(t); models[name] = pack(t)
    print(f"{name:14s} tris={len(t.faces):6d} size={np.round(t.extents,1)}")

# logo 3DPARTS en Unbounded 800
font = FontProperties(fname=TTF)
tp = TextPath((0, 0), "3DPARTS", size=100, prop=font)
geom = None
for poly in tp.to_polygons():
    if len(poly) < 3: continue
    p = Polygon(poly).buffer(0)
    geom = p if geom is None else geom.symmetric_difference(p)
minx, miny, maxx, maxy = geom.bounds
s = 200 / (maxx - minx)
geom = affinity.scale(affinity.translate(geom, -minx, -miny), s, s, origin=(0, 0)).simplify(0.08)
logo = geo.to_tm(geo.shp2cs(geom).extrude(14))          # texto en XY, extruido en Z
logo = logo.copy(); v = logo.vertices.copy(); logo.vertices = np.stack([v[:, 0], v[:, 1], v[:, 2]], 1)
# de pie: texto en XY (x ancho, y alto) -> Y-up directo, grosor en z
add("logo", logo)

# expositor montado, en posición de uso (perfil en XZ)
body, tapa, _ = geo.expositor()
t1 = tapa.translate((0, 0, -2.0)); t2 = tapa.mirror((0, 0, 1)).translate((0, 0, 162.0))
exp = trimesh.util.concatenate([tm(body), tm(t1), tm(t2)])
exp.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # perfil (x,y)->(x,z)
add("expositor", yup(exp))

# soporte mando en posición de uso (pared en x=0)
s_ = tm(geo.soporte_mando()); s_.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
add("soporte", yup(s_))

# letrero: frente tal como se imprime (cara con letras abajo), difusor y trasera
f, d, b, letters = geo.letrero("3DPARTS")
add("letrero_f", yup(tm(f)))
add("letrero_d", yup(tm(d)))
add("letrero_b", yup(tm(b)))
# plano emisivo con la forma de las letras (para el brillo)
add("letrero_glow", yup(tm(geo.shp2cs(affinity.scale(letters, -1, 1, origin=(0, 0))).extrude(0.6))))

# gridfinity
add("gf_base", yup(tm(geo.gf_base(4, 4))))
add("gf_1x1", yup(tm(geo.gf_caja(1, 1, 6))))
add("gf_2x1", yup(tm(geo.gf_caja(2, 1, 6))))
add("gf_2x2", yup(tm(geo.gf_caja(2, 2, 3))))

# engranaje roto (original) y nuevo
def gear(n=20, r=34, t=5.5, hole=7):
    ang = np.linspace(0, 2 * np.pi, n * 4, endpoint=False)
    pts = [((r + (t if (i % 4) in (1, 2) else 0)) * np.cos(a), (r + (t if (i % 4) in (1, 2) else 0)) * np.sin(a)) for i, a in enumerate(ang)]
    g = Polygon(pts)
    g = g.difference(Point(0, 0).buffer(hole, 48)).difference(sbox(-1.8, hole - 1, 1.8, hole + 2.2))
    for k in range(5):
        a = k * 2 * np.pi / 5 + 0.3
        g = g.difference(Point(20 * np.cos(a), 20 * np.sin(a)).buffer(6.5, 32))
    return g
g = gear()
crack = Polygon([(0, 0), (60, 18), (60, 60), (8, 60)])
roto = g.difference(crack)
add("gear_roto", yup(tm(geo.shp2cs(roto).extrude(10))))
add("gear_nuevo", yup(tm(geo.shp2cs(g).extrude(10))))

js = "export const MODELS = " + json.dumps(models, separators=(",", ":")) + ";\n"
open(OUT, "w").write(js)
print("models.js", round(len(js) / 1024), "KB")
