"""Mini renderizador por z-buffer (numpy) con sombra suave en el suelo."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from matplotlib.colors import to_rgb

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def look_at(eye, target, up=(0, 0, 1)):
    f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f

def raster(tris_px, depth, colors, W, H, zbuf, cbuf):
    for k in range(len(tris_px)):
        p = tris_px[k]
        x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
        x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, W - 1); y1 = min(y1, H - 1)
        if x0 > x1 or y0 > y1:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = p
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -2e-3) & (w1 >= -2e-3) & (w2 >= -2e-3)
        if not m.any():
            continue
        dz = depth[k]
        z = 1.0 / (w0 / dz[0] + w1 / dz[1] + w2 / dz[2]) if dz.min() > 0 else w0 * dz[0] + w1 * dz[1] + w2 * dz[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = m & (z < sub)
        sub[upd] = z[upd]
        cbuf[y0:y1 + 1, x0:x1 + 1][upd] = colors[k]

def render(parts, eye, target, out, size=1080, ss=2, fov=28, bg=("#f3f1ec", "#d9d4ca"),
           note="Imagen orientativa (render) · foto real próximamente", shadow=True, fit=0.80, ground_z=0.0):
    W = H = size * ss
    r, u, f = look_at(np.array(eye, float), target)
    key = np.array([-0.45, -0.6, 0.85]); key /= np.linalg.norm(key)
    fill = np.array([0.7, -0.2, 0.35]); fill /= np.linalg.norm(fill)
    allp, alld, allc = [], [], []
    focal = 1 / np.tan(np.radians(fov / 2))
    V_all = []
    for mesh, color, *opt in parts:
        emis = opt[0] if opt else 0.0
        tri = mesh.vertices[mesh.faces]
        n = mesh.face_normals
        # caras orientadas a cámara
        cen = tri.mean(1)
        view = cen - eye
        vis = (n * view).sum(1) < 0
        tri, n = tri[vis], n[vis]
        c = np.array(to_rgb(color))
        d1 = np.clip(n @ key, 0, 1); d2 = np.clip(n @ fill, 0, 1)
        vdir = -(tri.mean(1) - eye); vdir /= np.linalg.norm(vdir, axis=1)[:, None]
        h = key[None, :] + vdir; h /= np.linalg.norm(h, axis=1)[:, None]
        spec = np.clip((n * h).sum(1), 0, 1) ** 40
        rim = (1 - np.clip((n * vdir).sum(1), 0, 1)) ** 3
        k = 0.30 + 0.62 * d1 + 0.18 * d2 + 0.08 * rim
        col = c[None, :] * k[:, None] + 0.18 * spec[:, None]
        col = col * (1 - emis) + c[None, :] * emis
        rel = tri - eye
        X = rel @ r; Y = rel @ u; Z = rel @ f
        allp.append(np.stack([X / Z, Y / Z], -1) * focal); alld.append(Z); allc.append(np.clip(col, 0, 1))
        V_all.append(mesh.vertices)
    P = np.concatenate(allp); D = np.concatenate(alld); C = np.concatenate(allc)
    # encuadre: centrar y escalar a 'fit' del lienzo
    V = np.vstack(V_all); rel = V - eye
    pr = np.stack([(rel @ r) / (rel @ f), (rel @ u) / (rel @ f)], -1) * focal
    lo, hi = pr.min(0), pr.max(0); ctr = (lo + hi) / 2; span = (hi - lo).max()
    scale = fit * W / span
    def to_px(p):
        q = (p - ctr) * scale
        return np.stack([q[..., 0] + W / 2, H / 2 - q[..., 1] - 0.02 * H], -1)
    Ppx = to_px(P)
    # fondo
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array(to_rgb(bg[0])), np.array(to_rgb(bg[1]))
    img = (bot * (1 - g) + top * g)[::-1] * np.ones((1, W, 1))
    img = (top[None, None, :] * (1 - g) + bot[None, None, :] * g) * np.ones((1, W, 1))
    # sombra: proyectar triángulos al suelo según la luz principal
    if shadow:
        Ls = np.array([0.35, 0.45, 1.0]); Ls /= np.linalg.norm(Ls)
        mask = np.full((H, W), np.inf); dummy = np.zeros((H, W, 3))
        for mesh, *_ in parts:
            tri = mesh.vertices[mesh.faces].copy()
            t_ = (tri[..., 2] - ground_z) / Ls[2]
            sh = tri - t_[..., None] * Ls[None, None, :]
            rel = sh - eye
            pp = np.stack([(rel @ r) / (rel @ f), (rel @ u) / (rel @ f)], -1) * focal
            raster(to_px(pp), np.zeros(pp.shape[:2]), np.zeros((len(pp), 3)), W, H, mask, dummy)
        sm = Image.fromarray(((mask < np.inf) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18 * ss))
        a = np.asarray(sm) / 255.0 * 0.28
        img = img * (1 - a[..., None])
    zbuf = np.full((H, W), np.inf); cbuf = img.copy()
    order = np.argsort(-D.mean(1))
    raster(Ppx[order], D[order], C[order], W, H, zbuf, cbuf)
    im = Image.fromarray((np.clip(cbuf, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    if note:
        dr = ImageDraw.Draw(im); fnt = ImageFont.truetype(FONT, 22)
        w = dr.textlength(note, font=fnt)
        dr.text(((size - w) / 2, size - 48), note, fill=(95, 95, 95), font=fnt)
    im.save(out)
    return im
