"""Imágenes de portada para los 4 anuncios 'a medida' (piezas genéricas de ejemplo + título)."""
import os, sys, numpy as np, trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import geo
from raster import render
IMG = os.path.join(os.path.dirname(__file__), "img")
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def ext(poly, h, z=0):
    return geo.to_tm(geo.shp2cs(poly).extrude(h).translate((0, 0, z)))

def gear(n=18, r=30, t=4.5, hole=6):
    ang = np.linspace(0, 2 * np.pi, n * 4, endpoint=False)
    pts = [((r + (t if (i % 4) in (1, 2) else 0)) * np.cos(a), (r + (t if (i % 4) in (1, 2) else 0)) * np.sin(a)) for i, a in enumerate(ang)]
    g = Polygon(pts).buffer(0.8).buffer(-0.8)
    return g.difference(Point(0, 0).buffer(hole, 48)).difference(sbox(-1.5, hole - 1, 1.5, hole + 1.5))

def wheel():
    outer = Point(0, 0).buffer(16, 64); return outer.difference(Point(0, 0).buffer(3, 32))

def move(m, x, y, z=0, rx=0):
    m = m.copy()
    if rx: m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rx), [1, 0, 0]))
    m.apply_translation([x, y, z - m.bounds[0][2]]); return m

def titulo(path, t1, t2):
    im = Image.open(path).convert("RGB"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1080, 190], fill=(28, 30, 36))
    f1 = ImageFont.truetype(B, 54); f2 = ImageFont.truetype(R, 30)
    w = d.textlength(t1, font=f1); d.text(((1080 - w) / 2, 40), t1, font=f1, fill=(255, 255, 255))
    w = d.textlength(t2, font=f2); d.text(((1080 - w) / 2, 118), t2, font=f2, fill=(255, 196, 120))
    im.save(path)

if __name__ == "__main__":
    # 5 simracing: placa de pedal (ejemplo genérico) + soporte
    plate = sbox(-35, -60, 35, 60).buffer(8).buffer(-6)
    for y in range(-45, 50, 15):
        plate = plate.difference(sbox(-24, y - 2.5, 24, y + 2.5).buffer(2))
    plate = plate.difference(Point(-25, -52).buffer(2.5, 24)).difference(Point(25, -52).buffer(2.5, 24))
    p1 = move(ext(plate, 4), -45, 0); p2 = move(ext(plate, 4), 45, 0)
    out = os.path.join(IMG, "5_simracing_a_medida.png")
    render([(p1, "#d4442e"), (p2, "#1f2023")], eye=(-180, -260, 300), target=(0, 0, 0), out=out, fit=0.62)
    titulo(out, "Simracing a medida", "Placas, soportes y adaptadores para tu volante y pedales")
    # 6 coche: clips de tapizado y embellecedor genérico
    parts = []
    for i, x in enumerate((-60, -20, 20, 60)):
        head = trimesh.creation.cylinder(radius=10, height=2, sections=48); head.apply_translation([0, 0, 1])
        stem = trimesh.creation.cylinder(radius=3, height=14, sections=32); stem.apply_translation([0, 0, -7])
        fins = [trimesh.creation.cone(radius=5.5 - k * 0.5, height=3, sections=32) for k in range(3)]
        for k, f in enumerate(fins): f.apply_translation([0, 0, -14 + k * 4])
        clip = trimesh.util.concatenate([head, stem] + fins); clip.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        parts.append((move(clip, x, -35), "#1f2023"))
    cover = Polygon([(-80, 0), (80, 0), (70, 30), (-70, 30)]).buffer(4).buffer(-2)
    cover = cover.difference(sbox(-50, 10, 50, 20).buffer(3))
    parts.append((move(ext(cover, 3), 0, 15), "#2c2f35"))
    out = os.path.join(IMG, "6_coche_a_medida.png")
    render(parts, eye=(-150, -260, 220), target=(0, 0, 4), out=out, fit=0.62)
    titulo(out, "Piezas de coche a medida", "Clips, tapas y embellecedores que ya no se fabrican")
    # 7 repuestos: engranaje + rueda
    g = move(ext(gear(), 8), -30, 0); w1 = move(ext(wheel(), 10), 38, -18); w2 = move(ext(wheel(), 10), 42, 22)
    out = os.path.join(IMG, "7_repuestos_a_medida.png")
    render([(g, "#f4f4f1"), (w1, "#5aa9e6"), (w2, "#5aa9e6")], eye=(-140, -220, 220), target=(0, 0, 4), out=out, fit=0.62)
    titulo(out, "Repuestos a medida", "Ruedas, engranajes, tapas y pestañas rotas")
    # 8 juegos de mesa: inserto con compartimentos
    tray = sbox(-90, -60, 90, 60).buffer(3)
    cav = [sbox(x0, y0, x1, y1).buffer(2) for (x0, y0, x1, y1) in
           [(-85, -55, -30, 0), (-85, 5, -30, 55), (-25, -55, 30, 55), (35, -55, 85, -5), (35, 5, 85, 55)]]
    traym = geo.to_tm(geo.shp2cs(tray).extrude(22) - geo.shp2cs(unary_union(cav)).extrude(30).translate((0, 0, 2)))
    traym = move(traym, 0, 0)
    cubes = []
    cols = ["#e8743b", "#5aa9e6", "#7bc47f", "#f2c14e"]
    rng = np.random.default_rng(3)
    for i in range(10):
        c = trimesh.creation.box([9, 9, 9]); c.apply_translation([-57 + rng.uniform(-18, 18), -27 + rng.uniform(-18, 18), 2 + 4.5 + (i // 5) * 9])
        cubes.append((c, cols[i % 4]))
    out = os.path.join(IMG, "8_juegos_mesa_a_medida.png")
    render([(traym, "#8a6bb8")] + cubes, eye=(-170, -270, 300), target=(0, 0, 6), out=out, fit=0.62)
    titulo(out, "Insertos para juegos de mesa", "Organizadores a medida para la caja de tu juego")
    print("ok")
