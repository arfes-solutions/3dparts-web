"""Generador paramétrico de las piezas (Arfes 3D). Requiere: trimesh, manifold3d, shapely, matplotlib."""
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, FillRule
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import os

OUT = os.path.join(os.path.dirname(__file__), "stl")
os.makedirs(OUT, exist_ok=True)

# ---------- utilidades ----------
def rr(w, h, r):
    """Rectángulo redondeado centrado (CrossSection)."""
    r = max(min(r, w / 2 - 0.01, h / 2 - 0.01), 0.01)
    return CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, JoinType.Round, circular_segments=48)

def shp2cs(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    contours = []
    for p in polys:
        contours.append(list(p.exterior.coords)[:-1])
        for i in p.interiors:
            contours.append(list(i.coords)[:-1])
    return CrossSection(contours, FillRule.EvenOdd)

def slab(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))

def frustum(cs0, z0, cs1, z1):
    """Envolvente convexa entre dos secciones convexas."""
    a = cs0.extrude(0.001).translate((0, 0, z0))
    b = cs1.extrude(0.001).translate((0, 0, z1 - 0.001))
    return Manifold.batch_hull([a, b])

def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)

def save(m, name):
    t = to_tm(m)
    # apoyar en la cama y centrar
    t.apply_translation([-t.bounds[:, 0].mean(), -t.bounds[:, 1].mean(), -t.bounds[0, 2]])
    t.export(os.path.join(OUT, name + ".stl"))
    return t

# ---------- 1. Expositor escalonado (se imprime de lado, sin soportes) ----------
def expositor(steps=3, depth=60, rise=35, width=160, wall=2.0):
    D = steps * depth
    pts = [(0, 0), (D, 0), (D, steps * rise)]
    for i in range(steps - 1, 0, -1):
        pts += [(i * depth, (i + 1) * rise), (i * depth, i * rise)]
    pts += [(0, rise)]
    outer = Polygon(pts)
    inner = outer.buffer(-wall, join_style=2)
    ribs = unary_union([sbox(i * depth - wall / 2, -1, i * depth + wall / 2, steps * rise + 1) for i in range(1, steps)])
    cav = inner.difference(ribs)
    profile = outer.difference(cav)
    body = shp2cs(profile).extrude(width)
    # tapas laterales: placa de 2 mm + tacos que encajan a presión en las cámaras
    plug = cav.buffer(-0.15, join_style=2)
    plug = plug.difference(plug.buffer(-1.6, join_style=2))  # solo un reborde, no macizo
    tapa = shp2cs(outer).extrude(2.0) + shp2cs(plug).extrude(6.0).translate((0, 0, 2.0))
    tapa_espejo = tapa.mirror((1, 0, 0))
    return body, tapa, tapa_espejo

# ---------- 2. Soporte de pared para mando (se imprime de lado) ----------
def soporte_mando(width=32):
    plate = Polygon([(0, 0), (5, 0), (5, 96), (0, 96)])
    arm = Polygon([(5, 60), (60, 60), (60, 80), (52, 80), (52, 68), (5, 68)])
    gusset = Polygon([(5, 28), (5, 60), (42, 60)])
    prof = unary_union([plate, arm, gusset]).buffer(0.6, join_style=1).buffer(-0.6, join_style=1)
    body = shp2cs(prof).extrude(width)
    holes = []
    for y in (12, 88):
        shaft = Manifold.cylinder(20, 2.25, 2.25, 32).rotate((0, 90, 0)).translate((-5, y, width / 2))
        csk = Manifold.cylinder(2.6, 2.25, 4.9, 32).rotate((0, 90, 0)).translate((2.41, y, width / 2))
        cap = Manifold.cylinder(20, 4.9, 4.9, 32).rotate((0, 90, 0)).translate((5.0, y, width / 2))
        holes += [shaft, csk, cap]
    # el "cap" no debe cortar el brazo: solo afecta a la cara del panel en y=12 / y=88 (zona libre)
    return body - Manifold.batch_boolean(holes, __import__("manifold3d").OpType.Add)

# ---------- 3. Letrero luminoso (3 piezas) ----------
FONT = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

def texto_stencil(text, max_w, max_h, bridge=1.8):
    tp = TextPath((0, 0), text, size=100, prop=FONT)
    geom = None
    for poly in tp.to_polygons():
        if len(poly) < 3:
            continue
        p = Polygon(poly).buffer(0)
        geom = p if geom is None else geom.symmetric_difference(p)
    minx, miny, maxx, maxy = geom.bounds
    s = min(max_w / (maxx - minx), max_h / (maxy - miny))
    from shapely import affinity
    geom = affinity.translate(geom, -(minx + maxx) / 2, -(miny + maxy) / 2)
    geom = affinity.scale(geom, s, s, origin=(0, 0))
    # puentes tipo stencil para que los "ojos" de las letras (O, A, P...) no se caigan
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    cuts = []
    for p in polys:
        for hole in p.interiors:
            hp = Polygon(hole)
            c = hp.representative_point()
            b = p.bounds
            cuts.append(sbox(c.x - bridge / 2, b[1] - 1, c.x + bridge / 2, b[3] + 1))
    if cuts:
        geom = geom.difference(unary_union(cuts))
    return geom

def letrero(text="PLAY", W=200, H=80, D=30, wall=2.4, front=2.0, r=6, clr=0.2):
    iw, ih = W - 2 * wall, H - 2 * wall
    letters = texto_stencil(text, W - 30, H - 26)
    # la cara vista es la que apoya en la cama (z=0): el texto se corta en espejo para leerse bien desde fuera
    from shapely import affinity as _aff
    cut = _aff.scale(letters, -1, 1, origin=(0, 0))
    frente = slab(rr(W, H, r), 0, D) - slab(rr(iw, ih, r - wall), front, D + 1) - slab(shp2cs(cut), -1, front + 1)
    difusor = slab(rr(iw - 2 * clr, ih - 2 * clr, r - wall), 0, 1.2)
    # tapa trasera con reborde que encaja a presión, agujero de cable y 2 ojales para colgar
    rim_o = rr(iw - 2 * clr, ih - 2 * clr, r - wall)
    rim_i = rr(iw - 2 * clr - 4, ih - 2 * clr - 4, max(r - wall - 2, 0.5))
    trasera = slab(rr(W, H, r), 0, 2.4) + slab(rim_o, 2.4, 8.4) - slab(rim_i, 2.4, 9)
    cable = Manifold.cylinder(10, 3.2, 3.2, 32).translate((W / 2 - 22, -H / 2 + 12, -1))
    cut = [cable]
    for x in (-W / 2 + 40, W / 2 - 40):
        cut.append(Manifold.cylinder(10, 4.6, 4.6, 32).translate((x, 12, -1)))
        cut.append(slab(rr(4.6, 9, 2.29), -1, 9).translate((x, 16.5, 0)))
    for c in cut:
        trasera = trasera - c
    return frente, difusor, trasera, letters

# ---------- 4. Gridfinity (estándar abierto: rejilla 42 mm, unidad de altura 7 mm) ----------
def gf_pie():
    s0 = rr(35.6, 35.6, 0.8)
    s1 = rr(37.2, 37.2, 1.6)
    s2 = rr(41.5, 41.5, 3.75)
    return frustum(s0, 0, s1, 0.8) + slab(s1, 0.8, 2.6) + frustum(s1, 2.6, s2, 4.75)

def gf_caja(nx, ny, nh, wall=1.2, floor_z=7.0):
    H = nh * 7.0
    W, L = nx * 42 - 0.5, ny * 42 - 0.5
    feet = [gf_pie().translate(((i - (nx - 1) / 2) * 42, (j - (ny - 1) / 2) * 42, 0)) for i in range(nx) for j in range(ny)]
    body = slab(rr(W, L, 3.75), 4.75, H)
    m = Manifold.batch_boolean(feet + [body], __import__("manifold3d").OpType.Add)
    return m - slab(rr(W - 2 * wall, L - 2 * wall, 3.75 - wall), floor_z, H + 1)

def gf_base(nx, ny):
    T = 4.65
    plate = slab(rr(nx * 42, ny * 42, 4), 0, T)
    p0 = rr(36.3, 36.3, 1.15)
    p1 = rr(37.7, 37.7, 1.85)
    p2 = rr(42.0, 42.0, 4.0)
    pocket = (frustum(p0, -0.01, p1, 0.7) + slab(p1, 0.7, 2.5) + frustum(p1, 2.5, p2, T + 0.001)
              + slab(p0, -1, 0.01) + slab(p2, T, T + 1))
    pockets = [pocket.translate(((i - (nx - 1) / 2) * 42, (j - (ny - 1) / 2) * 42, 0)) for i in range(nx) for j in range(ny)]
    return plate - Manifold.batch_boolean(pockets, __import__("manifold3d").OpType.Add)

if __name__ == "__main__":
    res = {}
    eb, et1, et2 = expositor()
    res["expositor_1_cuerpo"] = save(eb, "expositor_1_cuerpo")
    res["expositor_2_tapa_izquierda"] = save(et1, "expositor_2_tapa_izquierda")
    res["expositor_3_tapa_derecha"] = save(et2, "expositor_3_tapa_derecha")
    res["soporte_pared_mando"] = save(soporte_mando(), "soporte_pared_mando")
    f, d, t, _ = letrero()
    res["letrero_PLAY_1_frente_NEGRO"] = save(f, "letrero_PLAY_1_frente_NEGRO")
    res["letrero_PLAY_2_difusor_BLANCO"] = save(d, "letrero_PLAY_2_difusor_BLANCO")
    res["letrero_PLAY_3_trasera_NEGRO"] = save(t, "letrero_PLAY_3_trasera_NEGRO")
    res["gridfinity_base_4x4"] = save(gf_base(4, 4), "gridfinity_base_4x4")
    res["gridfinity_caja_1x1x6"] = save(gf_caja(1, 1, 6), "gridfinity_caja_1x1x6")
    res["gridfinity_caja_2x1x6"] = save(gf_caja(2, 1, 6), "gridfinity_caja_2x1x6")
    res["gridfinity_caja_2x2x3"] = save(gf_caja(2, 2, 3), "gridfinity_caja_2x2x3")
    for k, t in res.items():
        ext = t.extents
        print(f"{k:36s} {ext[0]:6.1f} x {ext[1]:6.1f} x {ext[2]:6.1f} mm  estanco={t.is_watertight}  vol={t.volume/1000:6.1f} cm3  ~{t.volume/1000*1.24:5.0f} g PLA(macizo)")
