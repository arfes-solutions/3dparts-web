import trimesh, numpy as np
r=trimesh.load("rueda_real.ply",process=False)
ws=[]
for xw in (708,3024):
    for s in (1,-1):
        w=r.copy(); w.apply_transform(trimesh.transformations.rotation_matrix(-s*np.pi/2,[1,0,0]))
        w.apply_translation((xw,s*(762-85),315)); ws.append(w)
trimesh.util.concatenate(ws).export("ruedas_montadas.ply")
