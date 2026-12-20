# Paso 0: carga el modelo 3D de la IA (fuente/micra_k11_ia.glb) y lo pasa a milímetros reales.
# Ejes: X = largo (0 = parachoques delantero), Y = ancho (+Y = lado derecho del coche), Z = alto (0 = suelo).
import numpy as np, trimesh
m = trimesh.load("../fuente/micra_k11_ia.glb").to_geometry()
col = m.visual.to_color().vertex_colors
v = np.asarray(m.vertices)
X = -v[:, 2]; X -= X.min(); Y = -v[:, 0]; Z = v[:, 1] - v[:, 1].min()
s = 3720 / X.max(); X *= s; Y *= s; Z *= 1440 / Z.max()   # largo 3720 mm y alto 1440 mm reales (K11 3 puertas)
np.save("V.npy", np.c_[X, Y, Z]); np.save("F.npy", np.asarray(m.faces)); np.save("C.npy", np.asarray(col))
print("vértices", len(v))
