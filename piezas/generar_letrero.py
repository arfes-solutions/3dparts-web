"""Genera un letrero luminoso personalizado.
Uso:  python generar_letrero.py "TEXTO" [ancho_mm]      (ancho máx. 210 en la Ender 3, por defecto 200)
Salida: carpeta salida_TEXTO/ con los 3 STL y 2 imágenes de vista previa para mandar al cliente."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo, render2
text = sys.argv[1] if len(sys.argv) > 1 else "PLAY"
W = float(sys.argv[2]) if len(sys.argv) > 2 else 200
W = min(W, 210)
slug = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_") or "letrero"
out = os.path.join(os.getcwd(), f"salida_{slug}"); os.makedirs(out, exist_ok=True)
geo.OUT = out
f, d, b, _ = geo.letrero(text, W=W)
geo.save(f, f"letrero_{slug}_1_frente_NEGRO"); geo.save(d, f"letrero_{slug}_2_difusor_BLANCO"); geo.save(b, f"letrero_{slug}_3_trasera_NEGRO")
render2.letrero_img(text, out_dir=out, W=W)
print("Listo:", out)
