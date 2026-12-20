"""Maqueta Nissan Micra K11 de 3 puertas (fase 2, 1998-2000), escala 1:43.

Se modela en milímetros reales del coche y se escala al final.
Ejes: x = largo (0 = parachoques delantero, hacia atrás), y = ancho (centrado), z = alto (0 = suelo).
"""
import os, sys, json
import numpy as np, trimesh
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Polygon, Point, box as sbox
import shapely, shapely.affinity
from manifold3d import Manifold, Mesh

ESCALA = 43
OUT = os.path.join(os.path.dirname(__file__), "stl", "micra")

# ---------------- medidas reales (mm) ----------------
L = 3720          # largo
WB = 2360         # batalla
XF = 715          # eje delantero (voladizo delantero)
XR = XF + WB      # eje trasero
R_RUEDA = 287     # radio rueda (165/65 R14 aprox.)
ANCHO_RUEDA = 165
RL = 178          # radio de la llanta (14")
VIA = 1360        # vía (centro a centro de neumático)

def curva(pts):
    x, y = np.array(pts, float).T
    return PchipInterpolator(x, y)

# Perfil superior (capó → parabrisas → techo → luneta → portón)
Z_TOP = curva([(0, 545), (10, 620), (22, 690), (45, 742), (100, 772), (300, 805), (600, 850), (850, 890),
               (1000, 985), (1200, 1125), (1400, 1262), (1560, 1355), (1700, 1405), (1850, 1430), (2350, 1442),
               (2900, 1425), (3120, 1390), (3280, 1310), (3420, 1180), (3545, 1015),
               (3610, 965), (3640, 905), (3656, 790), (3664, 640), (3670, 572), (3690, 566), (3710, 545), (3720, 480)])
# Línea de cintura (donde empiezan las ventanillas)
def Z_BELT(x):
    return np.minimum(Z_TOP(x), 925 + 0.02 * (np.asarray(x) - 850))
# Bajos
Z_BOT = curva([(0, 290), (60, 215), (500, 195), (3200, 205), (3620, 225), (3720, 320)])
# Semiancho de la carrocería
HW = curva([(0, 540), (35, 650), (150, 728), (400, 778), (700, 792), (3000, 792),
            (3420, 788), (3560, 775), (3640, 750), (3690, 715), (3720, 650)])
# Semiancho arriba (bordes del capó / techo)
HWT = curva([(0, 420), (200, 620), (850, 690), (1000, 655), (1400, 605), (1720, 585),
             (3000, 580), (3300, 600), (3560, 650), (3700, 600), (3720, 520)])


def seccion(x, inset=0.0, n=160, abierto=False):
    """Contorno (y, z) de la sección en x, muestreado en n ángulos fijos (para poder unir secciones)."""
    zt, zb, zbelt = float(Z_TOP(x)), float(Z_BOT(x)), float(Z_BELT(x))
    hw, hwt = float(HW(x)), float(HWT(x))
    hwt = min(hwt, hw - 10)
    zm = (zb + zbelt) / 2
    crown = 30 if zt - zbelt > 40 else 22
    def bez(p0, p1, p2, n=14):
        t = np.linspace(0, 1, n)[:, None]
        return list(map(tuple, (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)))
    # medio contorno y >= 0, de abajo (centro) a arriba (centro)
    half = bez((0, zb), (hw - 10, zb), (hw, zb + 160))
    half += [(hw, zm), (hw - 5, zbelt - 40)]
    if zt - zbelt > 5:
        # cristal lateral inclinado hacia dentro (tumblehome) y borde de techo redondeado
        top = bez((hw - 18, zbelt), (hwt + 0.25 * (hw - hwt), zt - 0.15 * (zt - zbelt)), (hwt * 0.8, zt + crown * 0.4), 12)
        half += top
    else:
        half += bez((hw - 5, zt - 90), (hw - 12, zt + 5), (hwt * 0.8, zt + crown * 0.4), 10)
    for t in np.linspace(0.7, 0.0, 8):
        half.append((hwt * t, zt + crown * (1 - (t / 0.8) ** 2 * 0.6)))
    pts = half + [(-y, z) for y, z in reversed(half[1:-1])]
    poly = Polygon(pts).buffer(-30, join_style=1).buffer(30, join_style=1, resolution=8)
    if inset:
        poly = poly.buffer(-inset, join_style=1, resolution=8)
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda p: p.area)
    if abierto:
        # hueco abierto por abajo: paredes rectas hasta debajo del suelo
        zmid = (zb + zt) / 2
        bajo = poly.intersection(sbox(-3000, zb - 1000, 3000, zmid))
        w = max(abs(bajo.bounds[0]), abs(bajo.bounds[2])) if not bajo.is_empty else hw - inset
        poly = poly.union(sbox(-w, zb - 400, w, zmid))
    c = np.array([0.0, (zb + zt) / 2])
    b = np.array(poly.segmentize(8).exterior.coords)
    d = b - c
    ang = np.arctan2(d[:, 1], d[:, 0]); rad = np.hypot(d[:, 0], d[:, 1])
    o = np.argsort(ang); ang, rad = ang[o], rad[o]
    ang = np.concatenate([ang - 2 * np.pi, ang, ang + 2 * np.pi]); rad = np.tile(rad, 3)
    a = np.linspace(-np.pi / 2, 1.5 * np.pi, n, endpoint=False)
    rr = np.interp(a, ang, rad)
    return np.stack([c[0] + rr * np.cos(a), c[1] + rr * np.sin(a)], 1)


def loft(xs, inset=0.0, n=160, abierto=False):
    rings = [seccion(x, inset, n, abierto) for x in xs]
    V = []
    for x, r in zip(xs, rings):
        V += [(x, y, z) for y, z in r]
    V = np.array(V)
    F = []
    k = len(xs)
    for i in range(k - 1):
        for j in range(n):
            a = i * n + j; b = i * n + (j + 1) % n
            c = (i + 1) * n + j; d = (i + 1) * n + (j + 1) % n
            F += [(a, c, b), (b, c, d)]
    # tapas: abanico desde el centro
    ci0 = len(V); V = np.vstack([V, [xs[0], *rings[0].mean(0)]])
    ci1 = len(V); V = np.vstack([V, [xs[-1], *rings[-1].mean(0)]])
    for j in range(n):
        F.append((ci0, j, (j + 1) % n))
        F.append((ci1, (k - 1) * n + (j + 1) % n, (k - 1) * n + j))
    t = trimesh.Trimesh(V, np.array(F), process=True)
    if t.volume < 0:
        t.invert()
    return t


def to_manifold(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))

def to_tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=True)


# ---------------- utilidades de modelado ----------------
from manifold3d import CrossSection, OpType  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402
from shapely.geometry import LineString, MultiPolygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

T = 1.2 * ESCALA        # grosor de la carrocería (1,2 mm impreso)
Z_CORTE = 330           # la carrocería empieza aquí; por debajo va el chasis
GRABADO = 0.45 * ESCALA  # profundidad de las líneas grabadas
LINEA = 0.35 * ESCALA    # ancho de las líneas grabadas


def cs(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    cont = []
    for p in polys:
        p = orient(p, 1.0)
        cont.append(list(p.exterior.coords)[:-1])
        cont += [list(i.coords)[:-1] for i in p.interiors]
    return CrossSection(cont)


def prisma(geom, eje, a, b):
    """Extruye un polígono 2D a lo largo de un eje.
    eje 'y': polígono en (x, z), de y=a a y=b.  eje 'z': polígono en (x, y).  eje 'x': polígono en (y, z)."""
    a, b = min(a, b), max(a, b)
    m = cs(geom).extrude(b - a).translate((0, 0, a))
    if eje == "z":
        return m
    if eje == "y":   # (u,v,w) -> (x=u, y=w, z=v)
        return m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float))
    if eje == "x":   # (u,v,w) -> (x=w, y=u, z=v)
        return m.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def caja(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cilindro_y(xc, zc, r, y0, y1, seg=72):
    return Manifold.cylinder(y1 - y0, r, r, seg).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float)).translate((xc, y0, zc))


def linea(pts, ancho=LINEA):
    return LineString(pts).buffer(ancho / 2, cap_style=2, join_style=2)


def union(ms):
    ms = [m for m in ms if m is not None]
    return Manifold.batch_boolean(ms, OpType.Add) if ms else Manifold()


# ---------------- carrocería ----------------
def lofts():
    xs = np.arange(0, L + 1e-6, 12.0)
    ext = to_manifold(loft(xs))
    xi = np.arange(T * 0.6, L - T * 0.6 + 1e-6, 12.0)
    inn = to_manifold(loft(xi, inset=T, abierto=True))
    piel = ext - to_manifold(loft(xs[1:-1], inset=GRABADO))
    return ext, inn, piel


def pasos_rueda():
    out = []
    for x in (XF, XR):
        for s in (-1, 1):
            y0, y1 = (VIA / 2 - 160, 900) if s > 0 else (-900, -(VIA / 2 - 160))
            out.append(cilindro_y(x, R_RUEDA, 322, y0, y1))
    return union(out)


def ventanillas():
    """Cortadores de las ventanillas (huecos que atraviesan la carrocería)."""
    zb = lambda x: float(Z_BELT(x))
    zt = lambda x: float(Z_TOP(x))
    hwt = lambda x: float(HWT(x))
    # parabrisas: visto desde arriba, entre pilares A
    xa, xb = 905, 1640
    pts = [(xa, -(hwt(xa) - 95)), (xb, -(hwt(xb) - 80)), (xb, hwt(xb) - 80), (xa, hwt(xa) - 95)]
    pa = Polygon(pts).buffer(-40, join_style=1).buffer(40, join_style=1)
    parab = prisma(pa, "z", 880, 1500)
    # luneta trasera
    xa, xb = 3150, 3530
    pts = [(xa, -(hwt(xa) - 70)), (xb, -(hwt(xb) - 75)), (xb, hwt(xb) - 75), (xa, hwt(xa) - 70)]
    pl = Polygon(pts).buffer(-60, join_style=1).buffer(60, join_style=1)
    luneta = prisma(pl, "z", 980, 1500)
    # laterales (puerta y ventanilla trasera fija), vistos de lado
    def techo(x, d):
        return zt(x) - d
    puerta = [(1075, zb(1075) + 22)]
    for x in np.linspace(1075, 1720, 10):          # sigue el pilar A
        puerta.append((x, min(techo(x, 62), zb(1075) + 22 + (x - 1075) * 0.64)))
    puerta += [(x, techo(x, 62)) for x in np.linspace(1720, 2395, 8)]
    puerta += [(2395, zb(2395) + 22)]
    pp = Polygon(puerta).buffer(-35, join_style=1).buffer(35, join_style=1)
    cuarto = [(2505, zb(2505) + 22), (2505, techo(2505, 62))]
    cuarto += [(x, techo(x, 62)) for x in np.linspace(2505, 3010, 6)]
    cuarto += [(3150, techo(3150, 120)), (3320, zb(3320) + 30)]
    pc = Polygon(cuarto).buffer(-60, join_style=1).buffer(60, join_style=1)
    lado = prisma(unary_union([pp, pc]), "y", -900, 900)
    return union([parab, luneta, lado]), (pa, pl, pp, pc)


def grabados():
    """Líneas de puertas, capó, portón, faros, rejilla y pilotos (se restan de la piel)."""
    g = []
    zb = lambda x: float(Z_BELT(x))
    # --- puerta (vista lateral)
    puerta = [(1060, 300), (1048, 700), (1075, zb(1075) - 5)]
    g.append(prisma(linea(puerta), "y", -900, 900))
    g.append(prisma(linea([(2445, 300), (2450, zb(2450) + 5), (2440, float(Z_TOP(2440)) - 60)]), "y", -900, 900))
    g.append(prisma(linea([(1060, 300), (2445, 300)]), "y", -900, 900))
    # manetas
    g.append(prisma(sbox(2230, 905, 2360, 935), "y", -900, 900))
    # --- capó (visto desde arriba): bordes laterales y delantero
    hw = lambda x: float(HWT(x))
    for s in (-1, 1):
        g.append(prisma(linea([(95, s * (hw(95) - 25)), (500, s * (hw(500) + 15)), (870, s * (hw(870) + 30))]), "z", 600, 1000))
    g.append(prisma(linea([(870, -(hw(870) + 30)), (870, hw(870) + 30)]), "z", 860, 940))
    # --- portón trasero (visto desde atrás y de lado)
    for s in (-1, 1):
        g.append(prisma(linea([(3600, 560), (3535, 1000), (3440, 1180), (3330, 1300)]), "y", s * 560, s * 900))
    g.append(prisma(linea([(-640, 560), (640, 560)]), "x", 3500, 3800))
    # --- parachoques: línea de unión con la chapa
    g.append(prisma(linea([(-700, 560), (700, 560)]), "x", -50, 150))
    for s in (-1, 1):
        g.append(prisma(linea([(20, 560), (180, 560), (330, 545)]), "y", s * 600, s * 900))
        g.append(prisma(linea([(3720, 560), (3560, 560), (3400, 545)]), "y", s * 600, s * 900))
    return union(g)


def faros_y_pilotos(por_color=False):
    """Huecos poco profundos para pintar: faros, rejilla, rejilla inferior, pilotos, tira del portón."""
    faros, negro, rojo = [], [], []
    # faros: redondeados, en las esquinas delanteras (vistos de frente)
    for s in (-1, 1):
        faro = Point(s * 455, 675).buffer(1, resolution=32)
        faro = shapely.affinity.scale(faro, 150, 82)
        faro = shapely.affinity.rotate(faro, -s * 6)
        faros.append(prisma(faro, "x", -50, 250))
    # rejilla: óvalo entre los faros con dos lamas (sin logo)
    rej = shapely.affinity.scale(Point(0, 672).buffer(1, resolution=32), 265, 52)
    lamas = unary_union([sbox(-400, 666, 400, 680), sbox(-55, 600, 55, 740)])
    negro.append(prisma(rej.difference(lamas), "x", -50, 160))
    # toma de aire inferior del parachoques (con dos lamas)
    rej = sbox(-480, 270, 480, 385).buffer(-45, join_style=1).buffer(45, join_style=1)
    lamas = unary_union([sbox(-500, z, 500, z + 18) for z in (300, 340)])
    negro.append(prisma(rej.difference(lamas), "x", -50, 120))
    # pilotos traseros: verticales en las esquinas del portón
    for s in (-1, 1):
        pil = Polygon([(s * 600, 600), (s * 770, 600), (s * 755, 910), (s * 610, 935)])
        rojo.append(prisma(pil.buffer(-30, join_style=1).buffer(30, join_style=1), "x", 3500, 3800))
    # tira negra del portón (encima de la matrícula)
    negro.append(prisma(sbox(-330, 800, 330, 870).buffer(-34, join_style=1).buffer(34, join_style=1), "x", 3500, 3800))
    naranja = [prisma(shapely.affinity.scale(Point(870, 770).buffer(1, resolution=16), 26, 18), "y", -900, 900)]
    if por_color:
        return union(faros), union(negro), union(rojo), union(naranja)
    return union(faros + negro + rojo + naranja)


def retrovisores():
    out = []
    for s in (-1, 1):
        hw = float(HW(1150)) - 25
        pie = caja(1130, 1215, s * hw - 25, s * hw + 25, 945, 1000)
        carcasa = Manifold.sphere(1, 24).scale((62, 75, 50)).translate((1175, s * (hw + 85), 1000))
        out.append(Manifold.batch_hull([pie, carcasa]))
    return union(out)


def carroceria(ext, inn, piel):
    huecos, _ = ventanillas()
    capa = (piel ^ union([grabados(), faros_y_pilotos()]))
    cuerpo = (ext - inn) + retrovisores()
    cuerpo = cuerpo - huecos - capa - pasos_rueda()
    return cuerpo ^ caja(-100, L + 100, -1200, 1200, Z_CORTE, 2000)


# ---------------- chasis + interior ----------------
HOLGURA = 0.15 * ESCALA
EJE_D = 1.95 * ESCALA       # agujero para eje de filamento de 1,75 mm


def chasis_interior(ext, inn):
    # suelo: la parte de abajo de la carrocería exterior, plana por debajo
    suelo = ext ^ caja(-100, L + 100, -1200, 1200, 195, Z_CORTE)
    # reborde que encaja dentro de la carrocería
    xi = np.arange(T, L - T + 1e-6, 12.0)
    hueco = to_manifold(loft(xi, inset=T + HOLGURA, abierto=True))
    enc = (hueco ^ caja(-100, L + 100, -1200, 1200, Z_CORTE - 1, Z_CORTE + 60))
    enc = enc - to_manifold(loft(xi, inset=T + HOLGURA + 50, abierto=True))
    # vigas de los ejes con agujero pasante
    vigas = []
    for x in (XF, XR):
        hw_in = float(HW(x)) - T - HOLGURA
        vigas.append(caja(x - 70, x + 70, -(VIA / 2 - 110), VIA / 2 - 110, 200, R_RUEDA + 70))
    piezas = suelo + enc + union(vigas)
    # interior: salpicadero, asientos, consola, volante (conductor a la izquierda = y negativa)
    zf = Z_CORTE
    inter = []
    hwi = lambda x: float(HW(x)) - T - HOLGURA - 15
    # salpicadero
    dash = Manifold.batch_hull([caja(950, 1080, -hwi(1000), hwi(1000), zf, 930),
                                caja(1100, 1330, -hwi(1250) + 20, hwi(1250) - 20, 700, 880)])
    inter.append(dash)
    # volante
    vol = Manifold.cylinder(28, 175, 175, 48).transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], float))
    aro = vol - Manifold.cylinder(40, 135, 135, 48).translate((0, 0, -5)).transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], float))
    aro = aro + caja(-14, 14, -150, 150, -25, 25) + caja(-14, 14, -25, 25, -150, 0)
    rot = np.radians(-28)
    R = np.array([[np.cos(rot), 0, np.sin(rot), 0], [0, 1, 0, 0], [-np.sin(rot), 0, np.cos(rot), 0]])
    inter.append(aro.transform(R).translate((1420, -350, 930)))
    inter.append(Manifold.batch_hull([caja(1300, 1340, -380, -320, 840, 880), caja(1400, 1440, -370, -330, 900, 940)]))  # columna
    # asientos delanteros
    def asiento(xc, yc, ancho, alto_resp=1180):
        cojin = Manifold.batch_hull([caja(xc - 260, xc + 240, yc - ancho / 2, yc + ancho / 2, zf, 560),
                                     caja(xc - 230, xc + 230, yc - ancho / 2 + 20, yc + ancho / 2 - 20, 560, 600)])
        resp = Manifold.batch_hull([caja(xc + 170, xc + 290, yc - ancho / 2 + 10, yc + ancho / 2 - 10, 560, 600),
                                    caja(xc + 300, xc + 400, yc - ancho / 2 + 30, yc + ancho / 2 - 30, alto_resp - 60, alto_resp)])
        cab = Manifold.batch_hull([caja(xc + 320, xc + 400, yc - 120, yc + 120, alto_resp, alto_resp + 30),
                                   caja(xc + 330, xc + 400, yc - 110, yc + 110, alto_resp + 150, alto_resp + 180)])
        return cojin + resp + cab
    inter.append(asiento(1900, -340, 480))
    inter.append(asiento(1900, 340, 480))
    # consola central y palanca
    inter.append(caja(1150, 1700, -90, 90, zf, 560))
    inter.append(Manifold.cylinder(160, 22, 18, 16).translate((1500, 0, 560)) + Manifold.sphere(45, 16).translate((1500, 0, 730)))
    # asiento trasero (banqueta corrida)
    hwr = hwi(2750) - 40
    inter.append(Manifold.batch_hull([caja(2550, 2950, -hwr + 60, hwr - 60, zf, 560), caja(2580, 2930, -hwr + 80, hwr - 80, 560, 590)]))
    inter.append(Manifold.batch_hull([caja(2900, 3040, -hwr + 60, hwr - 60, 560, 600), caja(2990, 3090, -hwr + 90, hwr - 90, 1000, 1040)]))
    piezas = piezas + union(inter)
    escape = Manifold.cylinder(260, 38, 38, 24).transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], float))
    escape = escape.translate((3480, -420, 250)) - Manifold.cylinder(300, 24, 24, 24).transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], float)).translate((3500, -420, 250))
    piezas = piezas + escape
    # agujeros de los ejes
    ag = []
    for x in (XF, XR):
        ag.append(cilindro_y(x, R_RUEDA, EJE_D / 2, -1000, 1000, 32))
    piezas = piezas - union(ag)
    # que nada asome fuera de la carrocería: recortar con el hueco interior (con holgura) y por encima del suelo
    limite = hueco + caja(-100, L + 100, -1200, 1200, 0, Z_CORTE)
    piezas = (piezas ^ limite) - (pasos_rueda() - union(vigas))
    return piezas


# ---------------- ruedas ----------------
def rueda():
    """Rueda (neumático + llanta de 5 radios), centrada en el origen, eje en z. Medidas reales."""
    R, A = R_RUEDA, ANCHO_RUEDA
    neum = Manifold.cylinder(A, R, R, 96).translate((0, 0, -A / 2))
    # flancos redondeados
    neum = neum ^ (Manifold.cylinder(A, R - 25, R, 96).translate((0, 0, -A / 2)) + Manifold.cylinder(A / 2, R, R - 25, 96).translate((0, 0, 0))) if False else neum
    rl = RL
    cara = A / 2
    hueco = Manifold.cylinder(40, rl - 12, rl - 12, 96).translate((0, 0, cara - 40))
    r = neum - hueco
    # 5 radios en relieve dentro del hueco
    radios = []
    for i in range(5):
        a = 2 * np.pi * i / 5
        rad = Polygon([(-38, 40), (38, 40), (22, rl - 20), (-22, rl - 20)])
        pts = [(x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)) for x, y in rad.exterior.coords]
        radios.append(cs(Polygon(pts)).extrude(30).translate((0, 0, cara - 40)))
    buje = Manifold.cylinder(34, 62, 55, 48).translate((0, 0, cara - 40))
    r = r + union(radios) + buje
    # agujero del eje (filamento 1,75: a presión)
    r = r - Manifold.cylinder(A + 20, 1.7 * ESCALA / 2, 1.7 * ESCALA / 2, 24).translate((0, 0, -A / 2 - 10))
    return r


def escalar(m):
    return m.scale((1 / ESCALA,) * 3)


def escena(partes, ruta):
    """Guarda la escena para el visor (partes: lista de (trimesh, color[, opacidad]))."""
    data = {"parts": []}
    for t, c, *op in partes:
        data["parts"].append({"v": np.round(t.vertices, 3).ravel().tolist(), "f": t.faces.ravel().tolist(), "c": c, "smooth": False, "o": op[0] if op else 1})
    json.dump(data, open(ruta, "w"))


def ruedas_montadas(r):
    out = []
    for x in (XF, XR):
        for s in (-1, 1):
            rr = r.transform(np.array([[1, 0, 0, 0], [0, 0, s, 0], [0, -s, 0, 0]], float)) if s > 0 else r.transform(np.array([[1, 0, 0, 0], [0, 0, s, 0], [0, -s, 0, 0]], float))
            out.append(rr.translate((x, s * VIA / 2, R_RUEDA)))
    return union(out)


if __name__ == "__main__":
    ext, inn, piel = lofts()
    car = carroceria(ext, inn, piel)
    cha = chasis_interior(ext, inn)
    rue = rueda()
    print("carroceria", car.status(), car.volume() / ESCALA ** 3, "cm3 aprox x1000")
    fa, ne, ro, na = faros_y_pilotos(True)
    huecos, _ = ventanillas()
    cristal = (ext - inn) ^ huecos ^ caja(-100, L + 100, -1200, 1200, Z_CORTE, 2000)
    escena([(to_tm(car), "#e9e6df"), (to_tm(cha), "#55595f"), (to_tm(ruedas_montadas(rue - Manifold.cylinder(400, RL, RL, 96).translate((0, 0, -200)))), "#202020"), (to_tm(ruedas_montadas(rue ^ Manifold.cylinder(400, RL, RL, 96).translate((0, 0, -200)))), "#c9ccd0"),
            (to_tm(piel ^ fa), "#8f9aa3"), (to_tm(piel ^ ne), "#1d1d1d"), (to_tm(piel ^ ro), "#a3161a"), (to_tm(piel ^ na), "#e08a1e"),
            (to_tm(cristal), "#33404a", 0.55)],
           sys.argv[1] if len(sys.argv) > 1 else "scene.json")
    if "--stl" in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        for nombre, m in (("micra_1_carroceria", car), ("micra_2_chasis_interior", cha), ("micra_3_rueda_x4", rue)):
            t = to_tm(escalar(m))
            t.apply_translation(-t.bounds[0])
            t.export(os.path.join(OUT, nombre + ".stl"))
            print(nombre, t.is_watertight, np.round(t.extents, 2))


# ---------------- plantillas de los cristales (PDF a tamaño real) ----------------
def plantillas(ruta):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _, (pa, pl, pp, pc) = ventanillas()
    marg = 1.0 * ESCALA   # 1 mm de margen para pegar por dentro

    def desplegar(poly, x0, x1):
        # parabrisas/luneta: se ven desde arriba; se estiran según la inclinación del cristal
        dz = float(Z_TOP(x1) - Z_TOP(x0)); dx = x1 - x0
        k = np.hypot(dx, dz) / dx
        return shapely.affinity.rotate(shapely.affinity.scale(poly, k, 1, origin=(x0, 0)), 90, origin=(x0, 0))

    piezas = [("Parabrisas", desplegar(pa, 905, 1640), 1), ("Luneta trasera", desplegar(pl, 3150, 3530), 1),
              ("Ventanilla puerta", pp, 2), ("Ventanilla trasera fija", pc, 2)]
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
    ax.text(15, 282, "Micra K11 1:43 · plantillas de cristales", fontsize=13, weight="bold")
    ax.text(15, 275, "Imprime al 100 % (sin «ajustar a página»). Comprueba la regla de 50 mm.", fontsize=8)
    ax.text(15, 270, "Recorta por la línea continua en plástico transparente (blíster) y pega por dentro.", fontsize=8)
    ax.plot([15, 65], [262, 262], "k-", lw=1); ax.text(15, 258, "50 mm", fontsize=7)
    y = 245
    for nombre, poly, n in piezas:
        p = poly.buffer(marg, join_style=1)
        p = shapely.affinity.scale(p, 1 / ESCALA, 1 / ESCALA, origin=(0, 0))
        minx, miny, maxx, maxy = p.bounds
        x = 20
        for i in range(n):
            q = shapely.affinity.translate(p, x - minx, y - maxy)
            if i == 1 and nombre.startswith("Ventanilla"):
                q = shapely.affinity.scale(q, -1, 1)   # la del otro lado, en espejo
            xs, ys = q.exterior.xy
            ax.plot(xs, ys, "k-", lw=0.4)
            x += (maxx - minx) + 12
        ax.text(20, y + 2, f"{nombre} ×{n}", fontsize=7)
        y -= (maxy - miny) + 16
    fig.savefig(ruta)
