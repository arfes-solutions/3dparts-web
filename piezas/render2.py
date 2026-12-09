import os, sys, numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import geo
from raster import render

IMG = os.path.join(os.path.dirname(__file__), "img"); os.makedirs(IMG, exist_ok=True)
tm = geo.to_tm

def rot(m, axis, deg):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), axis)); return m

def ground(m):
    m = m.copy(); m.apply_translation([0, 0, -m.bounds[0][2]]); return m

def figura(h, r, x, y, z):
    cuerpo = trimesh.creation.cylinder(radius=r, height=h * 0.62, sections=48); cuerpo.apply_translation([0, 0, h * 0.31])
    base = trimesh.creation.cylinder(radius=r * 1.25, height=h * 0.08, sections=48); base.apply_translation([0, 0, h * 0.04])
    cab = trimesh.creation.icosphere(subdivisions=3, radius=r * 1.05); cab.apply_translation([0, 0, h * 0.62 + r * 0.9])
    f = trimesh.util.concatenate([cuerpo, base, cab]); f.apply_translation([x, y, z]); return f

def expositor_img():
    body, tapa, _ = geo.expositor()
    t1 = tapa.translate((0, 0, -2.0))
    t2 = tapa.mirror((0, 0, 1)).translate((0, 0, 162.0))
    parts = [rot(tm(m), [1, 0, 0], 90) for m in (body, t1, t2)]
    off = -parts[0].bounds[0]; off[1] = -(parts[0].bounds[0][1] + parts[0].bounds[1][1]) / 2
    for p in parts: p.apply_translation(off)
    # x: 0 delante .. 180 detrás ; escalones a z=35,70,105
    cols = ["#e8743b", "#5aa9e6", "#7bc47f", "#f2c14e", "#b07cc6", "#ef6f8a", "#4bb3a6", "#f29e4c", "#6c8ebf"]
    figs, i = [], 0
    for step, z in enumerate((35, 70, 105)):
        for y in (-55, 0, 55):
            figs.append((figura(62, 13, 30 + step * 60, y, z), cols[i])); i += 1
    scene = [(parts[0], "#f4f4f1"), (parts[1], "#ececE8"), (parts[2], "#ececE8")] + figs
    render(scene, eye=(-420, -330, 300), target=(90, 0, 70), out=os.path.join(IMG, "1_expositor_escalonado.png"), fit=0.82)
    render([(parts[0], "#f4f4f1"), (parts[1], "#ececE8"), (parts[2], "#ececE8")], eye=(-420, -300, 260), target=(90, 0, 55),
           out=os.path.join(IMG, "1b_expositor_vacio.png"), fit=0.78)

def soporte_img():
    s = rot(tm(geo.soporte_mando()), [1, 0, 0], 90)
    s.apply_translation(-s.bounds[0]); s.apply_translation([0, -16, 60])
    wall = trimesh.creation.box([4, 150, 190]); wall.apply_translation([-2, 0, 108])
    floor_ = None
    scene = [(wall, "#ece8e1", 0.72), (s, "#1f2023")]
    render(scene, eye=(380, -300, 210), target=(25, 0, 108), out=os.path.join(IMG, "2_soporte_mando.png"), fit=0.95, shadow=False)
    s2 = ground(rot(tm(geo.soporte_mando()), [1, 0, 0], 90)); s2.apply_translation([-30, -16, 0])
    render([(s2, "#1f2023")], eye=(300, -260, 200), target=(0, 0, 48), out=os.path.join(IMG, "2b_soporte_mando_pieza.png"), fit=0.72)

def letrero_img(text="PLAY", out_dir=None, W=200):
    out_dir = out_dir or IMG
    f, d, b, letters = geo.letrero(text, W=W)
    F = rot(tm(f), [1, 0, 0], 90); D = rot(tm(d), [1, 0, 0], 90); B = rot(tm(b), [1, 0, 0], -90)
    for m, y in ((F, 0), (D, 70), (B, 130)):
        m.apply_translation([-(m.bounds[0][0] + m.bounds[1][0]) / 2, y - m.bounds[0][1], -m.bounds[0][2]])
    render([(B, "#26272a"), (D, "#fbfbf6"), (F, "#1b1c1e")], eye=(-330, -380, 260), target=(0, 70, 40),
           out=os.path.join(out_dir, "3b_letrero_piezas.png"), fit=0.86)
    # maqueta frontal encendida (2D)
    S = 2160; im = Image.new("RGB", (S, S), (24, 26, 33))
    grad = np.linspace(0, 1, S)[:, None]
    bg = (np.array([38, 41, 52]) * (1 - grad) + np.array([16, 17, 22]) * grad)[:, None, :] * np.ones((1, S, 1))
    im = Image.fromarray(bg.astype(np.uint8))
    k = S * 0.82 / W; cx, cy = S / 2, S * 0.47
    def P(x, y): return (cx + x * k, cy - y * k)
    # halo en la pared
    halo = Image.new("L", (S, S), 0); hd = ImageDraw.Draw(halo)
    hd.rounded_rectangle([P(-W / 2, 40), P(W / 2, -40)], radius=6 * k, fill=150)
    halo = halo.filter(ImageFilter.GaussianBlur(120))
    glowc = np.array([255, 196, 120])
    arr = np.asarray(im).astype(float); a = np.asarray(halo)[..., None] / 255 * 0.55
    arr = arr * (1 - a) + glowc * a
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([P(-W / 2, 40), P(W / 2, -40)], radius=6 * k, fill=(20, 20, 22), outline=(48, 48, 52), width=4)
    # letras
    lm = Image.new("L", (S, S), 0); ld = ImageDraw.Draw(lm)
    polys = [letters] if letters.geom_type == "Polygon" else list(letters.geoms)
    for p in polys:
        ld.polygon([P(x, y) for x, y in p.exterior.coords], fill=255)
        for h in p.interiors: ld.polygon([P(x, y) for x, y in h.coords], fill=0)
    glow = lm.filter(ImageFilter.GaussianBlur(28))
    arr = np.asarray(im).astype(float)
    g = np.asarray(glow)[..., None] / 255 * 0.85
    arr = arr * (1 - g) + glowc * g
    core = np.asarray(lm.filter(ImageFilter.GaussianBlur(2)))[..., None] / 255
    arr = arr * (1 - core) + np.array([255, 243, 222]) * core
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).resize((1080, 1080), Image.LANCZOS)
    dr = ImageDraw.Draw(im); fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    t2 = "Con tu nombre, logo o frase"; w = dr.textlength(t2, font=fnt)
    dr.text(((1080 - w) / 2, 820), t2, fill=(235, 225, 210), font=fnt)
    fnt2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    note = "Imagen orientativa (render) · foto real próximamente"; w = dr.textlength(note, font=fnt2)
    dr.text(((1080 - w) / 2, 1032), note, fill=(150, 150, 155), font=fnt2)
    im.save(os.path.join(out_dir, "3_letrero_luminoso.png"))

def gridfinity_img():
    base = ground(tm(geo.gf_base(4, 4)))
    c1 = ground(tm(geo.gf_caja(1, 1, 6))); c2 = ground(tm(geo.gf_caja(2, 1, 6))); c3 = ground(tm(geo.gf_caja(2, 2, 3)))
    def at(m, x, y):
        m = m.copy(); m.apply_translation([x - (m.bounds[0][0] + m.bounds[1][0]) / 2, y - (m.bounds[0][1] + m.bounds[1][1]) / 2, 0.3]); return m
    scene = [(base, "#3b4047"), (at(c3, -42, -42), "#e8743b"), (at(c2, 42, -63), "#f2c14e"), (at(c2, -42, 63), "#f2c14e"),
             (at(c1, 21, 63), "#5aa9e6"), (at(c1, 63, 63), "#5aa9e6"), (at(c1, 21, 21), "#7bc47f"), (at(c1, 63, 21), "#7bc47f")]
    render(scene, eye=(-260, -330, 330), target=(0, 0, 12), out=os.path.join(IMG, "4_gridfinity.png"), fit=0.84)
    render([(base, "#3b4047")], eye=(-220, -300, 330), target=(0, 0, 0), out=os.path.join(IMG, "4b_gridfinity_base.png"), fit=0.80)

if __name__ == "__main__":
    which = sys.argv[1:] or ["e", "s", "l", "g"]
    if "e" in which: expositor_img()
    if "s" in which: soporte_img()
    if "l" in which: letrero_img()
    if "g" in which: gridfinity_img()
    print("ok")
